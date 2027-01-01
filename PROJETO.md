# VRAM2 — projeto da placa (TXH + MCS + RHy + CHy, mapa glifos/atributos no U12, 2 chips, sem jumpers)

Preparado por Marcelo Coelho Silva.

**Revisão de 31/12/2026 (vigente): TXH + MCS + RHy + CHy, mapa novo,
2 chips.** GR8, HGR8 e MCS8 estão extintos (só como histórico datado
da revisão de 28/12/2026). No SG4 da COL32 com CSS=1
(`%010xxx1x`, 66 ou 67 com /BANK=1), o modo híbrido TXH entrega os
pinos de modo do MC6847 célula a célula da tabela de atributos, com
INV pelo bit 0 do atributo; glifos 128×12 moram em `$9800–$9DFF` e os
atributos, um plano só, em `$9E00–$9FFF`, os dois no U12 6116; a tela
de 6 KiB `$8000–$97FF` fica num 6264 só (saem U2 e o 245 U21).
Atributo e glifo leem em fases com latch. No gráfico A/G=1, os bits
6–5 da COL32 selecionam: `00` gráficos normais (`%100xxxxx`, GM e CSS
da COL32); `01` **MCS** (`%101xxxxx`) — 2 bits da TABG por byte de
tela, 1º bit CG6/RG6 e 2º bit paleta 1/2, GM forçado `110`/`111`;
`10` **RHy** (`%110xxxxx`, RH1/RH2/RH3/RH6) e `11` **CHy**
(`%111xxxxx`, CH1/CH2/CH3/CH6), numerados como os RG/CG, com o GM da
COL32 e a paleta (CSS) por 1 bit da TABG por byte de tela. A TABG
mora no início da área de glifos e a sobrescreve por desenho; os
atributos `$9E00–$9FFF` ficam intactos.
**Otimização de 31/12/2026 (vigente): seleção só COL32 + TA +
flip-flop, nenhum jumper.** JP2/JP3/JP5/JP6/JP8 obsoletos removidos;
JP1/JP7 substituídos pelos flip-flops `ATTR_Q`/`FONT_Q` da GAL de
estado; JP4 por AS80 direto. Decodes TXH/RHCH/MCS/ATTR_EFF na GAL B,
A9/A10_NF e CLK574 na GAL A, REGION na GAL de estado; saem
U24–U29, U31, U32 e U41. Graus: U12 6116 de 70 ns, GAL B
ATF22V10C-7, caminho crítico em 74ACT. Placar: 121 componentes,
190 redes, 734 pinos, 27 chips; simulação de 213.584 casos, 0
falhas; placa de 4 camadas refechada com DRC elétrico zero, silk
"SEM JUMPERS - COL32+TA".
Detalhe em
[ESTADO-E-DECISOES.md](ESTADO-E-DECISOES.md) e desenho da API das
ROMs B/C em `API-HIBRIDOS-ROM-BC-DESENHO.md`. O texto abaixo descreve
a revisão de 25–26/12/2026 (três opções, partição 4+2+2), preservada
em `historico/pre-txh-2026-12-28/` — onde houver conflito, vale a
revisão de 31/12/2026. Nada comprado ou fabricado.

Data: 25–26/12/2026. Ordem de Marcelo (25/12/2026): projetar a VRAM2
fisicamente compatível com a placa principal do MC-1000, substituindo a
plaquinha suspensa de VRAM, alojando fisicamente a RAM de vídeo e o
MC6847, ligada à placa-mãe só pelos conectores originais do MC6847 e da
plaquinha, aproveitando os 2 KiB acima dos 6 KiB lidos pelo MC6847 para
fonte de caracteres externa e tabela de atributos com "novos" modos
alternando os existentes no MC6847. A revisão v2 (25/12/2026, 23h54)
incorporou código de caractere de 8 bits/256 com a fonte externa ativa.
A **revisão v3 (26/12/2026)** incorpora a partição de Marcelo das 03:13
— três chips de VRAM, um fornecendo 4 KiB, o segundo 2 KiB e o terceiro
2 KiB de extensão não lido pelo MC6847 — com a alocação (b): atributo
na extensão, fonte na área livre do segundo chip em modo texto.

**Estado sem maquiagem: lógica v3 fechada e simulada; layout v3 em
2 camadas não fechou (170 unconnected, DRC elétrico zero nos demais
itens, netlist 837 pinos/0 divergências — detalhe em
`hardware/fonte-3opcoes/layout-2camadas-longa/LAYOUT-V3-2CAMADAS.md`)
e, por decisão de Marcelo (26/12/2026, 07:07), o layout passou a
4 camadas, mesmo contorno em L 108×109 mm e mesma altura, e fechou:
layout v3 em **4 camadas fechado: DRC elétrico zero item a item** (clearance, hole_clearance, unconnected, solder_mask_bridge, copper_edge_clearance, track_dangling, via_dangling, via_diameter, annular_width, hole_near_hole e shorting_items — todos 0), netlist 837 pinos/0 divergências, 5.326 trilhas (F.Cu 1.444/In2.Cu 1.899/B.Cu 1.983) e 716 vias (228 GND); não elétricos declarados: silk_overlap 175, silk_over_copper 55, courtyards_overlap 95, lib_footprint_issues 160. Gerbers de 4 camadas gerados (`gerbers/`: F_Cu, In1_Cu, In2_Cu, B_Cu, máscaras, serigrafias, Edge_Cuts, furação e job), BOM (`bom-3op.csv`, 79 linhas, qty 160, mais `bom-base/opcao1/opcao2/opcao3.csv`) e pick-and-place (`pick-place-3op.csv` 160; topo 87, baixo 73), com renders SVG/PNG e `vram2-3op.pdf`, em `hardware/fonte-3opcoes/layout-4camadas/`. Nada comprado ou fabricado.** Ressalva pré-fabricação: a última ilha GND (R412-2) foi ligada por via 0,30×0,15 mm ao plano In1.Cu após rip-up/re-rota do Ap5, e essa via encosta na borda do pad (sobreposição ≈0,10 mm) — conferir tenting/máscara e a capacidade do fabricante para drill 0,15 mm/anel 0,075 mm antes de fabricar. Fabricação e
compra só com aprovação expressa de Marcelo, depois das conferências
no exemplar e das conferências de osciloscópio no protótipo.

## Documentos

- [MANUAL-MONTAGEM-3OPCOES.md](MANUAL-MONTAGEM-3OPCOES.md) — população
  única, sem jumpers (seleção COL32+TA), onde carregar fonte e atributo
  ($9800), comandos, formatos de fonte, recarga após gráfico, cuidados.
- [ESTADO-E-DECISOES.md](ESTADO-E-DECISOES.md) — placar e decisões.
- `hardware/fonte-3opcoes/logica-v3/` — lógica vigente:
  `ESQUEMATICO-3OPCOES.md`, `circuit_3op.py` (netlist executável),
  `sim_3op.py`/`SIMULACAO.txt`, `BOM-LOGICA.csv`, GALs
  `gal-controle-a/b.pld/.jed` + `gal-estado.pld/.jed`,
  `VERIFICACAO-JEDEC.md`.
- `hardware/fonte-3opcoes/logica-v2/` e `logica/` — revisões anteriores,
  superadas pela v3.
- Layout v3 em **4 camadas** (`hardware/fonte-3opcoes/layout-4camadas/`):
  fechado, DRC elétrico zero item a item, netlist 837 pinos/0
  divergências; Gerbers de 4 camadas gerados (`gerbers/`: F_Cu, In1_Cu, In2_Cu, B_Cu, máscaras, serigrafias, Edge_Cuts, furação e job), BOM (`bom-3op.csv`, 79 linhas, qty 160, mais `bom-base/opcao1/opcao2/opcao3.csv`) e pick-and-place (`pick-place-3op.csv` 160; topo 87, baixo 73), com renders SVG/PNG e `vram2-3op.pdf`, em `hardware/fonte-3opcoes/layout-4camadas/`. O layout em 2 camadas
  (`layout-2camadas-longa/`, 170 unconnected) e o da v2
  (`layout-final/`, 237 unconnected) são histórico superado — não
  fabricar a partir deles.
- Base anterior (só atributos): `hardware/esquematico/`,
  `hardware/geometria/`, `hardware/gabinete/`, `hardware/layout/` —
  geometria e gabinete seguem valendo como referência mecânica.

## Conformidade com a especificação

1. **VRAM física na placa, partição 4+2+2, três chips sempre
   populados**: U1 fornece 4 KiB de tela ($8000–$8FFF, cobrindo
   /Y0+/Y1) — 6264 DIP-28 usando metade, A12=GND; não há SRAM 4K×8
   DIP-28 padrão (6232 é raro/caro e sem DIP-28 garantido), e o
   6264-metade fornece exatamente os 4 KiB pedidos no mesmo soquete.
   U2 6116 2 KiB de tela ($9000–$97FF, /Y2), guardando a fonte externa
   em modo texto. U12 6116 2 KiB de extensão ($9800–$9FFF, /Y3), não
   lido pelo MC6847, com a tabela de atributos. U1+U2 somam os 6 KiB
   lidos pelo MC6847.
2. **MC6847 físico na placa**: soquete torneado DIP-40 J2S na face de
   cima, deslocado +2,54 mm em x e +2,54 mm em y dos pinos torneados J2
   da face de baixo (interposer). Pino quadrado é proibido.
3. **Só dois conectores com a mãe, sem fio nem corte**: J1 pinos
   torneados 2×14 no conector da plaquinha suspensa; J2 pinos torneados
   2×20 no soquete original do MC6847. JP1–JP8 são jumpers de
   configuração e TP1–TP30 pontos de teste, não ligação com a mãe.
4. **Alocação (b) — atributo na extensão, fonte na área livre**: o
   texto ocupa 512 B ($8000–$81FF, no U1); a fonte só é lida em célula
   alfanumérica externa (texto), logo mora no U2 ($9000–$97FF, livre
   em modo texto); o atributo também é lido em modo gráfico com tela
   de até 6 KiB (plano de 512 B repetido a cada 512 bytes), logo mora
   na extensão U12, sempre disponível, com 4 planos de 512 B. Código
   (U1), atributo (U12) e linha da fonte (U2) são lidos **em paralelo,
   sem fases** — DDc válido a ~200–230 ns. Conflitos declarados: tela
   gráfica além de 4 KiB sobrescreve a fonte no U2 (recarregar ao
   voltar ao texto com fonte externa); célula alfa-externa com código
   em $9000–$97FF (/Y2) não tem fonte externa e cai para o byte de
   código.
5. **Latch 74374 da mãe (porta $80) é só sinalização**: os valores da
   porta chegam pelo soquete original e não têm caminho direto ao
   MC6847. O tratamento é na VRAM2: mux de modo U5/U6 (74HCT157) entre
   porta $80 e atributo latched (U8 74HCT574), mux DD U16/U17 entre DD
   da mãe e byte da fonte. Com atributo/fonte inativos, o mux passa os
   valores da porta $80 e DD originais — comportamento original. O
   limite de 7 bits/128 caracteres da ligação original não é limite do
   chip nem da VRAM2: o código é de **8 bits/256** com a fonte externa
   ativa.

## As três opções numa população única

A opção 3 vira a arquitetura base; as opções 1/2 seguem como
configuração por jumper (JP6 MODE1 / JP5 MODE0, shunt = 1, sem shunt
= 0), sem matriz população×modo e sem a dividida física da v2:

| JP6 JP5 | Modo | Atributo (U12) | Fonte (U2) |
|---|---|---|---|
| 0 0 | base | 4 planos de 512 B | — (FONT_EN ignorado) |
| 0 1 | 1 um-ou-outro | 4 planos, desligado se a fonte ligar | 256×8 ou 128×12 |
| 1 0 | 2 plano único | 1 plano, $9E00–$9FFF | 256×8 cheia ou 128×12, mistura por célula |
| 1 1 | 3 completo | 4 planos de 512 B | 256×8 ou 128×12, mistura por célula |

Formato da fonte por JP8 (FMT8), em **todos os modos**: shunt =
256×8 = 2.048 B exatos (código de 8 bits, o bit 7 da célula é código e
o inverso vem do atributo); sem shunt = 128×12 = 1.536 B (altura cheia,
sobram 512 B em $9600–$97FF). O 256×6 da dividida está extinto.
256×12 = 3.072 B não cabe em nenhum 6116 desta placa — o limite é o
tamanho da SRAM, não o código de 8 bits. Nas linhas 8–11 da célula no
formato 256, DDc é forçado a 0 (branco) pelo /G do mux DD. Fonte e
atributo desligados: máquina original, inverso = bit 7 como sempre.

**População única**: os três chips de VRAM e toda a lógica sempre
populados — 29 chips U, 156 componentes populados; único DNP é o
preset alternativo R305–R308. Trocar de opção é só JP5/JP6. **MAP
extinto**: o bit 2 do byte de comando da sequência mágica segue aceito
e é ignorado — o topo $9800–$9FFF é sempre a extensão e a fonte é RAM
comum em $9000–$97FF; a CPU vê sempre 8 KiB de RAM em $8000–$9FFF sob
a concessão /MS, dos quais o MC6847 lê os 6 KiB de tela. Detalhe no
manual.

## Lógica v3 — placar

- Netlist: **160 componentes, 210 redes, 837 pinos declarados**
  (v2: 174/237/907 — delta −14 componentes, −27 redes, −70 pinos).
- Simulação (`SIMULACAO.txt`): **93.368 casos, 0 falhas** — GALs contra
  especificação, sistema modos×região×ação×formato, atributo gráfico
  cíclico com tela de 6 KiB, fonte no U2, FONT_SEL com máscara /Y2, FA
  exaustivo (coberturas 256×8 = 2.048 e 128×12 = 1.536 exatas),
  FONT_SEL/branco/INV, sequência mágica, contador de linha, netlist.
- **3 GAL22V10** (U3 controle A, U22 controle B, U4 estado): JEDEC
  gerado e verificado por enumeração exaustiva, **0 divergências**,
  checksums de fusíveis **C85D0 / C9E4E / C91F3**. Suporte a ATF22V10 no
  gravador XGecu T48 **não verificável localmente** — conferir no Xgpro
  antes de gravar.
- Lógica discreta SOIC família HCT obrigatória (níveis 74LS); latch de
  atributo U8 sempre populado; contador de linha U11 74HCT161.

Fora do modelo, só o osciloscópio confirma no protótipo: instante de
amostragem de DD pelo MC6847, fase real RP/HS do contador de linha,
primeira célula pós-concessão /MS, glitch de modo/fonte na fronteira da
célula (inclusive /Y1→/Y2 em tela mista) e atrasos RC reais.

## Layout — 4 camadas por decisão de 26/12/2026, fechado

Marcelo insistiu em 2 camadas em 26/12/2026, 03:11 (recusou 4). A
rodada longa em 2 camadas (trilha 0,15 mm, clearance 0,127 mm, via
0,45×0,20 mm) não fechou: melhor estado com 170 unconnected, DRC
elétrico zero nos demais itens, netlist 837 pinos/0 divergências,
sem Gerbers/BOM finais. Em 26/12/2026, 07:07, Marcelo decidiu
**4 camadas**, mantendo o contorno em L 108×109 mm (7.032 mm²), a
altura (topo estimado 16,7 mm, folga estimada ≈6,3 mm) e os
componentes nas duas faces. O layout em 4 camadas **fechou**.

Empilhamento: F.Cu sinal / In1.Cu plano GND / In2.Cu sinal / B.Cu sinal, pours GND em F.Cu/B.Cu; sinal 0,15 mm, clearance 0,127 mm, +5V 0,30 mm, copper-edge 0,30 mm; via padrão 0,45×0,20 mm, mínimo real 0,30×0,15 mm com anel 0,075 mm (3 vias). Placar: layout v3 em **4 camadas fechado: DRC elétrico zero item a item** (clearance, hole_clearance, unconnected, solder_mask_bridge, copper_edge_clearance, track_dangling, via_dangling, via_diameter, annular_width, hole_near_hole e shorting_items — todos 0), netlist 837 pinos/0 divergências, 5.326 trilhas (F.Cu 1.444/In2.Cu 1.899/B.Cu 1.983) e 716 vias (228 GND); não elétricos declarados: silk_overlap 175, silk_over_copper 55, courtyards_overlap 95, lib_footprint_issues 160. Placa final
`melhor-estado-4camadas.kicad_pcb` (= `vram2-3op.kicad_pcb`, md5
`2a1d3cf36971e50908abebe7656ca782`). Gerbers de 4 camadas gerados (`gerbers/`: F_Cu, In1_Cu, In2_Cu, B_Cu, máscaras, serigrafias, Edge_Cuts, furação e job), BOM (`bom-3op.csv`, 79 linhas, qty 160, mais `bom-base/opcao1/opcao2/opcao3.csv`) e pick-and-place (`pick-place-3op.csv` 160; topo 87, baixo 73), com renders SVG/PNG e `vram2-3op.pdf`, em `hardware/fonte-3opcoes/layout-4camadas/`. Ressalva pré-fabricação: a última ilha GND (R412-2) foi ligada por via 0,30×0,15 mm ao plano In1.Cu após rip-up/re-rota do Ap5, e essa via encosta na borda do pad (sobreposição ≈0,10 mm) — conferir tenting/máscara e a capacidade do fabricante para drill 0,15 mm/anel 0,075 mm antes de fabricar.

## Gabinete

Cabe, condicional — folga estimada de ≈6,3 mm (topo do MC6847 e dos
chips soqueteados a 16,7 mm acima da placa-mãe contra teto estimado de
≈23 mm; SOIC no topo e na face de baixo não alteram o topo, mas os
SOIC de baixo pedem conferência de obstáculos sob braço e faixa no
exemplar). Condições e limiares em `hardware/gabinete/GABINETE.md`.

## Decisões de Marcelo registradas

1. VRAM e MC6847 físicos na VRAM2, ligação só pelos conectores originais
   da plaquinha suspensa e do MC6847; 2 KiB extras para fonte externa e
   tabela de atributos alternando modos existentes.
2. Três opções de fonte externa numa placa só (1 um-ou-outro, 2
   dividida na v2, 3 terceiro 6116), mais o modo base — na v3, opção 3
   como arquitetura base e opções 1/2 por JP5/JP6, população única.
3. Código de caractere de 8 bits/256 com a fonte externa ativa (o limite
   de 7 bits da ligação original não é limite do chip nem da VRAM2);
   inverso pelo atributo; desligado compatível com o original.
4. Compatibilidade física com a placa principal e cabimento no gabinete
   como requisitos.
5. Insistir em **2 camadas** no layout (26/12/2026, 03:11; recusou 4)
   — decisão superada pelo item 7 depois de a rodada longa não
   fechar (170 unconnected).
6. **Partição 4+2+2** (26/12/2026, 03:13): três chips de VRAM, um
   fornecendo 4 KiB, o segundo 2 KiB e o terceiro 2 KiB de extensão
   não lido pelo MC6847. Alocação adotada na lógica v3: atributo na
   extensão, fonte no segundo chip em modo texto.
7. **4 camadas** (26/12/2026, 07:07): mesmo contorno em L
   108×109 mm e mesma altura. O layout fechou com DRC
   elétrico zero e Gerbers/BOM/pick-and-place gerados.

Fabricação e compra só com aprovação expressa, depois das
conferências no exemplar — geometria conector×soquete (cotas J1×J2,
centros U18×U19, gênero/passo dos pinos torneados), altura sob o
teclado/tampa (plastilina), obstáculos na face de baixo sob
faixa/braço (SOIC, caixa do RF), marcação/orientação do MC6847
contra a serigrafia do J2S e altura dos shunts —, da conferência da
via do R412-2 e do drill 0,15 mm/anel 0,075 mm com o fabricante, e
das conferências de osciloscópio no protótipo.

Preparado por Marcelo Coelho Silva.
