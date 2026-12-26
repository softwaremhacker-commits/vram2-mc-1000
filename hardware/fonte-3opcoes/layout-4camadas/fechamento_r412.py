#!/usr/bin/env python3
"""Fechamento da ilha GND R412-2 (26/12/2026): via GND 0,30x0,15 em
(29,05; 28,825) local, no fragmento do pour B.Cu encostando na borda
oeste do pad R412-2, ligando ao plano In1.Cu. Unico bloqueador era
Ap5 em In2.Cu (y=28,745): trecho x28,2-30,085 arrancado e re-roteado
por desvio norte em In2.Cu (28,2;28,745)->(28,75;29,35)->
(29,75;29,35)->(30,085;28,745), largura 0,15. Pre-condicao: placa
pos-cleanup de dangling (cleanup-dangling-final.log). Resultado:
DRC eletrico zero, netlist 837/0 (check_3op.py)."""
import os, pcbnew
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")
b = pcbnew.LoadBoard(PCB); MM = pcbnew.FromMM
def K(x, y): return pcbnew.VECTOR2I(MM(x + 15), MM(112 - y))
def loc(p): return (pcbnew.ToMM(p[0]) - 15, 112 - pcbnew.ToMM(p[1]))
nets = {n.GetNetname(): n for n in b.GetNetInfo().NetsByName().values()}
for t in b.GetTracks():  # guarda de idempotencia
    if t.GetClass() == "PCB_VIA" and t.GetNetname() == "GND":
        p = loc(t.GetStart())
        if abs(p[0] - 29.05) < 0.01 and abs(p[1] - 28.825) < 0.01:
            raise SystemExit("via de fechamento ja existe; nada feito")
done = 0
for t in b.GetTracks():
    if t.GetClass() == "PCB_TRACK" and t.GetNetname() == "Ap5" and \
       b.GetLayerName(t.GetLayer()) == "In2.Cu":
        a, bb = loc(t.GetStart()), loc(t.GetEnd())
        if abs(a[0] - 30.085) < 0.01 and abs(a[1] - 28.745) < 0.01 and \
           abs(bb[0] - 21.834) < 0.01:
            t.SetStart(K(28.2, 28.745)); done += 1
assert done == 1, done
for a, bb in [((28.2, 28.745), (28.75, 29.35)),
              ((28.75, 29.35), (29.75, 29.35)),
              ((29.75, 29.35), (30.085, 28.745))]:
    tr = pcbnew.PCB_TRACK(b); tr.SetStart(K(*a)); tr.SetEnd(K(*bb))
    tr.SetWidth(MM(0.15)); tr.SetLayer(pcbnew.In2_Cu)
    tr.SetNet(nets["Ap5"]); b.Add(tr)
v = pcbnew.PCB_VIA(b); v.SetPosition(K(29.05, 28.825))
v.SetWidth(MM(0.30)); v.SetDrill(MM(0.15))
v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(nets["GND"]); b.Add(v)
b.Save(PCB); print("fechamento aplicado:", PCB)
