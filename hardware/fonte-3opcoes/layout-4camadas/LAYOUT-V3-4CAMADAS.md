# VRAM2 v3 — layout 4 camadas (decisão de Marcelo, 26/12/2026 07:07)

Preparado por Marcelo Coelho Silva.

## Placar final: FECHOU — DRC elétrico ZERO

Melhor estado: `melhor-estado-4camadas.kicad_pcb`
(= `vram2-3op.kicad_pcb`, md5 `2a1d3cf36971e50908abebe7656ca782`).
Netlist v3 **837 pinos, 0 divergências**; unconnected_items **0**.
DRC elétrico item a item, todos **0**: clearance, hole_clearance,
unconnected_items, solder_mask_bridge, copper_edge_clearance,
track_dangling, via_dangling, via_diameter, annular_width,
hole_near_hole, shorting_items. Conferência: `check_3op.py`
(log `check-4c-final-fechado.log`, relatório `drc-report-3op.txt`,
`netlist-check-3op.txt`), repetida após o `finish_3op.py` com o
`.kicad_pro` de tier real — mesmo placar.
Não elétricos (declarados, sem efeito elétrico): silk_overlap 175,
silk_over_copper 55, courtyards_overlap 95, lib_footprint_issues 160.
Trilhas 5.326 (F.Cu 1.444 / In2.Cu 1.899 / B.Cu 1.983; In1.Cu é
plano), vias 716 (228 GND), larguras 0,15/0,20/0,25/0,30/0,50 mm.
Contorno L 108×109 mm, mesmo placement v3.
Progresso vs 2 camadas: 170 → 0 unconnected.
Gerbers/BOM/pick-place gerados (abaixo). Nada comprado, fabricado
ou publicado; fabricação/compra só com aprovação expressa.

## Fechamento da última conexão (26/12/2026, esta rodada)

Estado anterior preservado em `pre-fechamento-1unconnected.kicad_pcb`
(1 unconnected GND, track_dangling 5, via_dangling 1). Em cópias:

1. **Dangling zerado por poda dirigida** (log
   `cleanup-dangling-final.log`): remoção um a um guiada pelo DRC,
   com rollback se unconnected aumentasse — 23 remoções aceitas
   (20 segmentos + 3 vias; ramos mortos Ap10, nFS e um stub AT1 de
   0,05 mm). Correção de método: o ponto do DRC cai num extremo
   compartilhado; o segmento certo se identifica pelo comprimento
   do relatório. Nenhuma rede abriu (unconnected ficou 1, só GND).
2. **Ilha R412-2**: busca em grade de ponto de via no fragmento do
   pour B.Cu (2,21 mm², x28,89–30,89/y27,51–29,15 local) com
   bloqueadores por camada mostrou ponto com **um único bloqueador**
   para via 0,30×0,15: **(29,05; 28,825) local**, no fragmento,
   encostando na borda oeste do pad R412-2; bloqueador Ap5 em
   In2.Cu (y=28,745). Rip-up do trecho Ap5 x28,2–30,085 em In2.Cu e
   re-rota por desvio norte na mesma camada
   (28,2;28,745)→(28,75;29,35)→(29,75;29,35)→(30,085;28,745),
   0,15 mm; via GND **0,30×0,15 mm** (anel 0,075) ligando o
   fragmento/pad ao plano In1.Cu. Script `fechamento_r412.py`.
   Sem jumper, sem deslocar componente, sem relaxar clearance
   (0,127 mantido; margens mais apertadas da via nova: 0,136 mm
   p/ AT1 em In2.Cu e 0,138 mm p/ AT0 em B.Cu).
   Nota de montagem: a via encosta na borda do pad (sobreposição
   ~0,10 mm no canto noroeste do pad) — conferir tenting/máscara
   com o fabricante/montador antes de fabricar.

## Empilhamento e regras (tier real declarado)

F.Cu sinal / **In1.Cu plano GND** (LT_POWER, não roteável) /
In2.Cu sinal / B.Cu sinal; pours GND também em F.Cu/B.Cu com
costura (107 vias em grade + vias dirigidas de ilha).
Sinal 0,15 mm, clearance 0,127 mm, +5V 0,30 mm, copper-edge
0,30 mm, hole clearance 0,20 mm, hole-to-hole 0,25 mm.
Via padrão 0,45×0,20 mm (705 vias); bolsões GND forçaram vias
menores: 0,40×0,20 (5), 0,35×0,15 (3) e mínimo real na placa
**0,30×0,15 mm, anel 0,075 mm** (3 vias, incl. a do fechamento) —
conferir capacidade do fabricante p/ drill 0,15/anel 0,075 antes
de fabricar. `.kicad_pro` gravado pelo `finish_3op.py` com esse
tier (min_via_diameter 0,30, min_via_annular_width 0,075).
Pads GND SMD: via própria p/ plano (100/120 em 0,20 mm de
trilha, restante por pour/costura/rip-up).

## Rodadas executadas (histórico)

- Freerouting 1.9.0, 30 passes do placement: 43 unconnected
  (5 redes de sinal + GND). Reparo A* fechou sinais em parte;
  stubs de TP (BLANK/EXEC/REGION/U12_EN) competem por canais.
- Incremental 12 passes sobre roteado: timeout 55 min sem SES.
- Freerouting 60 passes do placement (1ª tentativa morta pelo
  timeout interno na otimização; 2ª completou em ~2 h):
  só MODE1 + GND abertos. MODE1 fechado por A* (112,9 mm,
  sinal estático de modo — declarar).
- GND: via por pad SMD, pours F/B de volta, costura em grade,
  costura dirigida de ilhas e rip-up local (1–3 segmentos,
  re-rota A* entre componentes) fecharam todas as ilhas exceto a
  do R412-2. Deslocar R412 ±0,25–1,0 mm gerava clearance/
  solder-mask novos. Fechamento final acima, sem rodada fresca
  de Freerouting e sem jumper.

## Arquivos de fabricação (gerados por `finish_3op.py`, log `finish-4c.log`)

- `gerbers/` (9 Gerbers + drill + job): F_Cu.gtl 765.717 B,
  In1_Cu.g2 739.125 B, In2_Cu.g3 127.544 B, B_Cu.gbl 841.977 B,
  F_Mask.gts 15.511 B, B_Mask.gbs 21.313 B, F_Silkscreen.gto
  159.298 B, B_Silkscreen.gbo 41.612 B, Edge_Cuts.gm1 802 B,
  vram2-3op.drl 15.698 B (ferramentas 0,15/0,20/0,70/0,80/1,00/
  3,20 mm), drl_map.svg, job.gbrjob (4 camadas, 108,1×109,1 mm).
- BOM: `bom-3op.csv` agrupada (79 linhas, qty total 160,
  footprint real da placa) e `bom-base/opcao1/opcao2/opcao3.csv`
  (160 refs cada; idênticas entre si porque na v3 tudo é populado
  em todas as opções, exceto R305–R308 DNP — preset alternativo).
- Pick-place coordenadas locais: `pick-place-3op.csv` (160),
  `pick-place-top.csv` (87), `pick-place-bottom.csv` (73).
- `vram2-3op-top/bottom/in1-gnd/in2.svg`, `vram2-3op-top/bottom.png`,
  `vram2-3op.pdf`, `vram2-3op.kicad_pro` (tier real acima).

Scripts: `gen_3op.py` (4 camadas, In1 power), `route_3op.py`
(keepouts nas 4 camadas, In1 power no DSN), `check_3op.py`,
`cleanup_3op.py`, `stitch_3op.py`, `finish_3op.py`, reparos
`repair_astar.py`, `gnd_vias*.py`, `stitch_islands*.py`,
`ripup_gnd.py`, `ripup2_gnd.py`, `ripup_island2.py`,
`route_net2.py`, fechamento `fechamento_r412.py`. Estados:
`placement-v3-4camadas.kicad_pcb`, `routed-4c-60p.kicad_pcb`,
`pre-fechamento-1unconnected.kicad_pcb`,
`melhor-estado-4camadas.kicad_pcb` (final fechado).
Logs `route-4c-*.log`, `check-4c-*.log`,
`cleanup-dangling-final.log`, `finish-4c.log`,
`drc-report-3op.txt`, `netlist-check-3op.txt`.

## Pendências de exemplar (antes de fabricar)

Medidas do exemplar (lingueta, interna da caixa, amostra do
conector edge 2×25), altura topo estimada 16,7 mm/folga
6,3 mm a conferir, capacidade do fabricante p/ via
0,30×0,15/anel 0,075 e p/ via encostando no pad R412-2, e os
não elétricos declarados (silk/courtyard) se forem limpar.
Fabricação/compra só com aprovação expressa de Marcelo.
