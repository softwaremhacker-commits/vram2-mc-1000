# VRAM2 v3 — layout 4 camadas (decisão de Marcelo, 26/12/2026 07:07)

Preparado por Marcelo Coelho Silva.

## Revisão de 31/12/2026 — lógica otimizada (pacotes 1/2): FECHOU, DRC elétrico ZERO

Preparado por Marcelo Coelho Silva.

Reroteamento da placa de 4 camadas a partir da netlist otimizada
(121 componentes, 190 redes, 734 pinos; sem JP obsoletos, sem
U31/U32/U41, decodes TXH/RHCH/MCS/ATTR_EFF e FONT_SEL na GAL B,
A9_NF/A10_NF e CLK574 na GAL A, flip-flops ATTR_Q/FONT_Q na GAL de
estado). Revisão anterior preservada em
`historico/pre-otimizacao-logica-2026-12-31/`. Nada fabricado,
comprado ou publicado; fabricação/compra só com aprovação expressa
de Marcelo, depois das conferências no exemplar.

**Placar final** (`vram2-3op.kicad_pcb`, md5
`4bf058d77689a7d4c3cd16dd096f216f`): netlist **734 pinos, 0
divergências**; unconnected_items **0**. DRC elétrico item a item,
todos **0**: clearance, hole_clearance, hole_near_hole,
unconnected_items, solder_mask_bridge, copper_edge_clearance,
track_dangling, via_dangling, via_diameter, annular_width,
shorting_items (conferência `check_3op.py`, logs
`check-final-otimizada.log` e `check-final-pos-finish.log`,
relatório `drc-report-3op.txt`, repetida após o `finish_3op.py`
com o `.kicad_pro` de tier real — mesmo placar).
Não elétricos declarados, sem efeito elétrico: silk_overlap 127,
silk_over_copper 62, courtyards_overlap 54, lib_footprint_issues
121. Trilhas **5.413** (F.Cu 1.754 / In2.Cu 1.709 / B.Cu 1.950;
In1.Cu é plano GND), vias **780** (92 GND), larguras
0,15/0,20/0,25/0,30/0,50 mm. Contorno em L 108×109 mm, mesmo
placement final da revisão fechada anterior aplicado às 121 refs
sobreviventes. Silk vigente: "VRAM2", "TXH MCS RH CH", "SEM
JUMPERS - COL32+TA" e o crédito.

**Método**: placa gerada da netlist otimizada (`gen_3op.py`),
placement final da placa fechada anterior reaplicado
(`aplicar_placement_final.py`), cobre reaproveitado seletivamente
das redes com pinagem igual/subconjunto (4.945 segmentos e 660
vias; `reutilizar_cobre_otimizada.py`), redes alteradas fechadas
com A* dirigido e rip-up localizado (`astar_delta.py`,
`repair_astar.py` com contorno em L na simplificação,
`rip_window.py`), e dangling zerado por poda em lote com
bisseção e rollback (`poda_lote.py`/`remove_batch.py`, identificação
por comprimento), aparo de extremo livre até a primeira conexão
(`poda_trim.py`/`trim_batch.py`) e fechamento explícito do trecho
AS80. Tentativas de Freerouting completo/incremental foram
encerradas por lentidão e não fazem parte da rota final.

**Arquivos regenerados** (`finish_3op.py`, log
`finish-otimizada-2026-12-31.log`): `gerbers/` com 9 Gerbers
(F_Cu.gtl 133.706 B, In1_Cu.g2 1.026.856 B, In2_Cu.g3 117.820 B,
B_Cu.gbl 151.607 B, F_Mask.gts 13.762 B, B_Mask.gbs 18.307 B,
F_Silkscreen.gto 122.561 B, B_Silkscreen.gbo 36.236 B,
Edge_Cuts.gm1 802 B) + drill Excellon `vram2-3op.drl` (15.425 B;
ferramentas 0,15/0,20/0,70/0,80/3,20 mm) + mapa SVG + job;
`bom-3op.csv` agrupada (59 linhas, qty total 121, DNP R305–R308)
e `bom-base/opcao1/opcao2/opcao3.csv` idênticas entre si (121 refs
cada; população única, exceto R305–R308 DNP — os arquivos por opção
são legado de nome, a BOM vigente é a única); pick-place em
coordenadas locais `pick-place-3op.csv` (121 refs),
`pick-place-top.csv` (69) e `pick-place-bottom.csv` (52);
`vram2-3op-top/bottom/in1-gnd/in2.svg`, `vram2-3op-top/bottom.png`
(renders conferidos visualmente), `vram2-3op.pdf` e
`vram2-3op.kicad_pro` (tier real: sinal 0,15 mm, clearance
0,127 mm, +5V 0,30 mm, copper-edge 0,30 mm, hole clearance
0,20 mm, via mínima 0,30×0,15 mm com anel 0,075 mm — conferir
capacidade do fabricante antes de fabricar).

**Pendências de exemplar** (antes de fabricar): medidas do
exemplar (lingueta, interna da caixa, amostra do conector edge
2×25), altura/folga, capacidade do fabricante para drill
0,15 mm/anel 0,075 mm, osciloscópio das fases e os não elétricos
declarados (silk/courtyard) se forem limpar. Sem teste em
hardware: placar é de simulação da lógica e DRC/layout.

---

## Revisão de 28/12/2026 — TXH + mapa U12 + GR8/HGR8/MCS8: placa NÃO fechada

Preparado por Marcelo Coelho Silva.

A lógica nova (176 componentes, 242 redes, 955 pinos) foi gerada no
mesmo placement de 4 camadas, sem U2/U21 e com U33–U41 na área livre
oeste/sob o soquete do U12 (`vram2-3op.kicad_pcb`: 176 footprints,
242 redes, só os 24 segmentos protegidos do J2). O reroteamento
completo com Freerouting 2.1 (40 passes) foi interrompido após mais
de 25 minutos sem importar SES; tentativas incrementais anteriores
sobre a placa fechada antiga também não fecharam (selo exact-fit do
braço leste: AS80/CSS80/EXEC/REGION abertos). **Não há DRC, netlist
de cobre, Gerbers, BOM de placa nem pick-place novos desta revisão —
não fabricar.** O placar fechado abaixo é o da revisão de
26/12/2026, preservada em `historico/pre-txh-2026-12-28/`. Falta:
rerotear (Freerouting com mais passes/tempo ou rota manual do selo),
costura GND, reparos A*, DRC elétrico zero, netlist 955 pinos e só
então regenerar Gerbers/BOM/pick-place com `finish_3op.py`.

---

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

## Revisão 29/12/2026 — opção 3: FECHOU, DRC elétrico zero

Marcelo escolheu a opção 3 (ajuste maior de posicionamento, movendo
também SOIC antigos). Annealing dos 31 SOIC de lógica (HPWL
13.387→11.540 mm, cluster U34/U14/U15 desmontado), Freerouting 1.9
24 passes, GND por vias ao plano, reparos A* e fechamento final por
negotiated congestion da rede EXEC (rip de 9 segmentos de AT3/AT7/nWE
e reconexão em sequência), sem mover componente na etapa final.
Placar: netlist 955 pinos/0 divergências, 5.947 trilhas, 776 vias,
unconnected/clearance/hole/shorting/copper-edge todos 0; dangling
15+0 estruturais verificados; não-elétricos pré-existentes (silk
199/128/21, lib 176, courtyards 84). Gerbers/BOM/pick-place
regenerados nesta pasta; custo delta zero (mesma BOM 176 refs).
Rodada completa em `rodada-opcao3-a/` (+`fechar/`, `fechar2/`);
estado anterior preservado em
`~/workspace/projects/vram2/historico/pre-opcao3-fechada-2026-12-29/`.
Nada fabricado/comprado/publicado; fabricação só com aprovação
expressa e conferências no exemplar.

## Reconstrução 31/12/2026 — TXH/MCS/RHy/CHy: FECHOU, DRC elétrico zero

Especificação nova (GR8/HGR8/MCS8 extintos) aplicada sobre a placa
fechada de 29/12/2026, sem mover componente e preservando o resto
do cobre. Estado anterior preservado em
`~/workspace/projects/vram2/historico/pre-reconstrucao-2026-12-31/layout-4camadas/`
(placa md5 `b650c2cf0d63f4850e4b6b471327b1a2`, Gerbers, BOM,
pick-place, renders, PDF e este documento). Script:
`reconstrucao_2026_12_31.py` (fases em processos próprios, A* de
`repair_astar.py`); logs `check-reconstrucao-2026-12-31.log` e
`finish-reconstrucao-2026-12-31.log`.

1. **Renames de rede (só nome, cobre igual):** GR8→RHCH,
   nGR8→nRHCH, CSS_GR8→CSS_TA, MCS8→MCS, nMCS8→nMCS,
   MCS8_N1→MCS_N1, MCS_GM2→MCS_GM0, GM2_IN→GM0_IN; acrescido
   nGR8_1→nRHCH_1, que a lógica nova (`../logica-v3/circuit_3op.py`)
   já usava e a lista inicial não trazia.
2. **Correção MCS (GM forçado 011/111 → 110/111, CG6/RG6):** no
   mux U39 (GM_FORCE), a entrada forçada de GM0 (pino 3) passou de
   +5V para GM0_IN (vinda de U41.7) e a de GM2 (pino 10) passou de
   GM0_IN para +5V; GM1 forçado +5V (pino 6) e CSS forçado CSS_IN
   (pino 13) inalterados. Rip-up só dos rabos afetados: 3 segmentos
   +5V B.Cu até U39.3 (incl. a vertical x39,428, que só servia esse
   pino) e 5 segmentos GM0_IN B.Cu da via (31,559; 1,281) até
   U39.10; o tronco GM0_IN In2.Cu de U41 até essa via ficou.
   Re-rota A* (grade 0,1 mm, clearance 0,135 no raster, verificação
   geométrica 0,1275 no emit): +5V 0,30 mm até U39.10 em 1 segmento
   B.Cu de 3,18 mm — (38,7; −1,4)→(35,8; −2,7), a partir do tronco
   +5V B.Cu do pino 6 — e GM0_IN 0,15 mm até U39.3 em 5 segmentos,
   2 vias 0,45×0,20, 14,55 mm: F.Cu (31,6; 1,3)→(33,4; 4,9)→
   (33,5; 6,4), via, In2.Cu (33,5; 6,4)→(37,1; 6,4), via, B.Cu
   (37,1; 6,4)→(39,7; 3,1)→(40,7; 2,4, dentro do pad U39.3).
   Coordenadas locais (origem J1 pino 1, x leste, y norte, mm).

Placar (`check_3op.py`, repetido após o `finish_3op.py` com o
`.kicad_pro` regravado — mesmo placar): 176 componentes, 242
redes, netlist placa × lógica **955 pinos, 0 divergências**,
unconnected_items **0**, DRC elétrico **zero** (clearance,
hole_clearance, shorting_items, copper_edge_clearance,
solder_mask_bridge, via_dangling, annular_width etc. ausentes do
relatório). Não-elétricos pré-existentes inalterados: silk_overlap
199, silk_over_copper 128, silk_edge_clearance 21,
lib_footprint_issues 176, courtyards_overlap 84 e track_dangling
15 (mesmos 15 de 29/12). Trilhas 5.945 (F.Cu 1.799 / In2.Cu 1.867 /
B.Cu 2.279; In1.Cu plano GND), vias 778, larguras
0,15/0,20/0,25/0,30/0,50 mm. Placa vigente
`vram2-3op.kicad_pcb` md5 `225291eb58371b7edf5944b3b0bb70ad`.
Gerbers/drill, BOM (descrições já com RHCH/MCS/GM0_IN; pick-place
idêntico ao anterior), SVG/PNG topo/baixo/In1/In2 e PDF
regenerados nesta pasta com `finish_3op.py`. Nada
fabricado/comprado/publicado; fabricação só com aprovação expressa
e conferências no exemplar.
