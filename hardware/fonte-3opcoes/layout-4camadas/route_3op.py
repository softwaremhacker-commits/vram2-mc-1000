#!/usr/bin/env python3
"""VRAM2 tres opcoes: DSN -> Freerouting -> SES -> importa segmentos/vias novos na PCB.
Uso: source ~/.cache/pl48-tools/env.sh && python3 route_3op.py [passes] [jar]
(padrao jar: freerouting-1.9.0.jar, o validado na placa atual)
4 CAMADAS: F sinal/In1 plano GND (power, nao roteavel)/In2 sinal/B sinal.
GND fora da classe (plano In1; pads SMD via gnd_vias.py); +5V classe power 0,30mm;
wiring pre-existente (passagens J2) protegido."""
import sys as _s
if "--help" in _s.argv: print('route_3op.py [passes] [jar] - DSN->Freerouting 1.9.0->SES; requer vram2-3op.kicad_pcb gerada e env.sh'); _s.exit(0)

import json, os, re, subprocess, sys, uuid
sys.path.insert(0, os.path.expanduser("~/.cache/pl48-tools/prep/tools"))
from sexpr import parse, dump, child, is_str

ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")
DSN = os.path.join(ROOT, "vram2-3op.dsn"); SES = os.path.join(ROOT, "vram2-3op.ses")
PASSES = sys.argv[1] if len(sys.argv) > 1 else "60"
JAR = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser(
    "~/.cache/pl48-tools/freerouting-1.9.0.jar")
def sval(x): return x[1] if is_str(x) else x

subprocess.run([sys.executable, "-c",
    "import pcbnew,sys; b=pcbnew.LoadBoard(sys.argv[1]);"
    "pcbnew.ExportSpecctraDSN(b, sys.argv[2])", PCB, DSN],
    check=True, capture_output=True)
txt = open(DSN).read()
# Planos GND fora do DSN (zona na PCB final; GND fora da classe):
# plano concavo em L + boundary concavo geravam NPE/unrouted em massa.
txt = re.sub(r"\s*\(plane GND \(polygon [^)]*\)\)", "", txt)
# Boundary retangular recuado 0,5mm + keepout do entalhe do L.
# ORDEM IMPORTA: remover keepouts/outlines exportados ANTES de inserir o
# keepout do entalhe (bug anterior: a remocao apagava o keepout inserido e
# 35 segmentos foram roteados fora da placa).
txt = re.sub(r"\s*\(keepout \"\" \(polygon [^)]*\)\)", "", txt)
txt = re.sub(r"\s*\(outline \(path signal [^)]*\)\)", "", txt)
txt = re.sub(r"\(boundary\s*\(path pcb 0[^)]*\)\s*\)",
  "(boundary (path pcb 0 8500 -118500 115500 -118500 115500 -10500 8500 -10500 8500 -118500))",
  txt, count=1)
# Entalhe: local x>=40,6 e y>=22,6 (kicad x>=55,6, ky<=89,4; DSN y=-ky*1000)
notch = "".join(
    f"    (keepout \"\" (polygon {lay} 0 55600 -89400 116000 -89400 116000 -10000 55600 -10000 55600 -89400))\n"
    for lay in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"))
txt = txt.replace("    (via ", notch + "    (via ", 1)
gndko = "".join(
    f"    (keepout \"\" (polygon {lay} 0 58500 -112120 61040 -109580 60400 -108940 57860 -111480 58500 -112120))\n"
    for lay in ("F.Cu", "In1.Cu", "In2.Cu", "B.Cu"))
txt = txt.replace("    (via ", gndko + "    (via ", 1)
assert txt.count("(keepout \"\" (polygon") == 8, "keepouts 4 camadas nao inseridos"
# In1.Cu = plano GND: tipo power no DSN p/ Freerouting nao rotear sinal nela
txt2 = re.sub(r"(\(layer In1\.Cu\s*\(type )signal(\))", r"\g<1>power\g<2>", txt)
print("In1.Cu power no DSN:", txt2 != txt or "(layer In1.Cu" in txt and "power" in txt.split("(layer In1.Cu")[1][:80])
txt = txt2
txt = txt.replace("(clearance 50 (type smd_smd))", "(clearance 127 (type smd_smd))")
txt = txt.replace("(width 250)", "(width 150)")
txt = txt.replace("(clearance 200.1)", "(clearance 127)")
txt = txt.replace("(clearance 200.1 (type default_smd))", "(clearance 127 (type default_smd))")
# tira GND, +5V e redes de pino unico so da lista da classe default
i = txt.index("(class kicad_default"); j = txt.index("(circuit", i)
cls = txt[i:j]
sys.path.insert(0, ROOT)
from common_3op import load_comps
_comps = load_comps()
if _comps:
    from collections import Counter
    _cnt = Counter(n for c in _comps.values() for n in c["pins"].values() if n)
    SINGLE = sorted(n for n, k in _cnt.items() if k == 1)
else:  # TODO(logica): sem circuit_3op, lista da placa atual
    SINGLE = ["S0", "S1", "REGION", "P1", "P0", "EXEC", "nATTR_Q"]
print("redes de pino unico fora do DSN:", SINGLE)
for n in ["GND", "+5V"] + SINGLE:
    cls = re.sub(r"(?<=[ \n])" + re.escape(n) + r"(?=[ \n])", "", cls)
txt = txt[:i] + cls + txt[j:]
# Remove definicoes de rede GND e de pino unico do network: pads viram
# obstaculos sem rede (GND fecha pelo plano na PCB final). Sem isso o
# roteador tenta ligar os 54 pads GND com trilhas.
for n in ["GND"] + SINGLE:
    txt = re.sub(r"\s*\(net " + n + r"\s*\(pins [^)]*\)\s*\)", "", txt)
m = re.search(r"\(use_via ([^)]+)\)", txt); via = m.group(1)
pclass = ("    (class power \"\" +5V\n      (circuit\n        (use_via " + via +
          ")\n      )\n      (rule\n        (width 300)\n        (clearance 127)\n"
          "      )\n    )\n")
txt = txt.replace("  )\n  (wiring", pclass + "  )\n  (wiring")
i = txt.index("(wiring"); head, wiring = txt[:i], txt[i:]
wiring = re.sub(r"\s*\(wire \(path [^)]*\)\(net GND\)\(type route\)\)", "", wiring)
wiring = wiring.replace("(type route)", "(type protect)")
open(DSN, "w").write(head + wiring)
assert "(width 300)" in txt, "classe power +5V nao esta 0,40mm"
print("DSN ok, wiring protegido:", wiring.count("(type protect)"), flush=True)

if os.path.exists(SES): os.remove(SES)
settings = {"max_passes": int(PASSES), "num_threads": 1,
    "board_update_strategy": "GREEDY", "hybrid_ratio": "1:1",
    "item_selection_strategy": "PRIORITIZED", "save_intermediate_stages": True,
    "optimization_improvement_threshold": 100.0, "disable_logging": False,
    "disable_analytics": True, "dialog_confirmation_timeout": 5}
open(os.path.join(ROOT, "freerouting.json"), "w").write(json.dumps(settings, indent=2))
lf = open(os.path.join(ROOT, "freerouting-run.log"), "w")
r = subprocess.run(["java", "-jar", JAR, "-de", DSN, "-do", SES,
                    "-mp", PASSES, "-mt", "1"],
                   stdout=lf, stderr=subprocess.STDOUT, text=True, timeout=20000, cwd=ROOT)
lf.close()
log = [l for l in open(os.path.join(ROOT, "freerouting-run.log")).read().splitlines()
       if "INFO" in l or "ERROR" in l]
print("\n".join(log[-20:]), flush=True)
assert os.path.exists(SES), "freerouting nao produziu SES"

root = parse(open(PCB).read()); nets = {}
for n in root[1:]:
    if isinstance(n, list) and n and n[0] == 'net': nets[sval(n[2])] = int(n[1])
existing_seg, existing_via = set(), set()
for n in root[1:]:
    if isinstance(n, list) and n and n[0] == 'segment':
        a, b = child(n, 'start'), child(n, 'end')
        pts = tuple(sorted([(round(float(a[1]),3), round(float(a[2]),3)),
                            (round(float(b[1]),3), round(float(b[2]),3))]))
        existing_seg.add((pts, sval(child(n,'layer')[1]),
                          round(float(child(n,'width')[1]),3), int(child(n,'net')[1])))
    elif isinstance(n, list) and n and n[0] == 'via':
        at = child(n, 'at')
        existing_via.add((round(float(at[1]),3), round(float(at[2]),3), int(child(n,'net')[1])))

def find(node, head):
    if isinstance(node, list):
        if node and node[0] == head: return node
        for c in node:
            r = find(c, head)
            if r is not None: return r
def fmt(v): return f"{v:.4f}".rstrip('0').rstrip('.')

tree = parse(open(SES).read()); network = find(tree, "network_out")
nseg = nvia = 0
for net_node in network[1:]:
    if not (isinstance(net_node, list) and net_node[0] == "net"): continue
    name = sval(net_node[1])
    if name not in nets: print("rede do SES fora da PCB:", name); continue
    for item in net_node[2:]:
        if not isinstance(item, list): continue
        if item[0] == "wire":
            path = find(item, "path"); layer = path[1]
            width = float(path[2]) / 10000.0
            coords = [float(v) / 10000.0 for v in path[3:]]
            for i in range(0, len(coords) - 3, 2):
                x1, y1 = coords[i], -coords[i+1]; x2, y2 = coords[i+2], -coords[i+3]
                if abs(x1-x2) < 0.001 and abs(y1-y2) < 0.001: continue
                key = (tuple(sorted([(round(x1,3),round(y1,3)),(round(x2,3),round(y2,3))])),
                       layer, round(width,3), nets[name])
                if key in existing_seg: continue
                existing_seg.add(key)
                root.append(['segment', ['start', fmt(x1), fmt(y1)], ['end', fmt(x2), fmt(y2)],
                             ['width', fmt(width)], ['layer', ('STR', layer)],
                             ['net', str(nets[name])], ['tstamp', str(uuid.uuid4())]])
                nseg += 1
        elif item[0] == "via":
            x, y = float(item[2]) / 10000.0, -float(item[3]) / 10000.0
            key = (round(x,2), round(y,2), nets[name])
            if key in existing_via: continue
            existing_via.add(key)
            root.append(['via', ['at', fmt(x), fmt(y)], ['size', '0.45'], ['drill', '0.2'],
                         ['layers', ('STR','F.Cu'), ('STR','B.Cu')],
                         ['net', str(nets[name])], ['tstamp', str(uuid.uuid4())]])
            nvia += 1
print(f"SES importado: {nseg} segmentos novos, {nvia} vias novas")
open(PCB, "w").write(dump(root) + "\n")
print("saved", PCB)
