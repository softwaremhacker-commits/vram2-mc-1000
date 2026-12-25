#!/usr/bin/env python3
"""Reparo incremental: Freerouting so nas redes nomeadas, com todo o
roteamento existente protegido no DSN (inclusive trechos parciais das
redes alvo) e keepout do entalhe mantido. Uso:
  python3 route_missing_vram2.py NET1 NET2 ... [--rip NET3 ...]
--rip: remove trilhas/vias dessas redes da PCB antes (redes bloqueadoras
a re-rotear junto). GND nunca aqui (plano + costura)."""
import json, os, re, subprocess, sys, uuid
sys.path.insert(0, os.path.expanduser("~/.cache/pl48-tools/prep/tools"))
from sexpr import parse, dump, child, is_str
import pcbnew

ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2.kicad_pcb")
DSN = os.path.join(ROOT, "vram2-missing.dsn")
SES = os.path.join(ROOT, "vram2-missing.ses")
JAR = os.path.expanduser("~/.cache/pl48-tools/freerouting-1.9.0.jar")
args = sys.argv[1:]
rip = []
if "--rip" in args:
    i = args.index("--rip"); rip = args[i+1:]; args = args[:i]
targets = args
assert targets and "GND" not in targets
route_nets = targets + [r for r in rip if r not in targets]
print("rotear:", route_nets, "rip:", rip)

board = pcbnew.LoadBoard(PCB)
if rip:
    n = 0
    for t in list(board.GetTracks()):
        if t.GetNetname() in rip:
            board.Remove(t); n += 1
    print(f"removidos {n} itens das redes rip")
    board.Save(PCB)
pcbnew.ExportSpecctraDSN(board, DSN)
txt = open(DSN).read()
txt = re.sub(r"\s*\(plane GND \(polygon [^)]*\)\)", "", txt)
txt = re.sub(r"\s*\(keepout \"\" \(polygon [^)]*\)\)", "", txt)
txt = re.sub(r"\s*\(outline \(path signal [^)]*\)\)", "", txt)
txt = re.sub(r"\(boundary\s*\(path pcb 0[^)]*\)\s*\)",
  "(boundary (path pcb 0 8500 -118500 115500 -118500 115500 -10500 8500 -10500 8500 -118500))",
  txt, count=1)
notch = ("    (keepout \"\" (polygon F.Cu 0 55600 -89400 116000 -89400 116000 -10000 55600 -10000 55600 -89400))\n"
         "    (keepout \"\" (polygon B.Cu 0 55600 -89400 116000 -89400 116000 -10000 55600 -10000 55600 -89400))\n")
txt = txt.replace("    (via ", notch + "    (via ", 1)
assert txt.count("(keepout \"\" (polygon") == 2

# network: manter so redes a rotear; demais pads viram obstaculos
def drop_nets(text, keep):
    out, i = [], 0
    for m in re.finditer(r"\(net ([^ \n]+)\s*\(pins [^)]*\)\s*\)", text):
        if m.group(1) not in keep:
            out.append(text[i:m.start()]); i = m.end()
    out.append(text[i:])
    return "".join(out)
txt = drop_nets(txt, set(route_nets))
# classe default: so redes alvo (sem +5V, que vai na classe power)
i = txt.index("(class kicad_default"); j = txt.index("(circuit", i)
cls_head = '    (class kicad_default ""'
keep_cls = [n for n in route_nets if n != "+5V"]
txt = txt[:i] + cls_head + "\n      " + " ".join(keep_cls) + "\n      " + txt[j:]
if "+5V" in route_nets:
    m = re.search(r"\(use_via ([^)]+)\)", txt); via = m.group(1)
    pclass = ("    (class power \"\" +5V\n      (circuit\n        (use_via " + via +
              ")\n      )\n      (rule\n        (width 400)\n        (clearance 150)\n"
              "      )\n    )\n")
    txt = txt.replace("  )\n  (wiring", pclass + "  )\n  (wiring")
# wiring existente protegido; fora wiring GND (plano fecha)
i = txt.index("(wiring"); head, wiring = txt[:i], txt[i:]
wiring = re.sub(r"\s*\(wire \(path [^)]*\)\(net GND\)\(type route\)\)", "", wiring)
wiring = re.sub(r"\s*\(via [^)]*\(net GND\)[^)]*\)", "", wiring)
wiring = wiring.replace("(type route)", "(type protect)")
open(DSN, "w").write(head + wiring)
print("DSN ok, wiring protegido:", wiring.count("(type protect)"), flush=True)

if os.path.exists(SES):
    os.remove(SES)
settings = {"max_passes": 60, "num_threads": 1,
    "board_update_strategy": "GREEDY", "hybrid_ratio": "1:1",
    "item_selection_strategy": "PRIORITIZED", "save_intermediate_stages": False,
    "optimization_improvement_threshold": 100.0, "disable_logging": False,
    "disable_analytics": True, "dialog_confirmation_timeout": 5}
open(os.path.join(ROOT, "freerouting.json"), "w").write(json.dumps(settings, indent=2))
lf = open(os.path.join(ROOT, "freerouting-missing.log"), "w")
subprocess.run(["java", "-jar", JAR, "-de", DSN, "-do", SES,
                "-mp", "60", "-mt", "1"],
               stdout=lf, stderr=subprocess.STDOUT, text=True, timeout=1700, cwd=ROOT)
lf.close()
assert os.path.exists(SES), "freerouting nao produziu SES"

def sval(x): return x[1] if is_str(x) else x
root = parse(open(PCB).read()); nets = {}
for n in root[1:]:
    if isinstance(n, list) and n and n[0] == 'net':
        nets[sval(n[2])] = int(n[1])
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
    if not (isinstance(net_node, list) and net_node[0] == "net"):
        continue
    name = sval(net_node[1])
    if name not in nets:
        print("rede do SES fora da PCB:", name); continue
    for item in net_node[2:]:
        if not isinstance(item, list):
            continue
        if item[0] == "wire":
            path = find(item, "path"); layer = path[1]
            width = float(path[2]) / 10000.0
            coords = [float(v) / 10000.0 for v in path[3:]]
            for k in range(0, len(coords) - 3, 2):
                x1, y1 = coords[k], -coords[k+1]
                x2, y2 = coords[k+2], -coords[k+3]
                if abs(x1-x2) < 0.001 and abs(y1-y2) < 0.001:
                    continue
                key = (tuple(sorted([(round(x1,3),round(y1,3)),
                                     (round(x2,3),round(y2,3))])),
                       layer, round(width,3), nets[name])
                if key in existing_seg:
                    continue
                existing_seg.add(key)
                root.append(['segment', ['start', fmt(x1), fmt(y1)],
                             ['end', fmt(x2), fmt(y2)],
                             ['width', fmt(width)], ['layer', ('STR', layer)],
                             ['net', str(nets[name])], ['tstamp', str(uuid.uuid4())]])
                nseg += 1
        elif item[0] == "via":
            x, y = float(item[2]) / 10000.0, -float(item[3]) / 10000.0
            key = (round(x,3), round(y,3), nets[name])
            if key in existing_via:
                continue
            existing_via.add(key)
            root.append(['via', ['at', fmt(x), fmt(y)], ['size', '0.6'],
                         ['drill', '0.3'],
                         ['layers', ('STR','F.Cu'), ('STR','B.Cu')],
                         ['net', str(nets[name])], ['tstamp', str(uuid.uuid4())]])
            nvia += 1
print(f"SES importado: {nseg} segmentos novos, {nvia} vias novas")
open(PCB, "w").write(dump(root) + "\n")
print("saved", PCB)
