#!/usr/bin/env python3
"""Reparo deterministico pos-Freerouting: remove trilhas no entalhe do L
(keepouts tinham sido tirados do DSN) e re-roteia com A* (router.py da PL48)
as redes afetadas + nao conectadas, com o restante como obstaculo.
Tambem muda zonas GND p/ conexao solida (thermal starved)."""
import math, os, sys
sys.path.insert(0, os.path.expanduser("~/.cache/pl48-tools/prep/tools"))
import pcbnew
import router as routermod
routermod.CLR = 0.15
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2.kicad_pcb")
MM = pcbnew.FromMM
board = pcbnew.LoadBoard(PCB)
def loc(p): return (pcbnew.ToMM(p.x) - 15, 112 - pcbnew.ToMM(p.y))

# redes com segmentos no entalhe
affected = set()
for t in board.GetTracks():
    pts = [loc(t.GetStart()), loc(t.GetEnd())] if t.GetClass() == "PCB_TRACK" \
        else [loc(t.GetPosition())]
    if any(x > 41.3 and y > 23.3 for x, y in pts):
        affected.add(t.GetNetname())
affected |= {"+5V", "ATTR_Q", "nWE64", "nWE_D"}
print("redes a re-rotear:", sorted(affected))

# zonas GND solidas: feito via sexpr apos salvar (ver fim)

# A* em coordenadas locais +10
pads, terminals = [], {}
for fp in board.GetFootprints():
    for pad in fp.Pads():
        p = pad.GetPosition(); x, y = loc(p)
        bb = pad.GetBoundingBox()
        layers = set()
        if pad.IsOnLayer(pcbnew.F_Cu): layers.add(0)
        if pad.IsOnLayer(pcbnew.B_Cu): layers.add(1)
        if not layers: layers = {0}
        net = pad.GetNetname()
        pads.append(dict(net=net or f"NC_{fp.GetReference()}_{pad.GetNumber()}",
                         x=x+10, y=y+10, hw=pcbnew.ToMM(bb.GetWidth())/2,
                         hh=pcbnew.ToMM(bb.GetHeight())/2, layers=layers))
        if net in affected:
            terminals.setdefault(net, []).append((x+10, y+10, layers))
# furos de apoio como pads-obstaculo
for hx, hy in [(-5,100),(38,100),(98,-4),(-4.5,20)]:
    pads.append(dict(net="NC_HOLE", x=hx+10, y=hy+10, hw=1.6, hh=1.6, layers={0,1}))

class R(routermod.Router):
    def valid(self, nid, width, layer, node):
        x, y = self.xy(node); lx, ly = x-10, y-10
        if lx > 40.4 and ly > 22.4: return False          # entalhe do L
        if not (-6.4 < lx < 100.4 and -6.4 < ly < 22.4 or
                -6.4 < lx < 40.4 and 22.4 <= ly < 101.4): return False
        return super().valid(nid, width, layer, node)

# geometria das trilhas restantes + codigos de rede, antes de remover
remaining, netcodes = [], {}
for t in board.GetTracks():
    if t.GetNetname() in affected: continue
    layer = 0 if t.GetLayer() == pcbnew.F_Cu else 1
    if t.GetClass() == "PCB_TRACK":
        remaining.append(("seg", layer, loc(t.GetStart()), loc(t.GetEnd()),
                          pcbnew.ToMM(t.GetWidth())))
    else:
        remaining.append(("via", layer, loc(t.GetPosition()), None, 0.6))
for n in board.GetNetInfo().NetsByName().values():
    netcodes[n.GetNetname()] = n.GetNetCode()
for t in list(board.GetTracks()):
    if t.GetNetname() in affected:
        board.Remove(t)
r = R(118, 122, pads, terminals)
for kind, layer, a, b, w in remaining:
    if kind == "seg":
        (x1,y1),(x2,y2) = a, b
        n = max(1, int(math.hypot(x2-x1, y2-y1) / (routermod.PITCH/2)))
        for i in range(n+1):
            node = r.snap(x1+10+(x2-x1)*i/n, y1+10+(y2-y1)*i/n)
            if r.occ[layer][node] == -1:
                r.occ[layer][node] = 999; r.occ_w[layer][node] = w
    else:
        node = r.snap(a[0]+10, a[1]+10); r.via_occ[node] = 999
        for l in (0,1):
            if r.occ[l][node] == -1:
                r.occ[l][node] = 999; r.occ_w[l][node] = 0.6

order = sorted(affected, key=lambda n: len(terminals.get(n, [])))
widths = {n: (0.5 if n == "+5V" else 0.2) for n in affected}
r.route_all(order, widths, time_budget=600)
r.ripup_iterate(widths, rounds=6)
print("A* failed:", r.failed)

def add_track(x1,y1,x2,y2,layer,width,net):
    if abs(x1-x2) < 0.001 and abs(y1-y2) < 0.001: return
    tr = pcbnew.PCB_TRACK(board)
    tr.SetStart(pcbnew.VECTOR2I(MM(x1+15), MM(112-y1)))
    tr.SetEnd(pcbnew.VECTOR2I(MM(x2+15), MM(112-y2)))
    tr.SetWidth(MM(width)); tr.SetLayer(pcbnew.F_Cu if layer==0 else pcbnew.B_Cu)
    tr.SetNetCode(netcodes[net]); board.Add(tr)
nseg = nvia = 0
for net, paths in r.routed.items():
    w = widths[net]
    for path in paths:
        pts = [(layer, (r.xy(node)[0]-10, r.xy(node)[1]-10)) for layer, node in path]
        run = [pts[0]]
        for prev, cur in zip(pts, pts[1:]):
            if cur[0] != prev[0]:
                add_track(run[0][1][0], run[0][1][1], prev[1][0], prev[1][1], prev[0], w, net); nseg += 1
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(pcbnew.VECTOR2I(MM(cur[1][0]+15), MM(112-cur[1][1])))
                v.SetWidth(MM(0.6)); v.SetDrill(MM(0.3))
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNetCode(netcodes[net])
                board.Add(v); nvia += 1; run = [cur]
            elif len(run) >= 2:
                (l0,p0),(l1,p1) = run[-2], run[-1]
                if (p1[0]-p0[0])*(cur[1][1]-p1[1]) == (p1[1]-p0[1])*(cur[1][0]-p1[0]):
                    run.append(cur)
                else:
                    add_track(run[0][1][0], run[0][1][1], p1[0], p1[1], l1, w, net); nseg += 1
                    run = [prev, cur]
            else:
                run.append(cur)
        add_track(run[0][1][0], run[0][1][1], run[-1][1][0], run[-1][1][1], run[-1][0], w, net); nseg += 1
    for (x, y, layers) in terminals[net]:
        nx, ny = r.xy(r.snap(x, y))
        add_track(x-10, y-10, nx-10, ny-10, 0 if 0 in layers else 1, w, net)
print(f"reparo: {nseg} segmentos, {nvia} vias")
board.Save(PCB)
txt = open(PCB).read()
txt = txt.replace("(connect_pads (clearance", "(connect_pads yes (clearance")
open(PCB, "w").write(txt)
