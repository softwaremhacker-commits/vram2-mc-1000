#!/usr/bin/env python3
"""Conferencia: netlist pino a pino PCB x ../logica/circuit_3op.py, geometria J1/J2/J2S, DRC (WriteDRCReport; kicad-cli 7.0.11
nao tem 'pcb drc'), conectividade, trilhas analogicas."""
import sys as _s
if "--help" in _s.argv: print('check_3op.py - netlist x circuit_3op + DRC; requer env.sh e placa gerada'); _s.exit(0)

import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
from common_3op import require_comps
COMPS = require_comps()
ROOT = os.path.dirname(os.path.abspath(__file__))
board = pcbnew.LoadBoard(os.path.join(ROOT, "vram2-3op.kicad_pcb"))
try:
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    board.Save(os.path.join(ROOT, "vram2-3op.kicad_pcb"))
    print("zonas preenchidas e PCB salva")
except Exception as e:
    print("zone fill falhou:", e)

errors, checked = [], 0
fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
for ref, c in COMPS.items():
    if ref not in fps:
        errors.append(f"{ref} ausente na PCB"); continue
    seen = {}
    for pad in fps[ref].Pads():
        num = pad.GetNumber()
        if num == "": continue
        seen[num] = pad.GetNetname() or None
    for num, net in c["pins"].items():
        checked += 1
        if seen.get(num) != net:
            errors.append(f"{ref}-{num}: PCB={seen.get(num)} esperado={net}")
    for num, net in seen.items():
        if num not in c["pins"] and net:
            errors.append(f"{ref}-{num}: rede inesperada {net}")
extra = set(fps) - set(COMPS)
if extra: errors.append(f"footprints extras: {sorted(extra)}")
print(f"netlist: {checked} pinos conferidos, {len(errors)} divergencias")
for e in errors[:30]: print(" ", e)

def pad_xy(ref, num):
    for pad in fps[ref].Pads():
        if pad.GetNumber() == str(num):
            p = pad.GetPosition()
            return round(pcbnew.ToMM(p.x) - 15, 2), round(112 - pcbnew.ToMM(p.y), 2)
print("J1 p1", pad_xy("J1",1), "p14", pad_xy("J1",14), "p15", pad_xy("J1",15), "p28", pad_xy("J1",28))
print("J2 p1", pad_xy("J2",1), "p20", pad_xy("J2",20), "p21", pad_xy("J2",21), "p40", pad_xy("J2",40))
print("J2S p1", pad_xy("J2S",1), "p20", pad_xy("J2S",20), "p21", pad_xy("J2S",21), "p40", pad_xy("J2S",40))
print("deslocamento soquete-torneados:",
      round(pad_xy("J2S",1)[0]-pad_xy("J2",1)[0],2),
      round(pad_xy("J2S",1)[1]-pad_xy("J2",1)[1],2))

tracks = [t for t in board.GetTracks() if t.GetClass() == "PCB_TRACK"]
vias = [t for t in board.GetTracks() if t.GetClass() == "PCB_VIA"]
widths = sorted({round(pcbnew.ToMM(t.GetWidth()),3) for t in tracks})
print(f"trilhas={len(tracks)} vias={len(vias)} larguras={widths}")
from collections import Counter
print("trilhas por camada:", dict(Counter(board.GetLayerName(t.GetLayer()) for t in tracks)))
print("vias por rede (top):", Counter(t.GetNetname() for t in vias).most_common(5))
for net in ("Y","PHIA","PHIB","CHB","RP","CLK","DA0","DDm0","DDc0","DDm7","DDc7"):  # TODO(logica): nomes DD mae/chip
    segs = [t for t in tracks if t.GetNetname() == net]
    tot = 0
    for t in segs:
        a, b = t.GetStart(), t.GetEnd()
        tot += math.hypot(pcbnew.ToMM(a.x-b.x), pcbnew.ToMM(a.y-b.y))
    print(f"  {net}: {len(segs)} segmentos, {tot:.2f} mm total")

board.BuildConnectivity()
conn = board.GetConnectivity()
try: print("unconnected items:", conn.GetUnconnectedCount(False))
except Exception as e: print("connectivity:", e)

report = os.path.join(ROOT, "drc-report-3op.txt")
ok = pcbnew.WriteDRCReport(board, report, pcbnew.EDA_UNITS_MILLIMETRES, True)
txt = open(report).read()
counts = {}
for m in re.finditer(r"^\[([a-z_]+)\]", txt, re.M):
    counts[m.group(1)] = counts.get(m.group(1), 0) + 1
print("DRC ok=", ok, "counts=", counts)
unconn = sorted(set(re.findall(r"\[unconnected_items\][^@]*@[^:]*: [^\[]*\[([^\]]+)\]", txt)))
print("redes nao conectadas:", unconn)
with open(os.path.join(ROOT, "netlist-check-3op.txt"), "w") as f:
    f.write(f"pinos conferidos: {checked}\ndivergencias: {len(errors)}\n")
    f.write("\n".join(errors) + "\n")
    f.write(f"DRC counts: {counts}\nredes nao conectadas: {unconn}\n")
