#!/usr/bin/env python3
"""Costura GND densa: vias em grade fina (passo 2,54, offset alternado)
onde ha folga real (via r0,3 + clearance 0,15 + margem 0,02 de cobre
nao-GND nas duas faces), fora do entalhe, longe de furos/borda.
Objetivo: ligar ilhas do plano F/B. Rodar apos roteamento; depois
check_3op.py (zone fill + DRC) confere unconnected GND."""
import math, os
import pcbnew
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")
board = pcbnew.LoadBoard(PCB)
MM = pcbnew.FromMM
pcbnew.ZONE_FILLER(board).Fill(board.Zones())
filled = {}
for z in board.Zones():
    if z.GetNetname() == "GND" and not z.GetIsRuleArea():
        filled[z.GetLayer()] = z.GetFilledPolysList(z.GetLayer())
def in_plane(x, y):
    # 4 camadas: via through liga pour F ou B ao plano GND In1;
    # basta pour preenchido numa das faces ao redor do ponto
    for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
        polys = filled.get(layer)
        if polys is None:
            continue
        if all(polys.Contains(pcbnew.VECTOR2I(MM(x+dx+15), MM(112-(y+dy))))
               for dx, dy in ((0,0),(0.35,0),(-0.35,0),(0,0.35),(0,-0.35))):
            return True
    return False
def local(p): return (pcbnew.ToMM(p.x) - 15, 112 - pcbnew.ToMM(p.y))

segs, pads, vias = [], [], []
for t in board.GetTracks():
    if t.GetNetname() == "GND":
        if t.GetClass() == "PCB_VIA":
            vias.append(local(t.GetPosition()))
        continue
    if t.GetClass() == "PCB_TRACK":
        segs.append((local(t.GetStart()), local(t.GetEnd()),
                     pcbnew.ToMM(t.GetWidth()) / 2))
    else:
        vias.append(local(t.GetPosition()))
pad_centers = []
for fp in board.GetFootprints():
    for pad in fp.Pads():
        pad_centers.append(local(pad.GetPosition()))
        if pad.GetNetname() == "GND":
            continue
        bb = pad.GetBoundingBox()
        pads.append((pcbnew.ToMM(bb.GetX()) - 15,
                     112 - pcbnew.ToMM(bb.GetY() + bb.GetHeight()),
                     pcbnew.ToMM(bb.GetX() + bb.GetWidth()) - 15,
                     112 - pcbnew.ToMM(bb.GetY())))
holes = [(-5, 100), (38, 100), (98, -4), (-4.5, 20)]
NEED = 0.225 + 0.127 + 0.02          # raio via + clearance + margem

def inside(x, y):
    # dentro do L com folga de borda p/ via (centro >=0,65 da borda)
    return (-6.35 < x < 100.35 and -6.35 < y < 22.35) or \
           (-6.35 < x < 40.35 and 22.35 <= y < 101.35)

def clear(x, y):
    if not inside(x, y):
        return False
    if any(math.hypot(x - hx, y - hy) < 2.6 for hx, hy in holes):
        return False
    if any(math.hypot(x - px, y - py) < 0.95 for px, py in pad_centers):
        return False
    if not in_plane(x, y):
        return False
    for (x1, y1), (x2, y2), hw in segs:
        dx, dy = x2 - x1, y2 - y1
        L2 = dx * dx + dy * dy
        t = 0 if L2 == 0 else max(0, min(1, ((x - x1) * dx + (y - y1) * dy) / L2))
        if math.hypot(x - (x1 + t * dx), y - (y1 + t * dy)) < hw + NEED:
            return False
    for vx, vy in vias:
        if math.hypot(x - vx, y - vy) < 0.9:
            return False
    for x1, y1, x2, y2 in pads:
        cx, cy = max(x1, min(x, x2)), max(y1, min(y, y2))
        if math.hypot(x - cx, y - cy) < NEED:
            return False
    return True

gnd = None
for n in board.GetNetInfo().NetsByName().values():
    if n.GetNetname() == "GND":
        gnd = n
added = 0
row = 0
y = -5.08
while y < 101:
    x = -5.08 + (1.27 if row % 2 else 0)
    while x < 101:
        if clear(x, y):
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(pcbnew.VECTOR2I(MM(x + 15), MM(112 - y)))
            v.SetWidth(MM(0.45)); v.SetDrill(MM(0.2))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(gnd)
            board.Add(v); added += 1
            vias.append((x, y))
        x += 2.54
    y += 2.54; row += 1
print(f"vias de costura GND adicionadas: {added}")
board.Save(PCB)
