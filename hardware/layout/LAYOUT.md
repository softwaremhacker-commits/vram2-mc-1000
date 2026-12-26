# VRAM2 — layout KiCad (estado alcançado, NÃO fabricar ainda)

Preparado por Marcelo Coelho Silva.

Data: 25/12/2026. Fonte da verdade: `../esquematico/ESQUEMATICO.md` seção 10;
geometria: `../geometria/GEOMETRIA.md` (réplica, a conferir no exemplar).

## Placar final desta rodada

- **Placement completo e netlist conferida**: 76 footprints, 129 redes,
  **416 pinos conferidos por script contra a seção 10, 0 divergências**
  (`netlist-check.txt`, `check_vram2.py`).
- **Entalhe do L corrigido**: a causa era ordem no `route_vram2.py` — o
  keepout do entalhe era inserido no DSN e depois apagado pela regex que
  removia keepouts exportados. Corrigido (remover antes, inserir depois,
  com assert), boundary recuado 0,5 mm e keepout do entalhe nas duas faces
  (local x≥40,6, y≥22,6). Nova rodada Freerouting 1.9.0 (100 passes,
  15 min 47 s + 21 s de otimização): 1.884 segmentos e 143 vias importados;
  total na placa **1.916 trilhas e 346 vias** (inclui 203 vias de costura
  GND e 32 passagens J2 pré-roteadas). **Nenhuma trilha fora do contorno.**
- **DRC final (`drc-report.txt`): 219 violações — `unconnected_items` 21,
  `clearance` 8, `copper_edge_clearance` 0**, `courtyards_overlap` 34,
  `solder_mask_bridge` 6, `silk_overlap` 45, `silk_over_copper` 28,
  `silk_edge_clearance` 1, `lib_footprint_issues` 76 (bibliotecas do
  sistema sem tabela no projeto; `fp-lib-table` criada com
  `${KICAD7_FOOTPRINT_DIR}`, mas o DRC standalone não a carrega).
  `items_not_allowed` e `text_height` zerados. **Não fabricar/comprar
  neste estado** (21 conexões abertas e 8 clearances).
- **Não conectados (21)**: `GND` 14 (ilhas/pads do plano), `+5V` 3,
  `AT1` 2, `AT4` 1, `AT6` 1. As 14 redes de modo do entalhe
  (`ATTR_EN, AS_SRC, AG80, AG_C, AS_C, GM0_80, GM0_C, GM1_80, GM1_C,
  GM2_80, GM2_C, IE80, IE_C, INV_C`) e `ATTR_Q`, `nWE64`, `nWE_D`
  **fecharam** pelo corredor válido.
- **Gargalo exato nº 1 — fileira R101–R108**: vertical entre U2 (fileira
  norte y=64,24) e U7 (fileira sul y=69) não cabe: o 0805 vertical ocupa
  ±1,54 mm e os pads das duas fileiras deixam só ~3,06 mm livres. Na
  posição final (y=67,1, +0,6 mm ao norte da original) os 8 `clearance`
  e os 6 `solder_mask_bridge` são pads R101–R108 × pads do U7 (actual
  0,000–0,083 mm). Correção já preparada nos scripts (ver abaixo): girar
  a fileira para horizontal (rot 0, y=66,62, pino 1 oeste=ATB).
- **Gargalo exato nº 2 — `+5V`**: nesta placa foi roteado a 0,50 mm com
  clearance 0,20 mm na classe power do DSN (a edição para 0,15 não pegava
  no script) e restaram 3 conexões abertas, como na rodada anterior.
  Scripts já corrigidos para **0,40 mm / clearance 0,15 mm**.
- **GND**: plano nas duas faces com conexão sólida e **remoção de ilhas
  isoladas** (`ISLAND_REMOVAL_MODE_ALWAYS`); costura densa nova
  (`stitch2_vram2.py`, 203 vias só onde há plano preenchido nas duas
  faces e longe de furos de pad). Isso levou `unconnected` de 31 → 21
  sem gerar `via_dangling`/`hole_near_hole`. Restam 14 itens GND: pads
  cercados por trilhas nas duas faces, a fechar com pontes dirigidas.
- **Rodada 2 interrompida**: com R101–R108 horizontais e `+5V` 0,4/0,15
  já nos scripts, uma segunda rodada completa foi interrompida aos
  ~11 min (antes de gerar SES) por decisão de finalizar com o melhor
  estado alcançado. Por isso **não há `vram2.ses`** neste estado e o
  `vram2.dsn` presente é o export direto da placa final (sem as edições
  de roteamento). Estado anterior ao fechamento guardado em
  `backup-pre-close/` (placa com trilhas no entalhe, DSN/SES/DRC antigos
  e a placa roteada sem costura).

## Geometria e contorno

Coordenadas locais: origem = J1/U18 pino 1 (0,0), x leste, y norte (mm).
No KiCad: `kx = x+15`, `ky = 112−y`.

- **J1** (pinos torneados 2×14, face baixo): pino 1 (0,0), pino 14 (33,02,0),
  pino 15 (33,02,15,24), pino 28 (0,15,24) — DIP-28 largo, passo 2,54.
- **J2** (pinos torneados 2×20, face baixo): pino 1 (43,18,0,2),
  pino 20 (91,44,0,2), pino 21 (91,44,15,44), pino 40 (43,18,15,44).
- **J2S** (soquete DIP-40 do MC6847, face cima): pino 1 (45,72,2,74),
  pino 20 (93,98,2,74), pino 21 (93,98,17,98), pino 40 (45,72,17,98).
  **Deslocamento declarado: +2,54 mm em x E +2,54 mm em y** em relação aos
  pinos torneados. Só +2,54 em x faria cada furo do soquete coincidir com o
  furo do pino torneado vizinho (o passo é 2,54) — sem o deslocamento em y
  não há furos separados nem quebra dos pinos de modo. Conferir no exemplar
  se o chip deslocado para nordeste não bate em módulo de RF/teclado.
- **Contorno em L**: faixa leste–oeste x −7..101, y −7..23 (108×30 mm) +
  braço norte x −7..41, y 23..102 (48×79 mm); caixa total 108×109 mm,
  área ≈7.032 mm². Braço até y=102 (a plaquinha original ia até ≈105
  locais pela fotogrametria; conferir altura/obstáculos).
- **Furos de apoio M3 Ø3,2**: H1 (−5,100), H2 (38,100) no topo do braço,
  H3 (98,−4) na extremidade leste da faixa, H4 (−4,5,20) no oeste da faixa.
  Keepouts de r=2,0 mm ao redor (reduzidos de 3,0: pegavam o pad 24 de U4;
  pads liberados no keepout, só trilhas/vias proibidas).

## Placement

- U1 6264 (soquete DIP-28 largo) pino 1 (−3,5,28) e U2 6116 (soquete
  DIP-24 largo) pino 1 (−2,49), eixo leste–oeste no braço, pinagem alinhada
  com a do J1 (A′/D′ sobem quase retos).
- U7 74HCT245 pino 1 (−1,69); U3/U4 GAL pino 1 (−3,5,79,5)/(−3,5,89,5),
  eixo leste–oeste no norte do braço. **ATF22V10C DIP-24 é estreito
  (300 mil, fileiras a 7,62 mm)** — datasheet Atmel/Microchip, encapsulamento
  24P3 "0.300\"/7.62mm Wide"; footprint `DIP-24_W7.62mm_Socket`, não o largo.
- U6/U5 74HCT157 e U8 74HCT574 (DNP) na coluna leste do braço
  (fileiras x=32/39,62; y 28–45,78 / 49–66,78 / 70–92,86), perto da faixa
  do J2. R101–R108 (0 Ω direto) em fileira vertical y=67,1 entre U2 e U7
  (ver gargalo nº 1 — girar para horizontal na próxima rodada);
  R111–R118 (0 Ω latch, DNP) em coluna x=29,3, y=72–93, entre GALs e U8.
- U9 74HCT14 e U10 74HCT86 (DNP) na faixa livre entre as fileiras do J1
  (y=4/11,62) — corpos sobre a área do conector, pinos torneados por baixo;
  conferir altura.
- JP1–JP4 pinheader 1×3 na faixa sul (y=−4,5; x −3/6/15/24), com
  serigrafia de posição ("JP1 2-3 AUTO" etc., texto 0,8 mm); R1–R4
  pull-downs logo ao norte; D1 LED + R8 na faixa sul (x≈35–38,5),
  serigrafia "ATTR".
- Passivos: **0805 SMD** para R1–R8, R101–R118, C1–C10, C12–C15 e D1
  (LED 0805, pino 1 = catodo); C11/C16 eletrolíticos radiais Ø5 P2,5.
  Desacoplamento 100 nF junto a cada chip (C1–C10), C11 junto ao J1,
  C12 100 nF (movido para x=82,5) + C16 10 µF junto ao soquete do MC6847.
  C8 movido para (28,8, 67,8), fora do pad de R108.
- TP1–TP13 conforme esquemático + **TP14 (INV lado mãe)**, acréscimo: a
  seção 10.2 manda esse pino "só TP" mas ele não estava na lista de TPs.
  Referências dos TPs deslocadas para o sul do pad; referências de
  R101–R118 ocultas (grupo rotulado "0R direto R101-108").
- Serigrafia: "VRAM2", crédito apenas "Preparado por Marcelo Coelho Silva.",
  "J1 pino1", "J2 pino1", "J2S pino1", posições dos jumpers, "DNP" em
  U8/R111–R118 e U10. Restam 45 `silk_overlap` + 28 `silk_over_copper`
  (warnings; contorno de soquete × referência vizinha na maior parte).

## Regras e roteamento

- 2 camadas. **Regras da placa final: trilha de sinal 0,20 mm, clearance
  0,15 mm, alimentação (+5V) 0,50 mm, via 0,6/0,3 mm** — desvio declarado
  do padrão pedido (0,25/0,20), dentro do piso autorizado (0,2/0,15); com
  0,25/0,20 o autorouter não escapava entre pads DIP/SOIC. Passagens J2
  pré-roteadas a 0,25 mm (0,50 em +5V/GND). Próxima rodada já preparada
  com +5V a 0,40 mm / clearance 0,15 mm (ver gargalo nº 2).
- **Plano de terra nas duas faces** (zona GND F.Cu+B.Cu, conexão sólida,
  ilhas isoladas removidas, clearance 0,15) + 203 vias de costura.
  Restam 14 itens GND não conectados.
- **Analógicos curtos sem tap**: Y, φA, φB, CHB, RP são um único segmento
  diagonal torneado→soquete de **3,59 mm** cada, pré-roteado e protegido no
  DSN; idem DA/DD/CLK/HS/FS/MS/VCC/GND de passagem (32 segmentos).
  CLK total 11,37 mm (passagem + TP11); DA0 total 75,33 mm (passagem +
  TP1 + R6 do atraso do latch).
- DRC por `pcbnew.WriteDRCReport` (`drc-report.txt`): o kicad-cli 7.0.11
  **não tem** subcomando `pcb drc` (só `pcb export`).

## Arquivos

- `vram2.kicad_pcb`, `vram2.kicad_pro`, `fp-lib-table` — placa, projeto
  (regras 0,2/0,15, classe `power` +5V 0,5 mm) e tabela de bibliotecas.
- `vram2.dsn` — export Specctra da placa final (sem edições); **sem
  `vram2.ses`** (rodada 2 interrompida antes do SES). DSN/SES da rodada
  com entalhe em `backup-pre-close/`.
- `drc-report.txt`, `netlist-check.txt`, `freerouting-run.log`
  (log da rodada 2 interrompida; o da rodada válida foi sobrescrito —
  tempos declarados acima vêm da saída daquela rodada).
- `gerbers/` — Gerbers (F/B Cu, Mask, Silk, Edge_Cuts) + drill Excellon +
  mapa, regenerados do estado final (**não fabricar**: 21 conexões abertas
  e 8 clearances R101–R108 × U7).
- `bom.csv` (44 linhas agrupadas, DNP marcado), `pick-place.csv`
  (76 footprints, coordenadas locais com origem no J1 pino 1).
- `vram2-top.svg/.png`, `vram2-bottom.svg/.png`, `vram2.pdf` — renders
  regenerados do estado final.
- Scripts: `circuit_vram2.py` (netlist seção 10), `gen_vram2.py`
  (placement/contorno/plano/passagens — **já com R101–R108 horizontais e
  ilhas GND removidas, ou seja, um passo à frente da placa final**),
  `route_vram2.py` (DSN→Freerouting 1.9.0→SES, keepout do entalhe
  corrigido, +5V 0,4/0,15), `route_missing_vram2.py` (reparo incremental
  só nas redes nomeadas, resto protegido — não executado),
  `stitch2_vram2.py` (costura GND densa), `cleanup_vram2.py`
  (courtyards/serigrafia), `check_vram2.py`, `finish_vram2.py`,
  `stitch_vram2.py` e `repair_vram2.py` (superados, registro).

## Próximos passos (antes de qualquer fabricação)

1. Rodar a rodada 2 já preparada (`gen_vram2.py` + `route_vram2.py 100
   ~/.cache/pl48-tools/freerouting-1.9.0.jar`): R101–R108 horizontais
   devem zerar os 8 `clearance`/`solder_mask_bridge` e o +5V 0,4/0,15
   deve fechar as 3 conexões. Estimativa pela rodada válida: ~16 min.
2. Se restarem poucas redes, fechar com `route_missing_vram2.py`
   (incremental, com `--rip` das bloqueadoras) em vez de rodada completa;
   pontes GND dirigidas aos pads cercados restantes.
3. Limpar courtyards restantes (34, maioria soquete × vizinho) e serigrafia.
4. Conferir no exemplar: cotas J1×J2 da réplica, deslocamento NE do
   soquete, altura sob teclado/tampa, obstáculos sob faixa sul (jumpers) e
   sob o braço, gênero/passo dos pinos torneados.
5. Só então regenerar Gerbers e considerar protótipo.

## Rodada de fechamento 25–26/12/2026 — placar (não fechou)

Preparado por Marcelo Coelho Silva.

Executada a segunda rodada preparada: R101–R108 horizontais rotação 0
y=66,62; +5V a 0,40 mm com clearance 0,15 mm. Resultado no melhor estado
(`backup-rodada2-pre/vram2-missing6-island0.kicad_pcb`, restaurado como
`vram2.kicad_pcb`): **clearance 0, solder_mask_bridge 0, hole_clearance 0,
copper_edge_clearance 0**; **unconnected_items 24** — 12 itens de zona GND
(fragmentos do plano F.Cu) e 12 conexões de sinal em 11 redes:
AT0, AT1, AT2, AT3, AT7, ATB0, ATB1, ATB3, ATB4, Dp2, nY3.
Netlist reconferida: 416 pinos, 0 divergências. Avisos restantes:
silk_overlap 45, silk_over_copper 28, silk_edge_clearance 1,
courtyards_overlap 27, lib_footprint_issues 76, track_dangling 10,
via_dangling 3. Regras mantidas: sinal 0,20 mm, clearance 0,15 mm,
via 0,6/0,3.

Tentativas que não fecharam: reparo incremental Freerouting 2.1.0
(40+60 passes, 12 conexões presas com fiação protegida); rip amplo de
29 redes vizinhas + 80 passes (timeout de 1.500 s sem SES); reroteamento
completo Freerouting 1.9.0 100 passes (auto-routing concluiu em
8–23 min, mas a otimização não terminou dentro do teto e nenhum SES foi
gravado); roteador A* dirigido próprio (componentes fragmentados,
sem caminho limpo). Gargalo: o corredor entre U2/U7/U8 e a coluna
U5/U6 no braço norte está saturado em 2 camadas com via 0,6/0,3 —
as redes AT/ATB precisam cruzar Dp/Ap/ATL já roteadas e não há
canal livre sem deslocar componentes.

Menor mudança que fecha, a decidir por Marcelo: (a) 4 camadas mantendo
o posicionamento (custo de PCB maior, sem redesenho mecânico); ou
(b) alargar o braço norte para leste / reposicionar U8, o que exige
revalidar geometria e cabimento no gabinete. **Gerbers do estado
parcial não servem para fabricar e não foram regenerados como
fechados.** Fabricação segue dependendo das conferências mecânicas
no exemplar e da aprovação expressa de Marcelo.

JEDEC gerado e verificado: ver `../esquematico/VERIFICACAO-JEDEC.md`
(gal-controle.jed e gal-estado.jed, equivalência exaustiva contra os
.pld, 0 divergências). Suporte a ATF22V10/GAL22V10 no XGecu T48:
não verificável localmente — conferir no Xgpro antes de gravar.
