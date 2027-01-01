# VRAM2 — TXH + mapa glifos/atributos no U12 + RH/CH/MCS, 2 chips (lógica/esquemático)

Preparado por Marcelo Coelho Silva.

Revisão de 28/12/2026, com as especificações de Marcelo do mesmo dia:
(1) modo híbrido **TXH**; (2) **mapa novo** — glifos 128×12 no início do
último chip de 2 KiB e atributos nos últimos 512 bytes, um plano só;
(3) autorização de **2 chips** (6 KiB + 2 KiB) se facilitar a montagem —
adotada; (4) modos híbridos gráficos pelos bits 7–5 da COL32.
**Reconstrução de 31/12/2026**: TXH `%010xxx1x`; gráficos normais
`%100xxxxx`; **MCS** `%101xxxxx`; **RHy** `%110xxxxx` e **CHy**
`%111xxxxx` (seções 2b/2c). **Otimização da lógica de 31/12/2026**
(pacotes 1 e 2 auditados; determinação de Marcelo: seleção só pela
porta COL32 e pela TA, flip-flop se necessário — seção 3): nenhum
jumper, decodes nas GALs, sem U24–U29/U31/U32/U41, graus de BOM e
74ACT no caminho crítico (seção 6). Estado imediatamente anterior
preservado em `historico/pre-otimizacao-logica-2026-12-31/`; revisões
mais antigas em `historico/pre-txh-2026-12-28/`,
`historico/pre-mapa-2026-12-28/`, `historico/pre-gr8-2026-12-28/`,
`historico/pre-mcs8-2026-12-28/` e
`historico/pre-reconstrucao-2026-12-31/`. Nada fabricado, comprado ou
publicado. **A placa roteada anterior não corresponde mais a esta
lógica** (netlist mudou): reroteamento é frente separada, com
aprovação de Marcelo; não fabricar dos Gerbers anteriores para esta
revisão.

## 0. Mapa vigente

| Endereço (janela) | Chip | Conteúdo |
|---|---|---|
| `$8000–$97FF` (6 KiB, /Y0+/Y1+/Y2) | U1 6264 | tela lida pelo MC6847 |
| `$9800–$9DFF` (1.536 B, /Y3) | U12 6116 **70 ns** | glifos 128 caracteres × 12 linhas |
| `$9E00–$9FFF` (512 B, /Y3) | U12 6116 **70 ns** | tabela de atributos, um plano |

O U12 não é lido pelo MC6847. A CPU escreve glifos e atributos em /Y3
pelo 245 U7, com endereço próprio A′0–A′10. O 6264 cobre os 6 KiB de
tela (A11=1 em /Y1, A12=1 em /Y2, CS2 ativo fora de /Y3 — GAL A),
2 KiB do chip ficam inacessíveis. A fonte está no U12 só em 128×12;
código de texto em /Y2 também pode usar fonte externa.

## 1. TXH — modo híbrido pelo SG4

No modo texto SG4 da COL32 (`%010xxx1x`: A/G=0, A/S=1, INT/EXT=0),
o bit 1 (CSS) em 1 ativa o TXH. No SG4 original CSS e GM não têm
efeito no MC6847, por isso CSS é reaproveitável como gatilho.

| COL32 | TXH | Comportamento |
|---|---|---|
| SG4 (0,1,0), CSS=0 | 0 | SG4 comum, comportamento anterior intacto |
| SG4 (0,1,0), CSS=1 | 1 | híbrido: modo e INV célula a célula do atributo |
| demais modos, qualquer CSS | 0 | comportamento anterior intacto |

Decode na **GAL B** (COL32 direto nos pinos 2/5/7/8, sem gates
discretos): `TXH = /AG80 · AS80 · /IE80 · CSS80`, interno às
equações de `ATTR_EFF`, `FONT_ADDR_U12` e `U12_EN` (sem pino
próprio). No TXH, `ATTR_EFF=1` forçado: o mux de modo U5/U6 entrega
os pinos do MC6847 célula a célula da tabela de atributos e
`INV=ATB0`. O bit 7 do byte do caractere não tem efeito sobre o INV
(continua bit de dado: em célula semigráfica participa do desenho
dos blocos). Byte de atributo:

| Bit | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| Sinal | A/G | A/S | INT/EXT | GM0 | GM1 | GM2 | CSS | INV |

CSS/GM globais da COL32 não passam ao chip no TXH; valem os do
atributo por célula. TXH ignora o flip-flop `ATTR_Q` e o bit de
atributo do comando mágico (é chave pela COL32), inclusive com fonte
ligada: atributo e fonte coexistem em fases (seção 2). Ao sair do
SG4 ou pôr CSS=0, TXH cai combinacionalmente, sem estado residual:
`ATTR_EFF` volta à regra do flip-flop. Compatibilidade: programa
antigo que ponha CSS=1 no SG4 esperando SG4 comum agora entra em
TXH — para SG4 comum, limpar CSS.

## 2. Leitura em fases (atributo e glifo no mesmo chip)

Código (U1) lê em paralelo com a fase atributo do U12. Atributo e
glifo estão no mesmo U12, então leem em fases:

```
ATTR_PHASE = DA0 XOR DA0_D240        (U10, único XOR restante)
MS_WIN     = /MS XOR /MS_D240        (U10)
PHASE_EFF  = /ATTR_PHASE AND /MS_WIN (interno à GAL B, sem rede)
CLK574     = CLK_DA + MS_PULSE       (GAL A; CLK_DA/MS_PULSE do U10)
```

| Instante (nominal) | Evento |
|---|---|
| 0 | fronteira da célula; U1 entrega código em D′, U12 entrega atributo em AT |
| ~150 ns | latch U8 captura o atributo (CLK574); pinos de modo assentam |
| ~240 ns | FONT_ADDR_U12 troca o mux de endereço do U12 (U13–U15) para o glifo |
| ~340–370 ns | byte de pontos em DDc (FONT=AT mesma rede, mux DD U16/U17) |
| resto da célula (~1,8 µs) | folga |

A janela MS_WIN mascara a fase por ~240 ns após cada borda do /MS e o
MS_PULSE recaptura o atributo da primeira célula após a concessão.
Endereço do U12 pelo mux: lado A = atributo/CPU (A′0–A′8 +
A9_NF/A10_NF da GAL A: na varredura 1/1, plano `$9E00`; CPU em /Y3,
A′9/A′10), lado B = glifo FA = LIN×128 + código7 (FA0–FA6=D′0–D′6,
FA7–FA10=LIN0–LIN3). Seleção na GAL B:

```
FONT_ADDR_U12 = FONT_EN · /Y3 inativo · (sem atributo/TXH: contínuo;
                com atributo/TXH: só na fase glifo PHASE_EFF)
U12_EN        = RHCH + MCS + TXH + ATTR_EN + FONT_EN + CPU em /Y3
ATTR_EFF      = (TXH + ATTR_EN) suprimido no RH/CH e no MCS
FONT_SEL      = FONT_EN · ALPHA   (GAL B, sem buffers)
ALPHA         = célula alfa-externa da TA (ATB7/6/5=0/0/1) com
                ATTR_EFF; da COL32 (AG/AS/IE=0/0/1) sem ATTR_EFF
```

`ATTR_EN`/`FONT_EN` são as saídas registradas `ATTR_Q`/`FONT_Q` da
GAL de estado (flip-flops do comando mágico, seção 3). Sem fonte
ligada, célula alfa-externa do atributo entrega o byte de código em
DDc — para esse uso, ligar a fonte (`$02`). Sem atributo, INV=D′7
(128 glifos: bit 7 é o inverso) e A/S=AS80 direto da COL32; com
atributo/TXH, INV=ATB0 e A/S=ATB6. Não há branco de linha (128×12
exato, /G do mux DD=GND). FONT=AT é a mesma rede: saíram os 0 Ω
R211–R218 e um dos pares de pull-down (fica um 10 kΩ por bit,
R411–R418).

## 2b. RH/CH — paleta por bit da TABG, GM da COL32

Em modo gráfico (A/G=1), os bits 6–5 da COL32 (A/S, INT/EXT)
selecionam: `00` normal original (`%100xxxxx`), `01` **MCS**
(`%101xxxxx`, seção 2c), `10` **RH** (`%110xxxxx`) e `11` **CH**
(`%111xxxxx`), sem regressão no normal. RH e CH compartilham o
decode `RHCH=AG80·AS80` na **GAL B** (pino 14) e o mesmo
comportamento de TABG/CSS; o que os distingue é o GM programado na
COL32:

| Modo | COL32 | y | GM2–GM0 da COL32 | TABG |
|---|---|---|---|---|
| RH1/RH2/RH3/RH6 | `%110xxxxx` | 1/2/3/6 | `001`/`011`/`101`/`111` (GM dos RG) | 1 bit/byte → CSS |
| CH1/CH2/CH3/CH6 | `%111xxxxx` | 1/2/3/6 | `000`/`010`/`100`/`110` (GM dos CG) | 1 bit/byte → CSS |

Nos dois, o bit da TABG seleciona só a paleta (CSS do MC6847) e o
**GM vem da COL32, sem forçar** — em particular o CH6 mantém
GM=`110` (CG6) e não vira RG6. Só o MCS força GM (U39 com S=MCS).

A TABG (tabela de atributo gráfica) fica no início dos últimos
2 KiB: um bit para cada byte lido da VRAM de tela, cada byte da
TABG correspondendo a 8 bytes lidos. Tamanho da TABG = bytes de
tela ÷ 8: tela de 1 KiB → 128 B, 1,5 KiB → 192 B, 2 KiB → 256 B,
3 KiB → 384 B, 6 KiB → 768 B, o máximo.

| Item | Definição |
|---|---|
| TABG | `$9800–$9AFF`, 768 B (tela gráfica máxima 6 KiB ÷ 8) |
| Endereço | índice do byte de tela ÷ 8: UA0–UA7=A′3–A′10, UA8=A11_64, UA9=A12_64, UA10=0 |
| Bit | índice & 7 (LSB = primeiro byte do grupo de 8), mux U33 74ACT151 sobre AT0–AT7 |
| CSS_C | bit da TABG via U30 (`CSS_TA=TABG_BIT`, S=RHCH) e U39 lado A; GM_C = GM da COL32 pelo mux U5/U6 |
| Atributo | ATTR_EFF suprimido no RH/CH (GAL B); TXH nunca coexiste (exige A/G=0) |

Endereço TABG sobrescreve o mux de endereço do U12 por U34/U35
(UA0–UA7) e U30 (UA8–UA10).

**Reaproveitamento declarado:** a TABG sobrescreve a tabela de
glifos do texto externo — é por desenho, não conflito. Usar o
RH/CH destrói os primeiros 768 B dos glifos; voltar ao texto
externo/TXH exige recarregar a fonte. Sobra `$9B00–$9DFF` (768 B)
sem uso no RH/CH, e os atributos `$9E00–$9FFF` ficam intactos na
troca de modo.

## 2c. MCS — modo gráfico e paleta por par de bits da TABG

Código `%101xxxxx` (A/G=1, A/S=0, INT/EXT=1), decode
`MCS=AG80·/AS80·IE80` na **GAL B** (pino 16). Dois bits da TABG
por byte lido comandam modo gráfico e paleta no MC6847; cada byte
da TABG corresponde a 4 bytes lidos. O 1º bit do par (bit alto)
seleciona CG6/RG6 e o 2º (bit baixo) a paleta:

| Par (alto,baixo) | Modo | GM2–GM0 | Paleta | CSS |
|---|---|---|---|---|
| `00` | CG6 128×192, 4 cores | `110` | 1 | 0 |
| `01` | CG6 128×192, 4 cores | `110` | 2 | 1 |
| `10` | RG6 256×192, 2 cores | `111` | 1 | 0 |
| `11` | RG6 256×192, 2 cores | `111` | 2 | 1 |

GM do CG6 é `110` e do RG6 é `111`: forçam-se GM2=GM1=1, GM0=bit
alto do par, CSS=bit baixo. Fiação sem buffer intermediário: U36
(74ACT153) entrega `MCS_GM0`=bit alto e `MCS_CSS`=bit baixo direto
no lado B do U39 (S=MCS; a antiga rede GM_FORCE era idêntica a MCS
e o mux U41 saiu); U39 forçado entrega GM0=MCS_GM0, GM1=+5V,
GM2=+5V, CSS=MCS_CSS. Fora do MCS, U39 entrega o GM do mux U5/U6 e
o `CSS_TA` do U30. GM/CSS da COL32 são ignorados no MCS; A/G, A/S e
INT/EXT seguem da COL32 para o chip. Pares dentro do byte da TABG,
do primeiro ao quarto byte lido do grupo: bits `[1:0]`, `[3:2]`,
`[5:4]`, `[7:6]` (select A′0/A′1 do U36). Endereço TABG = índice
do byte lido ÷ 4 (UA0–UA8=A′2–A′10, UA9=A11_64, UA10=A12_64, mux
U37/U38/U40). Tamanho = bytes de tela ÷ 4: 6 KiB → **1.536 B
`$9800–$9DFF`** — exatamente a área dos glifos, que a TABG
sobrescreve por desenho; atributos `$9E00–$9FFF` intactos.
ATTR_EFF suprimido no MCS como no RH/CH (GAL B).

## 3. Seleção só COL32 + TA + flip-flop (nenhum jumper)

Otimização de 31/12/2026. Saíram todos os headers e seus
pull-downs:

| Item | Antes | Agora |
|---|---|---|
| JP2/JP3 PG0/PG1 | obsoletos (um plano só) | removidos; bits PG do comando nem são armazenados |
| JP5/JP6 MODE0/1 | obsoletos (modos extintos) | removidos |
| JP8 FMT8 | obsoleto (128×12 único) | removido |
| JP1 ATTR_EN ON/AUTO | forçado ou comando mágico | **flip-flop**: `ATTR_EN=ATTR_Q` direto da GAL de estado; TXH pela COL32 independe dele. Perde-se o forçado ligado de bancada |
| JP7 FONT_EN ON/AUTO | forçado ou comando mágico | **flip-flop**: `FONT_EN=FONT_Q` direto; célula alfa-externa vem da TA/COL32. Perde-se o forçado ligado de bancada |
| JP4 AS_SRC | COL32 ou D′7 | **COL32**: A/S sem atributo = AS80 direto (padrão original); A/S por célula é da TA com atributo/TXH. Perde-se o A/S pelo bit 7 sem atributo |

Comando mágico na GAL de estado, com `REGION=/Y3·A′10·A′9`
calculado dentro da GAL (A′10/A′9 nos pinos 6/7, liberados pelos
bits PG/MAP extintos): bits ATTR (6) e FONT (1) vigentes; bits
4/3/2 aceitos e ignorados, não armazenados. Exemplos: `$40`
atributo, `$02` fonte, `$42` os dois, `$00` desliga — sempre
precedidos de `$A5,$5A,$A5` na região `$9E00–$9FFF`. No TXH o bit
ATTR é ignorado para ligar o atributo; o bit FONT continua valendo.
LEDs D1/D2 seguem em ATTR_EN/FONT_EN.

## 4. GALs

| GAL | Grau | Checksum | Conteúdo |
|---|---|---|---|
| A (U3) | ATF22V10C-10 | **C9701** | A11/A12/CS2/WE do 6264, DIR245, /CS//WE do U12, **A9_NF/A10_NF** e **CLK574**=CLK_DA+MS_PULSE (ex-U24) |
| B (U22) | ATF22V10C-7 | **C9D7C** | decodes **TXH/RHCH/MCS/ATTR_EFF** da COL32, **FONT_SEL** (TA/COL32, sem buffers), FONT_ADDR_U12 (PHASE_EFF interno) e U12_EN |
| estado (U4) | ATF22V10C-10 | **C7321** | sequência mágica, **REGION interno**, ATTR_Q/FONT_Q diretos; sem PG/MAP |

JEDEC regenerados e verificados por enumeração independente dos
fusíveis: A 1.024 (10 entradas) + B 4.096 (12 entradas) + estado
8.192 (9 entradas × 16 estados) = 13.312 casos, 0 divergências
(`VERIFICACAO-JEDEC.md`) — exaustivo sobre as entradas/estados
vigentes; a enumeração do estado é menor que a anterior porque os
registradores PG/MAP extintos saíram.

## 5. Verificação

`sim_3op.py`: **213.584 casos, 0 falhas** (anterior: 199.835) —
GALs contra a especificação (B 4.096, A 1.024, estado 8.192),
sistema por modo COL32, drivers/alvo único da CPU por região,
fases, FA 128×12=1.536 exato, atributo `$9E00–$9FFF`, FONT_SEL na
GAL B em 16.384 combinações TA×COL32×flip-flops, mux/INV, TXH
(decode, atributo forçado, fonte em fases, plano único, saída sem
estado residual), decode normal/MCS/RH/CH/TXH na GAL B, RH1/2/3/6
e CH1/2/3/6 com GM da COL32 e CSS da TABG, MCS par→GM `110`/`111`,
TABG RH/CH e MCS, GM/CSS por modo em 32.768 combinações, sequência
mágica, REGION interno, contador de linha e netlist estrutural
(sem jumpers, sem U24–U29/U31/U32/U41, graus ACT/HCT/70 ns/−7).
Netlist: **121 componentes, 190 redes, 734 pinos** de footprint
(720 ligados) — delta contra o estado anterior (176/242/955):
**−55 componentes, −52 redes, −221 pinos**; população única (só o
preset alternativo R305–R308 é DNP; 117 populados, 27 chips U).

Componentes removidos: JP1–JP8 (8 headers); U24/U25/U26/U27/U28/
U29/U31/U32/U41 (9 chips) e seus capacitores de desacoplamento
(C31 órfão do ex-U21, C34–C39, C41, C42, C51 — 10); resistores
R1–R4/R9–R11/R15 (pull-downs de jumper), R211–R218 (0 Ω FONT/AT)
e R401–R408 (pull-down FONT duplicado) — 24; TP24/TP25/TP28/TP29
(redes extintas) — 4.

## 6. Graus de BOM e temporização

| Item | Grau | Motivo |
|---|---|---|
| U12 6116 | **70 ns** (tAA/tACS máx) | fases atributo/glifo e TABG no mesmo chip |
| GAL B (U22) | **ATF22V10C-7** | decodes COL32, FONT_SEL/FONT_ADDR/ATTR_EFF |
| GAL A/estado | ATF22V10C-10 | CLK574/A9/A10_NF; REGION antes da borda do /WE |
| Caminho crítico | **74ACT TI** (SN74ACT157 ×14, 151, 153, 574, 86) | muxes de endereço/modo/DD, TABG, latch U8, XOR de fase |
| Fora do caminho | 74HCT TI declarado (SN74HCT245, SN74HCT161, SN74HCT14 ×2) | CPU /Y3, contador de linha, Schmitt dos atrasos RC (limiar HCT preserva o RC) |

Estimativas de caminho (máximos de datasheet típicos da família,
declarados como estimativa; osciloscópio no protótipo confirma):

- **Fase glifo → DDc**: ATTR_PHASE (U10 ACT ~6 ns) + GAL B −7
  (~7,5 ns) + mux de endereço U13–U15 ACT (~10 ns; camadas RH/CH e
  MCS estáticas no modo texto) + U12 70 ns + mux DD ACT (~10 ns) ≈
  **105 ns** após o instante nominal de troca (~240 ns), DDc
  assentado em ~345 ns da fronteira — dentro da faixa anterior
  (~340–370 ns) com margem maior que o caminho HCT+6116 comum
  (3 gates/muxes HCT e SRAM sem grau somavam dezenas de ns a mais).
- **Atributo → pinos de modo**: captura ~150 ns + U8 ACT574
  (~10 ns) + U5/U6 ACT157 (~10 ns) + U39 ACT157 (~10 ns, só GM/CSS)
  ≈ **180 ns** da fronteira.
- **FONT_SEL**: ATB assentado após a captura + GAL B −7 (~7,5 ns;
  ATTR_EFF por realimentação já assentado) — antes eram 4 gates
  HCT em série (~60–80 ns) mais dois buffers.
- **TABG → CSS/GM**: endereço (1–2 camadas ACT157) + U12 70 ns +
  U33/U36 ACT (~10 ns) + U30/U39 ACT (~10–20 ns) ≈ **110 ns** após
  a fronteira do byte, muito antes do fim do byte (~1,8 µs).
- **ATTR_EFF/RHCH/MCS**: escrita na COL32 + GAL B −7 (~7,5 ns) —
  antes decode discreto de 2 níveis + GAL + supressão de 2 níveis.
- **REGION**: endereço + GAL de estado −10 (~10 ns), assentado
  muito antes da borda de subida do /WE que fecha a escrita.
- **CLK574**: CLK_DA/MS_PULSE (U10 ACT) + GAL A −10 (~10 ns) —
  captura nominal ~150 ns preservada, com AT válido desde
  ~85–115 ns (setup do latch folgado).

## 7. Placa e custo

A lógica nova **invalida o layout/Gerbers anteriores** (121 contra
176 componentes, pinagens de GAL mudadas): reroteamento em frente
separada, só com aprovação de Marcelo; nada fabricar dos arquivos
anteriores para esta revisão. Montagem híbrida em casa continua
premissa: SMT do fabricante no que montar bem, restante em
casa; encapsulamentos soldáveis/inspecionáveis à mão.

Delta de componentes da otimização: saem 9 SOIC de lógica, 10 capacitores,
8 headers e 24 resistores 0805; entram graus mais rápidos no que fica
(ACT no lugar de HCT em 18 chips, GAL B −7, U12 70 ns), sem chip novo.

## 8. Riscos e decisões pendentes

- Temporização das fases e instante de amostragem de DD pelo
  MC6847: só o osciloscópio no protótipo confirma (RC reais,
  DA0//MS na primeira célula, fase RP/HS do contador).
- Perdas declaradas da seleção sem jumper: atributo/fonte forçados
  ligados sem software (bancada) e A/S pelo bit 7 sem atributo;
  equivalências por COL32/TA/flip-flop na seção 3.
- Reroteamento da placa para a netlist de 121 componentes e
  conferências no exemplar (geometria, altura, orientação do
  MC6847), suporte ATF22V10 no gravador e reset das GALs:
  pendentes como antes.
- Fabricação, compra e publicação: só com aprovação expressa.
