#!/usr/bin/env python3
"""Vias de costura GND em grade, so onde ha folga >0,55mm de cobre nao-GND."""
import math, os, sys
import pcbnew
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2.kicad_pcb")
board = pcbnew.LoadBoard(PCB)
MM = pcbnew.FromMM
def local(p): return (pcbnew.ToMM(p.x) - 15, 112 - pcbnew.ToMM(p.y))
segs, pads, vias = [], [], []
for t in board.GetTracks():
    if t.GetNetname() == "GND": continue
    if t.GetClass() == "PCB_TRACK":
        segs.append((local(t.GetStart()), local(t.GetEnd()), pcbnew.ToMM(t.GetWidth())/2))
    else:
        vias.append((local(t.GetPosition()), pcbnew.ToMM(t.GetWidth())/2))
for fp in board.GetFootprints():
    for pad in fp.Pads():
        if pad.GetNetname() == "GND": continue
        bb = pad.GetBoundingBox()
        pads.append((pcbnew.ToMM(bb.GetX())-15, 112-pcbnew.ToMM(bb.GetY()+bb.GetHeight()),
                     pcbnew.ToMM(bb.GetX()+bb.GetWidth())-15, 112-pcbnew.ToMM(bb.GetY())))
holes = [(-5,100),(38,100),(98,-4),(-4.5,20)]
def inside(x, y):
    return (-5.5 < x < 99.5 and -5.5 < y < 21.5) or (-5.5 < x < 39.5 and 21.5 <= y < 100.5)
def clear(x, y):
    if not inside(x, y): return False
    if any(math.hypot(x-hx, y-hy) < 4.2 for hx, hy in holes): return False
    for (x1,y1),(x2,y2),hw in segs:
        dx, dy = x2-x1, y2-y1; L2 = dx*dx+dy*dy
        t = 0 if L2 == 0 else max(0, min(1, ((x-x1)*dx+(y-y1)*dy)/L2))
        if math.hypot(x-(x1+t*dx), y-(y1+t*dy)) < hw + 0.55: return False
    for vx, vy in [v[0] for v in vias]:
        if math.hypot(x-vx, y-vy) < 1.0: return False
    for x1,y1,x2,y2 in pads:
        cx, cy = max(x1, min(x, x2)), max(y1, min(y, y2))
        if math.hypot(x-cx, y-cy) < 0.55: return False
    return True
gnd = None
for n in board.GetNetInfo().NetsByName().values():
    if n.GetNetname() == "GND": gnd = n
added = 0
y = -3.0
while y < 100:
    x = -4.0 + (6.35 if int((y+3)/12.7) % 2 else 0)
    while x < 100:
        if clear(x, y):
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I(MM(x+15), MM(112-y)))
            v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(gnd)
            board.Add(v); added += 1
            vias.append(((x, y), 0.3))
        x += 12.7
    y += 12.7
print(f"vias de costura GND adicionadas: {added}")
board.Save(PCB)
