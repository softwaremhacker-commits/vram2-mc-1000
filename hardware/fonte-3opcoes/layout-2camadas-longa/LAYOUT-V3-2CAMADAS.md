# VRAM2 v3 — rodada longa em 2 camadas (decisão de Marcelo, 26/12/2026 03:11)

Preparado por Marcelo Coelho Silva.

## Placar: NÃO FECHOU em 2 camadas

Melhor estado: `melhor-estado-v3-4p.kicad_pcb` (= `vram2-3op.kicad_pcb`).
Netlist v3 **837 pinos, 0 divergências**. DRC: clearance **0**,
solder-mask bridge **0**, copper-edge **0**, hole **0**, dangling **0**;
**unconnected_items 170** (inclui ilhas GND; ~102 redes nomeadas).
Não elétricos: silk_overlap 175, silk_over_copper 55,
courtyards_overlap 92, lib_footprint_issues 160. Trilhas 2.249,
vias 269 (114 de costura GND), larguras 0,15/0,25/0,30/0,50 mm.
Sem Gerbers/BOM finais — só com DRC elétrico zero.

Progresso vs v2: 237 → 170 unconnected, com −14 componentes,
−27 redes, −70 pinos da partição 4+2+2 e regras mais apertadas.

## Regras usadas (tier declarado)

2 camadas; sinal 0,15 mm, clearance 0,127 mm (5 mil, padrão de
fabricação), via 0,45×0,20 mm, +5V 0,30/0,127 mm, plano GND nas
duas faces com costura dirigida, copper-edge 0,30 mm. Contorno em L
108×109 mm (7.032 mm²), altura preservada (topo estimado 16,7 mm,
folga estimada 6,3 mm), componentes nas duas faces.

## Rodadas executadas

- v3 64 passes Freerouting 1.9.0: interrompida aos 61 min sem SES.
- v3 32 passes Freerouting 2.1.0: timeout 58 min sem SES.
- v3 4 passes 1.9.0: completou em ~17 min (2.225 segmentos,
  155 vias) + costura GND 114 vias → 170 unconnected.
- Reparo incremental 8 passes sobre o melhor estado: timeout
  45 min sem SES (fiação protegida bloqueia o rip-up).

## Gargalo e menor mudança que fecha

Densidade geral: 160 componentes/210 redes/837 pinos em 7.032 mm²,
2 camadas. Mesmo com via menor, trilha/clearance de 5 mil e a
redução da v3, restam 170 conexões. Menor mudança que fecha, em
ordem: (a) 4 camadas, mesmo contorno/altura (recusada por Marcelo
em 26/12 03:11, segue como decisão dele reabrir); (b) contorno
maior dentro do gabinete, se as conferências no exemplar permitirem;
(c) rodada fresca de dezenas de passes com CPU dedicada por horas,
sem garantia. Fabricação/compra só com aprovação expressa e após
conferências no exemplar.
