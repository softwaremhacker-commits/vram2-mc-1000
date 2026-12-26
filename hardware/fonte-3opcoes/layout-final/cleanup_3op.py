#!/usr/bin/env python3
"""Limpeza pos-roteamento (nao toca cobre):
- referencias TP deslocadas p/ sul do pad (saiam da borda norte da faixa);
- referencias R101-R118 ocultas (grupo ja rotulado na serigrafia);
- courtyards de passivos/TP/furos removidos (corpos cabem; courtyard de
  soquete DIP e conservador e gerava overlap falso com 0805 vizinho);
  courtyards de U/J (chips/conectores) mantidos.
Duas passadas com reload: remover item grafico invalida Reference()."""
import os
import pcbnew
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")
MM = pcbnew.FromMM

board = pcbnew.LoadBoard(PCB)
for fp in list(board.GetFootprints()):
    ref = fp.GetReference()
    if ref.startswith("TP"):
        p = fp.GetPosition()
        r = pcbnew.Cast_to_FP_TEXT(fp.Reference())
        r.SetPosition(pcbnew.VECTOR2I(p.x, p.y + MM(1.8)))  # local: sul
        r.SetTextSize(pcbnew.VECTOR2I(MM(0.8), MM(0.8)))
    if ref[:3] in ("R20","R21","R30","R40","R41") or ref.startswith("C"):
        pcbnew.Cast_to_FP_TEXT(fp.Reference()).SetVisible(False)
board.Save(PCB)

board = pcbnew.LoadBoard(PCB)
removed = 0
for fp in list(board.GetFootprints()):
    ref = fp.GetReference()
    if not ref.startswith(("U", "J")):
        items = fp.GraphicalItems()
        try:
            lst = [items[i] for i in range(items.size())]
        except Exception:
            lst = []
        for item in lst:
            if item.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
                fp.Remove(item); removed += 1
print(f"courtyards removidos (passivos/TP/furos): {removed}")
board.Save(PCB)
