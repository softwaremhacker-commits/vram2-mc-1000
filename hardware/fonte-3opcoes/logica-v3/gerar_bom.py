#!/usr/bin/env python3
"""Gera BOM-LOGICA.csv a partir de circuit_3op.py (COMPS + POPULACAO).

Populacao unica (2 chips de memoria sempre populados, sem jumpers;
otimizacao 31/12/2026: caminho critico 74ACT TI, restante 74HCT TI,
U12 6116 70 ns, GAL B ATF22V10C-7 e GAL A/estado ATF22V10C-10).

Colunas de populacao: base_modo00 (B), opcao1 (1), opcao2 (2), opcao3 (3).
Resumo final: contagem de chips U por tipo e total de componentes
populados, por coluna. Preparado por Marcelo Coelho Silva.
"""
import csv, os, re
from circuit_3op import COMPS, POPULACAO

AQUI = os.path.dirname(os.path.abspath(__file__))
COLS = [("base_modo00", "B"), ("opcao1_um_ou_outro", "1"),
        ("opcao2_plano_unico", "2"), ("opcao3_completo", "3")]

def chave(ref):
    m = re.match(r"^([A-Za-z]+)(\d*)(.*)$", ref)
    return (m.group(1), int(m.group(2) or 0), m.group(3))

def tipo_chip(valor):
    for t in ("6264", "6116"):
        if t in valor:
            return "SRAM"
    if "GAL" in valor:
        return "GAL22V10"
    m = re.search(r"74(?:ACT|HCT)\d+", valor)
    return m.group(0) if m else valor

linhas = [["ref", "valor", "biblioteca", "footprint"]
          + [c for c, _ in COLS] + ["descricao"]]
totais = {letra: 0 for _, letra in COLS}
chips = {letra: {} for _, letra in COLS}
for ref in sorted(COMPS, key=chave):
    comp = COMPS[ref]
    pops = ["POP" if letra in POPULACAO[ref] else "DNP" for _, letra in COLS]
    for (_, letra), pop in zip(COLS, pops):
        if pop == "POP":
            totais[letra] += 1
            if ref.startswith("U"):
                t = tipo_chip(comp["value"])
                chips[letra][t] = chips[letra].get(t, 0) + 1
    linhas.append([ref, comp["value"], comp["lib"], comp["fp"]]
                  + pops + [comp["desc"]])

ordem_tipos = ["SRAM", "GAL22V10", "74ACT157", "74ACT151", "74ACT153",
               "74ACT574", "74ACT86", "74HCT245", "74HCT161", "74HCT14"]
linhas.append([])
linhas.append(["RESUMO_CONTAGEM_CHIPS_U", "", "", "", "base", "opcao1",
               "opcao2", "opcao3", ""])
for t in ordem_tipos:
    linhas.append([t, "", "", ""] + [chips[l].get(t, 0) for _, l in COLS] + [""])
linhas.append(["TOTAL_CHIPS_U", "", "", ""]
              + [sum(chips[l].values()) for _, l in COLS] + [""])
linhas.append(["TOTAL_COMPONENTES_POPULADOS", "", "", ""]
              + [totais[l] for _, l in COLS] + [""])

with open(os.path.join(AQUI, "BOM-LOGICA.csv"), "w", newline="",
          encoding="utf-8") as f:
    csv.writer(f).writerows(linhas)
print("BOM-LOGICA.csv:", len(COMPS), "componentes; populados",
      {l: totais[l] for _, l in COLS},
      "; chips U", {l: sum(chips[l].values()) for _, l in COLS})
