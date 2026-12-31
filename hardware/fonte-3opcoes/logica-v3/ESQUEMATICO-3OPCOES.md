# VRAM2 — TXH + mapa glifos/atributos no U12 + RH/CH/MCS, 2 chips (lógica/esquemático)

Preparado por Marcelo Coelho Silva.

Revisão de 28/12/2026, com as especificações de Marcelo do mesmo dia:
(1) modo híbrido **TXH**; (2) **mapa novo** — glifos 128×12 no início do
último chip de 2 KiB e atributos nos últimos 512 bytes, um plano só;
(3) autorização de **2 chips** (6 KiB + 2 KiB) se facilitar a montagem —
adotada; (4) modos híbridos gráficos pelos bits 7–5 da COL32.
**Reconstrução de 31/12/2026** (especificação vigente): TXH
`%010xxx1x`; gráficos normais `%100xxxxx`; **MCS** `%101xxxxx`;
**RHy** `%110xxxxx` e **CHy** `%111xxxxx` (seções 2b/2c). Os nomes
anteriores dos modos híbridos estão extintos; sinais renomeados
(RHCH, nRHCH, CSS_TA, MCS, nMCS, MCS_N1, MCS_GM0, GM0_IN) e dois
defeitos corrigidos: o CH não força mais GM e o MCS força
GM=`110`/`111` (CG6/RG6), não `011`/`111`.
Revisões anteriores preservadas em `historico/pre-txh-2026-12-28/`
(fechada, 3 chips 4+2+2, fonte no U2, quatro planos),
`historico/pre-mapa-2026-12-28/`, `historico/pre-gr8-2026-12-28/`,
`historico/pre-mcs8-2026-12-28/` e
`historico/pre-reconstrucao-2026-12-31/` (estado imediatamente
anterior a esta reconstrução).
Nada fabricado, comprado ou publicado.

## 0. Mapa vigente

| Endereço (janela) | Chip | Conteúdo |
|---|---|---|
| `$8000–$97FF` (6 KiB, /Y0+/Y1+/Y2) | U1 6264 | tela lida pelo MC6847 |
| `$9800–$9DFF` (1.536 B, /Y3) | U12 6116 | glifos 128 caracteres × 12 linhas |
| `$9E00–$9FFF` (512 B, /Y3) | U12 6116 | tabela de atributos, um plano |

O U12 não é lido pelo MC6847. A CPU escreve glifos e atributos em /Y3
pelo 245 U7, com endereço próprio A′0–A′10. Saíram o U2 6116 de
tela/fonte e o 245 U21: o 6264 cobre os 6 KiB de tela (A11=1 em /Y1,
A12=1 em /Y2, CS2 ativo fora de /Y3 — GAL A), 2 KiB do chip ficam
inacessíveis.

Contra o desenho anterior: a fonte sai do U2 `$9000–$97FF` (formatos
256×8/128×12) para o U12 `$9800–$9DFF` só em 128×12; os quatro planos
de atributo viram um só em `$9E00–$9FFF`; a tela gráfica de 6 KiB não
sobrescreve mais a fonte; código de texto em /Y2 também pode usar
fonte externa (a máscara /Y2 do FONT_SEL acabou).

## 1. TXH — modo híbrido pelo SG4

No modo texto SG4 da COL32 (`%010xxx1x`: A/G=0, A/S=1, INT/EXT=0),
o bit 1 (CSS) em 1 ativa o TXH. No SG4 original CSS e GM não têm efeito no MC6847,
por isso CSS é reaproveitável como gatilho.

| COL32 | TXH | Comportamento |
|---|---|---|
| SG4 (0,1,0), CSS=0 | 0 | SG4 comum, comportamento anterior intacto |
| SG4 (0,1,0), CSS=1 | 1 | híbrido: modo e INV célula a célula do atributo |
| demais modos, qualquer CSS | 0 | comportamento anterior intacto |

Decode discreto, sem componente novo:
`TXH = /AG80 · AS80 · /IE80 · CSS80` — nAG80 já existia (U25), a NAND
reserva do U32 inverte IE80, as três AND reserva do U31 combinam
(TXH1/TXH2/TXH; TXH2 no pino 9 e TXH1 no 10 para não cruzar no bolso
leste do U31). AS80 é o cru da COL32: JP4/AS_SRC não entra no decode.
TXH entra na GAL B pelo pino 13, antes reserva aterrado.

No TXH, `ATTR_EFF=1` forçado: o mux de modo U5/U6 entrega os pinos do
MC6847 célula a célula da tabela de atributos e `INV=ATB0`. O bit 7 do
byte do caractere não tem efeito sobre o INV (continua bit de dado: em
célula semigráfica participa do desenho dos blocos). Byte de atributo:

| Bit | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| Sinal | A/G | A/S | INT/EXT | GM0 | GM1 | GM2 | CSS | INV |

CSS/GM globais da COL32 não passam ao chip no TXH; valem os do
atributo por célula. TXH ignora JP1/ATTR_EN e o bit de atributo do
comando mágico (é chave pela COL32), inclusive com fonte ligada:
atributo e fonte coexistem em fases (seção 2). JP4 é irrelevante para
o A/S durante o TXH (`AS_C=ATB6`). Ao sair do SG4 ou pôr CSS=0, TXH
cai combinacionalmente, sem estado residual: ATTR_EFF volta à regra
JP1/comando; o latch pode guardar o último byte, sem uso se o atributo
desligar. Compatibilidade: programa antigo que ponha CSS=1 no SG4
esperando SG4 comum agora entra em TXH — para SG4 comum, limpar CSS.

## 2. Leitura em fases (atributo e glifo no mesmo chip)

Código (U1) lê em paralelo com a fase atributo do U12. Atributo e
glifo estão no mesmo U12, então leem em fases, como a opção dividida
da v2, reutilizando gates que estavam reserva:

```
ATTR_PHASE = DA0 XOR DA0_D240        (U10)
FONT_PHASE = NOT ATTR_PHASE          (U10)
MS_WIN     = /MS XOR /MS_D240        (U28)
PHASE_EFF  = FONT_PHASE AND NOT MS_WIN   (U29)
```

| Instante (nominal) | Evento |
|---|---|
| 0 | fronteira da célula; U1 entrega código em D′, U12 entrega atributo em AT |
| ~150 ns | latch U8 captura o atributo (CLK574); pinos de modo assentam |
| ~240 ns | PHASE_EFF troca o mux de endereço do U12 (U13–U15) para o glifo |
| ~340–370 ns | byte de pontos em DDc (FONT=AT pelos 0 Ω R211–R218, mux DD) |
| resto da célula (~1,8 µs) | folga |

A janela MS_WIN mascara a fase por ~240 ns após cada borda do /MS e o
MS_PULSE recaptura o atributo da primeira célula após a concessão.
Endereço do U12 pelo mux: lado A = atributo/CPU (A′0–A′8 + A9_NF/A10_NF:
na varredura 1/1, plano `$9E00`; CPU em /Y3, A′9/A′10), lado B = glifo
FA = LIN×128 + código7 (FA0–FA6=D′0–D′6, FA7–FA10=LIN0–LIN3).
Seleção na GAL B:

```
FONT_ADDR_U12 = FONT_EN · /Y3 inativo · (sem atributo: contínuo;
                com atributo/TXH: só na fase glifo PHASE_EFF)
U12_EN        = RHCH + MCS + TXH + ATTR_EN + FONT_EN + CPU em /Y3
ATTR_EFF      = TXH + ATTR_EN
A9_NF/A10_NF  = A′9/A′10 (CPU) ou 1/1 (varredura)
FONT_SEL      = FONT_SEL_RAW = FONT_EN · ALPHA
```

ALPHA: com atributo, célula alfa-externa do atributo
(ATB7/6/5=0/0/1); sem atributo, alfa-externa da COL32. Sem fonte
ligada, célula alfa-externa do atributo entrega o byte de código em
DDc (comportamento anterior) — para esse uso, ligar a fonte. Sem
atributo, INV=D′7 (128 glifos: bit 7 é o inverso); com atributo/TXH,
INV=ATB0. Não há branco de linha (128×12 exato, /G do mux DD=GND).

## 2b. RH/CH — paleta por bit da TABG, GM da COL32

Em modo gráfico (A/G=1), os bits 6–5 da COL32 (A/S, INT/EXT)
selecionam: `00` normal original (`%100xxxxx`), `01` **MCS**
(`%101xxxxx`, seção 2c), `10` **RH** (`%110xxxxx`) e `11` **CH**
(`%111xxxxx`), sem regressão no normal. RH e CH compartilham o
decode discreto `RHCH=AG80·AS80` (U32) e o mesmo comportamento de
TABG/CSS; o que os distingue é o GM programado na COL32:

| Modo | COL32 | y | GM2–GM0 da COL32 | TABG |
|---|---|---|---|---|
| RH1/RH2/RH3/RH6 | `%110xxxxx` | 1/2/3/6 | `001`/`011`/`101`/`111` (GM dos RG) | 1 bit/byte → CSS |
| CH1/CH2/CH3/CH6 | `%111xxxxx` | 1/2/3/6 | `000`/`010`/`100`/`110` (GM dos CG) | 1 bit/byte → CSS |

Nos dois, o bit da TABG seleciona só a paleta (CSS do MC6847) e o
**GM vem da COL32, sem forçar** — em particular o CH6 mantém
GM=`110` (CG6) e não vira RG6. `GM_FORCE` (GAL B) só liga no MCS.

A TABG (tabela de atributo gráfica) fica no início dos últimos
2 KiB: um bit para cada byte lido da VRAM de tela, cada byte da
TABG correspondendo a 8 bytes lidos (não 8 pixels: em modo de
4 cores um byte lido tem 4 pixels e o bit vale para o byte inteiro;
em 2 cores, 8 pixels). Tamanho da TABG = bytes de tela ÷ 8: tela
de 1 KiB → 128 B, 1,5 KiB → 192 B, 2 KiB → 256 B, 3 KiB → 384 B,
6 KiB → 768 B, o máximo.

| Item | Definição |
|---|---|
| TABG | `$9800–$9AFF`, 768 B (tela gráfica máxima 6 KiB ÷ 8) |
| Endereço | índice do byte de tela ÷ 8: UA0–UA7=A′3–A′10, UA8=A11_64, UA9=A12_64, UA10=0 |
| Bit | índice & 7 (LSB = primeiro byte do grupo de 8), mux U33 74HCT151 sobre AT0–AT7 |
| CSS_C | bit da TABG via U30 (`CSS_TA=TABG_BIT`, S=RHCH) e U39 lado A; GM_C = GM da COL32 pelo mux U5/U6 |
| Atributo | ATTR_EFF suprimido no RH/CH (U31, nRHCH); TXH nunca coexiste (exige A/G=0) |

RHCH entra na GAL B pelo pino 2 para ligar o U12_EN. Endereço TABG
sobrescreve o mux de endereço do U12 por U34/U35 (UA0–UA7) e U30
(UA8–UA10) — três SOIC (151 + 2×157) e três capacitores de
desacoplamento, na área livre dos ex-U2/U21.

**Reaproveitamento declarado:** a TABG sobrescreve a tabela de
glifos do texto externo — é por desenho, não conflito. Usar o
RH/CH destrói os primeiros 768 B dos glifos; voltar ao texto
externo/TXH exige recarregar a fonte. Sobra `$9B00–$9DFF` (768 B)
sem uso no RH/CH, e os atributos `$9E00–$9FFF` ficam intactos na
troca de modo. Temporização: endereço TABG contínuo na varredura
(sem fases), AT válido ~85–115 ns após a fronteira do byte, bit
pelo 151 e CSS_C pelo U30/U39 assentam muito antes do fim do byte
(~1,8 µs nominal); instante de amostragem do CSS pelo MC6847 só o
osciloscópio confirma.

## 2c. MCS — modo gráfico e paleta por par de bits da TABG

Código `%101xxxxx` (A/G=1, A/S=0, INT/EXT=1). Dois bits da TABG
por byte lido comandam modo gráfico e paleta no MC6847; cada byte
da TABG corresponde a 4 bytes lidos. O 1º bit do par (bit alto)
seleciona CG6/RG6 e o 2º (bit baixo) a paleta:

| Par (alto,baixo) | Modo | GM2–GM0 | Paleta | CSS |
|---|---|---|---|---|
| `00` | CG6 128×192, 4 cores | `110` | 1 | 0 |
| `01` | CG6 128×192, 4 cores | `110` | 2 | 1 |
| `10` | RG6 256×192, 2 cores | `111` | 1 | 0 |
| `11` | RG6 256×192, 2 cores | `111` | 2 | 1 |

GM do CG6 é `110` e do RG6 é `111` (datasheet MC6847 conferido):
forçam-se GM2=GM1=1, GM0=bit alto do par, CSS=bit baixo. Fiação:
U36 (74HCT153) entrega `MCS_GM0`=bit alto e `MCS_CSS`=bit baixo;
U41 (S=MCS) entrega `GM0_IN=MCS_GM0` e `CSS_IN=MCS_CSS` (lado A
TABG_BIT/+5V sem uso, pois `GM_FORCE` só liga no MCS); U39
(S=GM_FORCE) forçado entrega GM0=GM0_IN, GM1=+5V, GM2=+5V,
CSS=CSS_IN. Fora do MCS, U39 entrega o GM do mux U5/U6 e o
`CSS_TA` do U30. GM/CSS da COL32 são ignorados no MCS; A/G, A/S e
INT/EXT seguem da COL32 para o chip (sem efeito gráfico original).
Pares dentro do byte da TABG, do primeiro ao quarto byte lido do
grupo: bits `[1:0]`, `[3:2]`, `[5:4]`, `[7:6]` (select A′0/A′1 do
U36). Endereço TABG = índice do byte lido ÷ 4 (UA0–UA8=A′2–A′10,
UA9=A11_64, UA10=A12_64, mux U37/U38/U40). Tamanho = bytes de
tela ÷ 4: 1 KiB → 256 B, 1,5 KiB → 384 B, 2 KiB → 512 B,
3 KiB → 768 B, 6 KiB → **1.536 B `$9800–$9DFF`** — exatamente a
área dos glifos, que a TABG sobrescreve por desenho (recarregar a
fonte ao voltar ao texto externo/TXH); atributos `$9E00–$9FFF`
intactos. Decode `MCS=AG80·/AS80·IE80` por NOR discreto (U24:
MCS_N1/nMCS) + GAL B (entrada nMCS pino 8, saída MCS pino 16,
U12_EN e `GMFORCE=/MCSN` pino 22); ATTR_EFF suprimido no MCS como
no RH/CH. O pino 9 da GAL B (IE80) ficou sem uso nas equações —
rede mantida, sem mudança de placa. Seis SOIC do MCS (153 + 5×157:
U37–U41) e seis capacitores, na coluna oeste sob o soquete do U12.

## 3. Jumpers e comando mágico

| Item | Estado |
|---|---|
| JP1 ATTR_EN | vigente (ON/AUTO); TXH ignora |
| JP7 FONT_EN | vigente (ON/AUTO) |
| JP4 AS_SRC | vigente fora do atributo; não entra no TXH |
| JP2/JP3 PG0/PG1 | **obsoletos** (um plano só) — headers mantidos, sem shunt |
| JP5/JP6 MODE0/1 | **obsoletos** (modos 00/01/10/11 extintos) — sem shunt |
| JP8 FMT8 | **obsoleto** (128×12 único; 256×8 extinto) — sem shunt |

Comando mágico inalterado na GAL de estado: bits ATTR (6) e FONT (1)
vigentes; PG1/PG0 (4/3) e MAP (2) são aceitos e ignorados no uso.
Exemplos: `$40` atributo, `$02` fonte, `$42` os dois, `$00` desliga —
sempre precedidos de `$A5,$5A,$A5` na região. No TXH o bit ATTR é
ignorado para ligar o atributo; o bit FONT continua valendo.

## 4. GALs

| GAL | Checksum | Mudança |
|---|---|---|
| A (U3) | **C76C7** | A12_64 novo (pino 15), CS2=/Y3 inativo, WE64 fora de /Y3; saem CS/WE do U2 |
| B (U22) | **C9C53** | pino 1 PHASE_EFF, pino 2 RHCH, pino 8 nMCS, pino 9 IE80 (sem uso nas equações), pino 13 TXH, pino 16 MCS, pino 22 GM_FORCE=`/MCSN` (só MCS), FONT_ADDR_U12 em fases, plano único |
| estado (U4) | **C91F3** | inalterada |

JEDEC regenerados e verificados por enumeração independente dos
fusíveis: A 4.096 + B 4.096 + estado 65.536 casos, 0 divergências
(`VERIFICACAO-JEDEC.md`).

## 5. Verificação

`sim_3op.py`: **199.835 casos, 0 falhas** — GALs contra a
especificação, drivers/alvo único da CPU por região, fases, FA
128×12=1.536 exato, atributo `$9E00–$9FFF`, FONT_SEL sem máscara /Y2,
mux/INV, TXH (decode nas 16 combinações da COL32, SG4 CSS=0 e demais
modos com CSS=1 sem TXH, atributo forçado, fonte em fases, plano
único, saída sem estado residual), decode normal/MCS/RH/CH/TXH,
GM_FORCE só no MCS (CH não força), RH1/2/3/6 e CH1/2/3/6 com GM da
COL32 e CSS da TABG, MCS par→GM `110`/`111`, TABG RH/CH e MCS
(endereço/bit em 6 KiB e tamanho por tela), GM/CSS por modo em
32.768 combinações, sequência mágica, contador de linha e netlist.
Netlist: 176 componentes, 242 redes, 955 pinos (delta zero contra
`historico/pre-reconstrucao-2026-12-31/`; única mudança de fiação:
U39.3 `+5V`→GM0_IN e U39.10 GM2_IN→`+5V`, resto é renomeação de
redes nos mesmos pinos), população única (só o preset alternativo
R305–R308 é DNP).

## 6. Placa

Mesmo placement de 4 camadas, sem U2/U21. Estado do reroteamento e
placares de DRC/netlist/Gerbers: ver `LAYOUT-V3-4CAMADAS.md` e o
manifesto da revisão. Montagem híbrida em casa continua premissa:
SMT do fabricante no que montar bem, restante em casa;
encapsulamentos soldáveis/inspecionáveis à mão.

## 7. Delta de componentes

Contra a revisão fechada anterior (3 chips): saem um 6116, um soquete
DIP-24 e um 74HCT245 SOIC; entram nove SOIC dos modos gráficos (RH/CH:
151 + 2×157; MCS: 153 + 5×157) e nove capacitores. Decode TXH, fases e
decodes RHCH/MCS usam portas reserva/GAL. A reconstrução de 31/12/2026
não muda componentes. A partição em 2 chips facilita a montagem (um chip
e um 245 a menos; SOIC novos na área livre) — adotada pela autorização de
28/12/2026.

## 8. Riscos e decisões pendentes

- Temporização das fases e instante de amostragem de DD pelo MC6847:
  só o osciloscópio no protótipo confirma (RC reais, DA0//MS na
  primeira célula, fase RP/HS do contador).
- Headers JP2/JP3/JP5/JP6/JP8 obsoletos mantidos na placa: remover
  numa próxima revisão de layout é decisão de Marcelo.
- Conferências no exemplar (geometria, altura, orientação do MC6847),
  suporte ATF22V10 no gravador e reset das GALs: pendentes como antes.
- Fabricação, compra e publicação: só com aprovação expressa.
