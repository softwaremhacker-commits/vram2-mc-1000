# VRAM2 três opções — layout final (placa única em L, 2 camadas)

Preparado por Marcelo Coelho Silva.

Data: 25–26/12/2026. Layout executado nesta pasta
(`hardware/fonte-3opcoes/layout-final/`) a partir de
`../logica-v2/circuit_3op.py` (174 componentes, 237 redes, 907 pinos
declarados; delta código de 8 bits/256 incorporado: +U30/U31/U32,
+JP8/R15/C40–C42/TP28–TP30), `../layout-prep/PLACEMENT.md` reconciliado
com as refs reais e scripts adaptados de `../layout-prep/` + `../base/`.
Nada publicado, comprado ou fabricado.

## 0. Conformidade com a especificação reafirmada (25/12/2026 21:32)

Especificação de Marcelo: *"A vram2 deve conter fisicamente a RAM de
vídeo (vram) e o Mc6847. Se liga na placa principal do mc1000 pelos
conectores que estavam o próprio Mc6847 e a plaquinha suspensa da vram.
Em termos de lógica, vai aproveitar os 2kb extras (acima dos 6k que o
Mc6847 lê) para implementar a fonte de caracteres (rom externa).
Aproveitar também para implementar uma tabela de atributos criando
'novos' modos de vídeo (alternado em os existentes no Mc6847)."*

Ponto a ponto, como o layout cumpre:

1. **VRAM física na placa** — U1 6264 SRAM 8 KiB em soquete DIP-28
   (braço oeste, pino 1 local (−3,5; 25)), mais U2 6116 2 KiB
   atributo/fonte em soquete DIP-24 (pino 1 (−2; 43)) e o footprint
   soqueteado do terceiro 6116 U12 (DNP, opção 3, pino 1 (−2; 61)).
   A RAM de vídeo sai da plaquinha suspensa original e mora nesta placa.
2. **MC6847 físico na placa** — soquete torneado DIP-40 J2S na faixa
   (pino 1 (45,72; 2,74), topo), deslocado +2,54/+2,54 mm dos pinos
   torneados J2; o MC6847 é inserido neste soquete.
3. **Ligação só pelos dois conectores originais, sem fio nem corte** —
   (a) J2: pinos torneados 2×20 na face de baixo que entram no soquete
   do MC6847 da placa-mãe (interposer); (b) J1: pinos torneados 2×14 na
   face de baixo que entram no conector da plaquinha suspensa da VRAM
   (origem das coordenadas, pino 1 (0; 0)). Nenhum outro conector de
   ligação com a mãe existe na placa (JP1–JP7 são jumpers de
   configuração, TP1–TP27 pontos de teste). Passagens analógicas
   Y/φA/φB/CHB/RP (e CLK/DA0–12//MS//FS//HS/+5V/GND) são segmentos
   únicos curtos protegidos J2→J2S de 3,59 mm, sem tap nos analógicos;
   RP//FS//HS têm tap só para o contador de linha U11, como na lógica.
   DD não é mais passagem: DDm (mãe) e DDc (chip) são redes separadas
   ligadas pelo mux DD U16/U17.
4. **Os 2 KiB acima dos 6 KiB lidos pelo MC6847** — a janela
   $9800–$9FFF (topo dos 8 KiB) é onde a lógica aloja fonte externa e
   atributos (TOP_EN/U2_EN/U12_EN das GALs U3/U22; ver
   `../logica/ESQUEMATICO-3OPCOES.md`). No layout isso se traduz em:
   mux de endereço do U2 (U13–U15, coluna leste topo), mux de endereço
   do U12 (U18–U20, coluna leste baixo), contador de linha U11
   (faixa leste baixo), mux DD U16/U17 sob o J2S e os 0R de seleção
   FONT R201–R208 (topo) / R211–R218 (baixo) na fileira norte da faixa.
5. **Tabela de atributos alternando modos existentes célula a célula**
   — latch U8 74HCT574 (sempre populado, ATB direto) + mux de modo
   U5/U6 74HCT157 sob o J2S geram AG/AS/IE/GM/CSS/INV do lado chip
   (AG_C etc.) a partir do atributo, alternando entre os modos que o
   MC6847 já tem; FONT_SEL (U24–U27/U29) mistura a fonte externa só em
   célula alfanumérica externa.
6. **Relação com as três opções** — a leitura literal da especificação
   (fonte + atributos dividindo os 2 KiB extras) é a **opção 2
   (dividida)**. As opções 1 (um-ou-outro) e 3 (terceiro 6116) são
   variantes de montagem da mesma placa, da ordem anterior das três
   opções, escolhidas por população (POPULACAO) e jumpers JP5/JP6
   (MODE0/MODE1) + JP7 (FONT_EN). A placa física é uma só; o que muda
   é o que se solda (BOMs por opção nesta pasta).
7. **Divergências de placement declaradas** — 15 SOIC na face de baixo
   (não 12 como estimado no estudo: a lógica real tem 23 SOIC e 3 GALs
   DIP-24 estreito soqueteados; ver §2). Eles **não** interferem nos
   conectores J1/J2/J2S: ficam nos canais entre fileiras de pinos
   (sob U1/U2/U12, sob J1/J2S entre as fileiras) e na coluna leste,
   sem tocar os furos dos pinos torneados (DRC de clearance/hole no
   §4). Altura: SOIC de 1,75 mm na face de baixo, com a face inferior
   da placa a 7,0 mm da placa-mãe, deixa ≈5,2 mm até a mãe menos a
   protrusão dos pinos torneados — **conferência de obstáculos sob
   braço e faixa no exemplar continua obrigatória** (§6). O topo não
   muda: 16,7 mm estimados, folga de 6,3 mm estimada intacta (SOIC no
   topo tem 1,75 mm, muito abaixo dos soquetes DIP).

8. **Latch 74374 da mãe (porta $80) é só sinalização de entrada**
   (premissa reafirmada 25/12 23:47) — conferido pino a pino na PCB:
   os valores da porta chegam pelo soquete original como redes
   `AG80/AS80/IE80/GM0_80/GM1_80/GM2_80/CSS80/INV_MAE` (J2 pinos
   35/34/31/30/29/27/39/32) e **não** têm caminho direto ao MC6847:
   J2S recebe `AG_C/AS_C/IE_C/GM0_C/GM1_C/GM2_C/CSS_C/INV_C`, saídas
   do mux de modo U5/U6 (74HCT157, S=`ATTR_EFF` pino 1 dos dois).
   Com atributo inativo (`ATTR_EFF`=0) o mux passa os valores da
   porta $80 = comportamento original; com atributo ativo passa
   ATB7/ATB6/AS_SRC/ATB5/ATB4/ATB3/ATB2/ATB1 e `INV_NF` (U31, v2).
   DD idem: `DDm0–7` (J2) → mux DD U16/U17 (S=`FONT_SEL`, /G=
   `nG_DD` do U32 na v2, branco) → `DDc0–7` (J2S); fonte ativa
   substitui DD pela fonte externa, inativa passa DD da mãe.
   As passagens protegidas J2→J2S excluem DD e todos os pinos de
   modo (só GND/CHB/φB/φA//MS/DA0–12/+5V/Y/CLK/RP//FS//HS).
   Nenhum tap direto latch→MC6847 existe no layout.
9. **Código de caractere 8 bits/256 (v2)** — JP8/FMT8 (shunt=256,
   sem shunt=128×12 com pull-down R15): U30 mux FA7–FA10
   (S=FMT8) alimenta os muxes de endereço U14/U15 (U2) e U19/U20
   (U12); inverso pelo atributo (`INV_NF`, U31→U6.14). Opções 1/3:
   fonte 256×8=2048 exatos; opção 2: limite declarado da lógica-v2.

## 1. Placar

**NÃO FECHOU em 2 camadas.** Melhor estado (`melhor-estado-v2.kicad_pcb`
= `vram2-3op.kicad_pcb`): netlist v2 907 pinos, 0 divergências;
DRC elétrico zero exceto **237 unconnected** (33 GND + 204 sinal).
Sem Gerbers/BOM finais (só com DRC elétrico zero). Rodadas sérias:
v1 100 passes timeout 58 min sem SES; v2 20 passes interrompida por
restart aos 35 min; v2 4 passes completa (250 unconnected) +
reparo incremental protegido 6 passes (244, +3 clearance da
passagem GND — keepout corrigido no DSN) + v2 16 passes
interrompida por restart aos 57 min sem SES. Gargalo e menor
mudança no §4.

## 2. Placement (reconciliado com as refs reais)

Coordenadas locais: origem J1 pino 1, x leste, y norte (mm);
KiCad kx = x+15, ky = 112−y. Contorno em L 108×109: faixa
x −7..101, y −7..23 + braço x −7..41, y 23..102 (7.032 mm²).
DIP/pinheader/radial: posição = pino 1; SOIC/0805/TP/H: centro.
Tabela completa executável em `common_3op.py` (PLACE, 163 refs).

- **Braço oeste (topo, soquetes)**: U1 6264 (−3,5; 25), U2 6116
  (−2; 43), U12 6116 DNP (−2; 61), U3 GAL controle A (−3,5; 79),
  U22 GAL controle B (−3,5; 89,5) — todos rot 90, fileiras E–O.
  U4 GAL estado vertical na coluna leste norte (39,62; 68, rot 180).
- **SOIC topo (8)**: coluna leste sul U13/U14/U15 (mux endereço U2,
  x 35,2, y 27/37,5/48) e U27 (y 58,5); sobre o J1 U9/U10/U24
  (y 7,6, x 8/20/31). (U5/U6/U7/U8 convertidos DIP→SOIC como no
  estudo; GALs mantidas DIP-24 estreito soqueteadas.)
- **v2**: U30 mux FA face de baixo coluna leste (35,2; 61,8), U31/U32 face de baixo leste do braço (37,2; 75/86) entre as fileiras do U4 — U4 deslocado −2,54 mm em x (39,62→37,08) e U18/U19/U20 −4,5 mm em y para caber; JP8 (31; −4,5) topo sul, R15 face de baixo, C40–C42, TP28–TP30; C11 −5 mm sul (pad GND sobrepunha U13-9), C12 p/ (98; 14), D2/R8 reposicionados. SOIC face de baixo: 18 no total.
- **SOIC face de baixo (15 na v1)**: canais sob as memórias U7 245
  (12; 32,6), U8 574 (12; 50,6), U21 245 opção 3 (12; 68,6) +
  gates U25/U26/U29 (25; 32,6/50,6/68,6); coluna leste
  U20/U19/U18 mux endereço U12 (35,2; 34/45/56); faixa sob J2S
  U16/U17 mux DD (51/62; 9,1), U5/U6 mux modo (73/84; 9,1),
  U11 contador (94; 9,1); sob J1 U23/U28 atrasos (8/20; 7,6).
- **Passivos**: JP1–JP4 sul oeste, JP5–JP7 sul sob J2S (48/57/66;
  −4,5); 0R FONT fileira norte da faixa y 21,2 (R201–208 topo,
  R211–218 baixo, pares opostos); pull-down FONT R401–408 sul baixo
  leste, pull-down AT R411–418 coluna leste baixo x 29,8; preset
  R301–308 sul baixo leste y −1,8; desacoplamento 29× 100 nF
  (C1–C10, C21–C39) em fileiras livres norte/sul baixo, canais sob
  memórias e coluna leste topo — nem todos junto ao VCC do chip
  (declarado: são só +5V/GND; C12 100 nF junto ao soquete do MC6847
  no sul, C11/C16 radiais 10 µF em (38; 17,5) e (30; 98) — C16
  remoto do J2S, declarado); TP1–TP19 coluna oeste do braço
  x −5,5, TP20–TP27 fileira norte da faixa; H1–H4 como na base.
- **Correção de footprint declarada**: a lógica declara
  `SOIC-20_3.9x12.8mm_P1.27mm` para U7/U8/U21, que não existe na lib
  KiCad 7.0.11 nem como encapsulamento real de 74HCT245/574 SOIC
  (são largos 7,5 mm). O layout usa `SOIC-20W_7.5x12.8mm_P1.27mm`
  (mapeado em `gen_3op.py`, BOMs corrigidas). Conferir na compra:
  74HCT245D/574D em SOIC-20W (DW).

## 3. Regras

2 camadas; sinal 0,20 mm / clearance 0,15 mm; via 0,6/0,3 mm;
+5V classe power 0,40/0,15 mm; plano GND nas duas faces (preenchimento
sólido, ilhas removidas, costura de vias `stitch_3op.py`); copper-edge
0,30 mm; hole clearance 0,25 mm. Passagens J2→J2S protegidas no DSN
(23 segmentos, DD fora). GND fora do DSN (fecha pelo plano); redes de
pino único S0/S1/P0 fora do DSN. Freerouting 1.9.0
(`~/.cache/pl48-tools/freerouting-1.9.0.jar`), pcbnew 7.0.11.

## 4. DRC e netlist

Melhor estado (4 passes + stitch GND 112 vias + cleanup; trilhas
2043, vias 253, larguras 0,20/0,25/0,40/0,50):

- netlist: **907 pinos conferidos, 0 divergências** (logica-v2).
- clearance **0**, solder_mask_bridge **0**, copper_edge **0**,
  hole_clearance/hole_near_hole **0**, dangling **0**.
- **unconnected_items 237**: GND 33 (ilhas de plano que a costura
  não alcançou), sinal 204 em ~120 redes — maiores: Dp6 5, Dp1 4,
  FMT8/AT0–AT5/AT7/Dp0/Dp3/Ap6 3 cada, resto 1–2 (lista completa em
  `netlist-check-3op.txt`/`drc-report-3op.txt`). AT/ATB **não**
  fecharam também aqui (AT0–5, AT7 com 3 cada; ATB0–7 na lista).
- Não elétricos: silk_overlap 184, silk_over_copper 56,
  courtyards_overlap 104, lib_footprint_issues 174 (1/componente,
  lib não associada no projeto gerado por script).
- Placement v2 sozinho já tinha clearance/solder/borda/furo zero
  (499 unconnected); o roteamento de 4 passes ligou ~half das
  conexões. Incremental protegido rendeu pouco (250→244) porque a
  fiação protegida bloqueia o rip-up — rodada fresca longa é o
  caminho, mas 16 passes não terminaram em 57 min (CPU dividida
  com outras frentes; 4 passes levaram 21 min).
- **Gargalo quantificado**: 204 conexões de sinal abertas em
  ~120 redes distribuídas pelo braço (x20–40/y20–60 concentra
  ~88 dos endpoints) e faixa — não é um corredor único, é a
  densidade geral: 174 comps/237 redes/907 pinos em 7.032 mm²
  2 camadas, via 0,6/0,3, trilha 0,20/clearance 0,15.
- **Menor mudança que fecha (decisão de Marcelo)**: (a) 4 camadas,
  mesmo contorno/altura, PCB +50–100% estimado (base §5b) — fecha
  com folga o gargalo de densidade; ou (b) manter 2 camadas e
  pagar rodada fresca longa (32–64 passes, horas de CPU dedicada,
  sem garantia: extrapolando 4p=250→inc6=244, o ganho por passe
  cai; fechamento incerto) e/ou via 0,5/0,25 + trilha 0,15
  (regras mais apertadas de fabricação, conferir no fabricante).
  Recomendação: 4 camadas.

## 5. Arquivos

Nesta pasta: `vram2-3op.kicad_pcb`/`melhor-estado-v2.kicad_pcb`
(melhor estado, não fabricável), `placement-v2.kicad_pcb`
(placement v2 limpo), `routed-v2-4p.kicad_pcb`,
`routed-v2-inc6.kicad_pcb`, scripts `gen/route/check/finish/
cleanup/stitch/common_3op.py` (common aponta p/ `../logica-v2/`),
`drc-report-3op.txt`, `netlist-check-3op.txt`, logs de rodada.
Gerbers/drill/BOM por opção/pick-place/renders **não gerados**:
só com DRC elétrico zero (`finish_3op.py` pronto, usa POPULACAO
da logica-v2). Nada publicado, comprado ou fabricado.

## 5b. Lição da placa sem fonte (corredor AT/ATB)

A frente anterior (placa sem fonte) não fechou: 24 unconnected
(12 GND de zona + 12 sinal em AT0–3, AT7, ATB0/1/3/4, Dp2, nY3),
gargalo no corredor U2/U7/U8 × coluna U5/U6 do braço norte saturado
em 2 camadas via 0,6/0,3. Nesta placa o braço foi refeito (SOIC +
face de baixo, U5/U6 na faixa sob J2S, U7/U8 nos canais sob as
memórias) exatamente para aliviar esse corredor; o placar do §4
mostra se AT/ATB fecharam aqui. Se não fechar em 2 camadas dentro
do contorno/altura, 4 camadas é decisão de Marcelo.

## 6. Altura, cabimento e conferências no exemplar

- Topo estimado 16,7 mm acima da placa-mãe, folga estimada 6,3 mm
  (pilha da base; U12 soqueteado entra na mesma pilha dos outros
  DIP largos; SOIC de topo 1,75 mm não altera).
- Face de baixo a 7,0 mm da placa-mãe; SOIC de baixo 1,75 mm →
  ≈5,2 mm livres até a mãe, menos protrusão de pinos torneados/
  soquetes por baixo.
- **Conferir no exemplar antes de fabricar**: obstáculos sob braço e
  faixa na altura dos 15 SOIC de baixo (componentes altos da mãe sob
  U1/U2/U12, coluna leste e faixa); altura de shunt JP5–JP7 contra
  MC6847/teclado; soquete do U12 populado vazio × só footprint;
  encapsulamento SOIC-20W dos 245/574 na compra; soldagem dos dois
  lados (SOIC de baixo: reflow/cola ou manual após o topo).
