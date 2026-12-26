# VRAM2 — três opções de fonte externa numa placa só (lógica/esquemático) — v2 código de 8 bits

Preparado por Marcelo Coelho Silva.

Data: 25/12/2026; **revisão v2 em 25/12/2026, 23h54** (premissa de
Marcelo: o limite de código de 7 bits não é relevante, porque VRAM, fonte
e MC6847 residem na VRAM2 e o sinal do flip-flop da placa-mãe pode ser
modificado antes do chip). A v2 incorpora **código de caractere de 8 bits
(256 caracteres) com a fonte externa ativa**: o bit 7 da célula vira o
bit 7 do código e o inverso passa a vir do bit INV do atributo. Esta
pasta (`logica-v2/`) é a cópia revisada; `logica/` (v1) e `layout-final/`
não foram tocados. Resumo da v2: JP8 escolhe o formato da fonte —
**shunt = 256 caracteres** (opções 1/3: 256×8 linhas, chip de fonte
inteiro; opção 2 dividida: 256×6, os 1.536 B da fonte) e **sem shunt =
128×12** (formato da v1, altura cheia). 256×12 = 3.072 B não cabe em
nenhum 6116 desta placa (seção 5.4) — o limite é o tamanho da SRAM, não
o código. GALs inalteradas; delta discreto de +3 SOIC (U30–U32), JP8,
R15, C40–C42, TP28–TP30 (delta de layout na seção 14).

Ordem original de Marcelo: as três opções do
`ESTUDO-FONTE-EXTERNA.md` — (1) um-ou-outro, (2) dividida atributo 512 +
fonte 128×12 com mistura por célula, (3) terceiro 6116 de fonte + 4 planos
de atributo — **numa placa só**, escolhidas por população e jumpers, mais o
modo base (só atributo, como a placa atual). Este documento é só
lógica/esquemático: netlist executável em `circuit_3op.py`, GALs em
`gal-*.pld/.jed`, prova em `sim_3op.py`/`SIMULACAO.txt`, população em
`BOM-LOGICA.csv`. Layout é outra frente; nada comprado, fabricado ou
publicado.

Base: `../../ESTUDO-FONTE-EXTERNA.md`, `../../esquematico/ESQUEMATICO.md`
(arquitetura, sequência mágica, temporização da célula) e
`../base/circuit_vram2.py` + GALs da base. Convenções herdadas: A′/D′ do
conector da plaquinha, /Y0–/Y3 do 74139 da mãe, célula ≈ 1,8 µs, família
HCT (níveis 74LS da mãe), SRAM com VIH ≤ 2,4 V e 70–100 ns.

## 0. Correções à arquitetura pedida (declaradas)

Ao implementar, sete pontos da arquitetura encomendada precisaram de
correção ou precisão elétrica. Nenhum muda o comportamento pedido:

1. **TOP_EN usa enables efetivos**, não crus:
   `TOP_EN = ATTR_EFF OR FONT_EFF OR MAP_EFF` (seção 3). Com a fórmula
   crua (`ATTR_EN OR FONT_EN OR MAP_Q`), no modo 00 um FONT_Q=1 roubaria o
   topo $9800–$9FFF para o U2 sem fonte nenhuma, quebrando o modo base; e
   MAP_Q fora do modo 11 faria o mesmo. FONT_EFF só existe nos modos
   01/10/11 e MAP_EFF só no 11.
2. **Pino 12 da GAL22V10 é GND fixo** e não entra na matriz AND — MODE0/
   MODE1 não podem ir aos pinos 12/13. Na GAL de controle A (U3) eles vão
   aos pinos livres **11 (MODE1) e 13 (MODE0)**. Pela mesma razão, D′1 não
   cabia na GAL de estado registrada (10 entradas livres: 2–10 e 13; a
   sequência precisa dos 8 bits de D′ mais /Y3+A′10+A′9 = 11): **REGION é
   calculado fora da GAL** (U28/U29) e entra como um sinal só, liberando
   D′1. FONT_Q/MAP_Q ocupam os pinos 19/20, antes de depuração.
3. **Clock do latch da base capturaria a ~300 ns, não ~150 ns.** O XOR
   entre DA0 atrasado ~150 ns (invertido) e ~300 ns gera pulso ativo-baixo
   entre 150 e 300 ns; a borda de subida do 574 cairia no fim. A cadeia foi
   refeita: DA0_D150 e DA0_D240 (mesma polaridade do DA0), captura na borda
   de subida de `XOR(DA0_D150, DA0_D240)` a ~150 ns e troca de fase a
   ~240 ns (seção 7).
4. **/OE das três SRAM = /WE** (na base era GND). Com /OE aterrado, na
   janela do /WE_D (~100 ns) a SRAM alvo ainda dirigia AT/FIO/D′ contra o
   245/CPU que já assumiu o barramento. Com /OE=/WE a saída entra em
   tri-state assim que o /WE cai, antes do /WE_D; na varredura e na
   leitura /WE=1 e a saída fica ativa como antes. A simulação pegou a
   briga; com a correção, 0 casos.
5. **Pull-downs de 10 kΩ em FONT0–7 e AT0–7** (R401–R408, R411–R418).
   Com a SRAM deselecionada, FONT/AT flutuavam nas entradas CMOS do mux DD
   e do latch. O pull-down é fraco contra a SRAM dirigindo e define o
   nível quando ninguém dirige.
6. **Captura de atributo também na saída da concessão /MS** (seção 7.2).
   DA0 é o mesmo nó que A′0 na mãe: durante o /MS ele é o A0 da CPU, e se
   o último acesso deixar A0=0 não há borda de DA0 no início da primeira
   célula — o latch ficaria com atributo velho/lixo na célula 0. Um pulso
   de captura ~150 ns após a borda do /MS, com a fase mascarada por
   240 ns (PHASE_EFF), recaptura o atributo da célula 0. Custa gates que
   já existiam nos pacotes novos (U23/U24/U28/U29).
7. **Matriz população × modo** (seção 2): a população base/1/2 serve aos
   modos 00/01/10 e a população 3 aos modos 00/11. Placa populada para a
   opção 3 posta em modo 01/10 não tem fonte (FONT vem do U12, que só é
   selecionado no modo 11) — trocar de opção 2 para 3 é troca de
   população (soldar U12/U18–U21 e trocar os 0 Ω), não só jumper. É o que
   a ordem "por população/jumpers" implica com os conjuntos de 0 Ω
   exclusivos.

8. **Branco das linhas fora do glifo não é mascarar FONT_SEL** (v2). No
   formato 256 o glifo tem 8 linhas (opções 1/3) ou 6 (dividida) numa
   célula de 12; nas linhas restantes a célula continua alfanumérica
   externa e o MC6847 lê DD como pontos. Mascarar FONT_SEL devolveria
   DDc ao byte de código da célula — pontos de lixo, não branco. O
   branco é forçar **DDc = 0 pelo /G do mux DD** (U16/U17, rede nG_DD),
   só na célula de fonte e só nessas linhas (seção 9). LIN só muda no
   blanking horizontal, então a troca acontece fora da área ativa, sem
   glitch visível.
9. **Inverso sem atributo no formato 256 é 0 na célula de fonte** (v2,
   seção 9.1). Sem atributo não há bit por célula sobrando: os 8 bits
   são o código. INV_NF mascara D′7 só quando FONT_SEL=1 e FMT8=1;
   células internas/semigráficas/gráficas da mesma tela, o formato
   128×12 e a fonte desligada preservam INV = D′7 original. Na opção 1
   (atributo desligado quando a fonte liga) inverso por célula não
   existe no formato 256 — grava-se o glifo invertido como outro código,
   ou usa-se 128×12. Com atributo ativo, INV = ATB0 sempre, nos dois
   formatos.
10. **JP4 em 1–2 é obrigatório para fonte global no formato 256** (v2).
    Com JP4 em 2–3 (A/S = D′7), célula de código ≥ $80 viraria
    semigráfica e não selecionaria a fonte. Com atributo ativo o JP4 é
    irrelevante (A/S = ATB6), como na v1.

## 1. Arquitetura

```
J1 (28p)                         VRAM2 3 opções                    J2/J2S (40p)
A'0-A'10 ─┬─► U1 6264 (dados)        DDm0-7 (mãe) ─► U16/U17 157 ─► DDc0-7 (chip)
/Y1-/Y3 ──┼─► U3 GAL A ─► A11/A12, CS2, /WE64, /CS16, /WE16, /G245,
/WE, D' ──┤        ▲        DIR245, /CS12, /WE12        ▲ FONT0-7 ▲ FONT_SEL
          │   U22 GAL B ─► TOP_EN, U2_EN/CPU, U12_EN/CPU, ATTR_EFF,
          │        ▲        FONT_ADDR_U2, A9_NF/A10_NF, /G245B
          │   MODE/ATTR_EN/FONT_EN/MAP_Q/PHASE_EFF/PG/A'9/A'10
          ├─► U4 GAL estado (sequência mágica: ATTR/PG/FONT/MAP)
          ├─► U13-U15 157 mux endereço U2 ─► UA0-10 ─► U2 6116 ─► AT0-7
          │        A=Ap/A9_NF/A10_NF  B=FA0-10 (v2)             │  │
          │        S=FONT_ADDR_U2                    U8 574 latch┘  ├─0R─► FONT
          ├─► U18-U20 157 mux endereço U12 ─► VA0-10 ─► U12 6116 ─► FIO0-7
          │        A=FA0-10 (v2)  B=Ap0-10  S=U12_CPU (só opção 3) └─0R─► FONT
          ├─► U30 157 mux FA7-10 (S=FMT8/JP8): 128x12=LIN0-3, 256=D'7/LIN0-2
          ├─► U31/U32 + reservas U24/U29: BLANK, nG_DD (/G mux DD), INV_NF
          ├─► U7 245 AT<->D'   U21 245 FIO<->D' (só opção 3)
          ├─► U11 161 contador de linha (CLK=NOT /HS, /LOAD=RP, /CLR=/FS) ─► LIN0-3
          └─► U5/U6 157 mux de modo (S=ATTR_EFF): porta $80 x ATB0-7 ─► pinos MC6847
Fase: DA0 ─RC/Schmitt─► DA0_D150/DA0_D240 ─► CLK574 (captura ~150 ns),
      FONT_PHASE (troca ~240 ns), PHASE_EFF = FONT_PHASE AND NOT MS_WIN
```

Redes novas da v2: `FMT8` (JP8), `FA7–FA10` (FA0–FA6 ≡ D′0–D′6),
`BLANK_RAW/BLANK`, `nG_DD`, `INV_NF`, `M10/LIN21/T6`, `nMODE0`,
`nFONT_FMT8`. Redes da v1: `MODE0/MODE1`, `FONT_EN/FONT_Q`, `MAP_Q`,
`ATTR_EFF`, `FONT_EFF` (discreto, dentro de FONT_SEL), `TOP_EN`,
`U2_EN/U2_CPU`, `U12_EN/U12_CPU`, `FONT_ADDR_U2`, `A9_NF/A10_NF`,
`UA0-10` (endereço U2), `VA0-10` (endereço U12), `AT0-7/ATB0-7`,
`FIO0-7`, `FONT0-7`, `DDm0-7/DDc0-7`, `LIN0-3`, `FONT_PHASE/PHASE_EFF`,
`FONT_SEL`, `REGION_IN`. DD lado mãe e lado chip são redes separadas em
toda a placa; o único caminho entre elas é o mux U16/U17. Como na base,
não se liga DA em A′ nem DD em D′ na placa (caminho paralelo ao da mãe).

## 2. População × modo

Uma placa, duas populações:

| População | Popula | Não popula | Modos válidos |
|---|---|---|---|
| base/1/2 | tudo exceto coluna ao lado; R201–R208 (FONT=AT) | U12, U18, U19, U20, U21, R211–R218 | 00 base, 01 um-ou-outro, 10 dividida |
| 3 | tudo, incl. U12 (soquete DIP24), U18–U20, U21, R211–R218 (FONT=FIO) | R201–R208 | 00 base, 11 terceiro chip |

Base, opção 1 e opção 2 têm **a mesma população** — só os jumpers JP5/JP6
mudam. Não há população mínima "sem fonte": DD separado exige o mux DD
populado, e a lógica de fonte inteira já vem na placa base (custo na
seção 11). Os conjuntos R201–R208 e R211–R218 nunca são populados juntos
(dois drivers em FONT). Preset do contador: R301–R304 populados (0000),
R305–R308 DNP (alternativa por bit, seção 8).

Modo por JP6 (MODE1) / JP5 (MODE0), shunt = +5 V = 1, sem shunt =
pull-down = 0:

| MODE1 MODE0 | Modo | Atributo | Fonte | Mistura por célula |
|---|---|---|---|---|
| 0 0 | base | 4 planos de 512 B (U2) | — (FONT_EN ignorado) | — |
| 0 1 | 1 um-ou-outro | 4 planos, **desligado se fonte ligada** | JP8: 256×8 em U2 (chip inteiro) ou 128×12 (sobram 512 B) | não, global pela porta $80 |
| 1 0 | 2 dividida | 1 plano de 512 B ($9E00–$9FFF) | JP8: 256×6 ou 128×12 em U2 ($9800–$9DFF) | sim, pelo atributo |
| 1 1 | 3 terceiro chip | 4 planos (U2) | JP8: 256×8 em U12 (chip inteiro) ou 128×12 (sobram 512 B) | sim, pelo atributo |

Padrão de montagem sugerido: JP5/JP6 sem shunt (modo 00), JP1/JP2/JP3/JP7
em AUTO (2–3), JP4 em 1–2 (original), **JP8 com shunt nas opções 1/3
(256×8) e sem shunt na opção 2 (128×12 altura cheia; shunt só se os 256
caracteres valerem o glifo de 6 linhas)**. Ao ligar, a máquina é a
original com 8 KiB, como na base. Trocar JP8 com a placa montada exige
recarregar a fonte no outro formato — o conteúdo gravado não serve nos
dois.

## 3. Enables efetivos e tabela-verdade

```
FONT_EFF = FONT_EN AND (MODE0 OR MODE1)              ; modo 00 ignora fonte
ATTR_EFF = ATTR_EN AND NOT (modo01 AND FONT_EN)      ; opção 1: fonte vence
MAP_EFF  = MAP_Q AND modo11                          ; mapa só na opção 3
TOP_EN   = ATTR_EFF OR FONT_EFF OR MAP_EFF
CPU_TOP  = TOP_EN AND Y3A        ; Y3A = NOT /Y3, acesso CPU a $9800-$9FFF
U2_SCAN  = ATTR_EFF OR (FONT_EFF AND NOT modo11)     ; U2 na varredura
U12_SCAN = FONT_EFF AND modo11                       ; U12 na varredura
U2_CPU   = CPU_TOP AND NOT MAP_EFF                   ; alvo CPU no topo: U2
U12_CPU  = CPU_TOP AND MAP_EFF                       ; alvo CPU no topo: U12
U2_EN    = U2_SCAN OR U2_CPU        U12_EN = U12_SCAN OR U12_CPU
```

ATTR_EFF comanda o mux de modo (U5/U6) e a escolha da fonte de seleção do
mux DD; FONT_EFF comanda FONT_SEL. LED D1 segue ATTR_EN cru (na opção 1
com os dois ligados o LED acende mas o atributo está inativo — o LED D2 é
o de FONT_EN).

Tabela por modo/enable (A=ATTR_EN, F=FONT_EN; MAP_Q só importa no 11):

| Modo | A F | ATTR_EFF | FONT_EFF | TOP_EN | Varredura U2 | Varredura U12 | Alvo CPU topo |
|---|---|---|---|---|---|---|---|
| 00 | 0 0 | 0 | 0 | 0 | — | — | 6264 |
| 00 | 0 1 | 0 | 0 | 0 | — | — | 6264 |
| 00 | 1 0 | 1 | 0 | 1 | atributo 4 planos | — | U2 |
| 00 | 1 1 | 1 | 0 | 1 | atributo 4 planos | — | U2 |
| 01 | 0 0 | 0 | 0 | 0 | — | — | 6264 |
| 01 | 0 1 | 0 | 1 | 1 | fonte | — | U2 |
| 01 | 1 0 | 1 | 0 | 1 | atributo 4 planos | — | U2 |
| 01 | 1 1 | 0 | 1 | 1 | fonte (atributo fora) | — | U2 |
| 10 | 0 0 | 0 | 0 | 0 | — | — | 6264 |
| 10 | 0 1 | 0 | 1 | 1 | fonte (endereço sempre fonte) | — | U2 |
| 10 | 1 0 | 1 | 0 | 1 | atributo 1 plano | — | U2 |
| 10 | 1 1 | 1 | 1 | 1 | atributo+fonte em fases | — | U2 |
| 11 | 0 0 | 0 | 0 | MAP_Q | — | — | MAP_Q? U12 : 6264 |
| 11 | 0 1 | 0 | 1 | 1 | — | fonte | MAP_Q? U12 : U2 |
| 11 | 1 0 | 1 | 0 | 1 | atributo 4 planos | — | MAP_Q? U12 : U2 |
| 11 | 1 1 | 1 | 1 | 1 | atributo 4 planos | fonte | MAP_Q? U12 : U2 |

Notas: no modo 11 com MAP_Q=1 e tudo o resto desligado, TOP_EN=1 só para
carregar a fonte no U12. No modo 11 com fonte ligada, atributo desligado
e MAP_Q=0, a CPU no topo mira o U2 (dá para preparar o plano antes de
ligar o atributo). No modo 10 só com atributo, o plano é o de $9E00–$9FFF
e o resto do U2 é RAM da CPU sem função na varredura; só com fonte, o
atributo de $9E00–$9FFF idem.

## 4. Sequência mágica e jumpers

Sequência da base, estendida: $A5, $5A, $A5, comando em $9E00–$9FFF
(recomendado $9FFF), janela ligada. Byte de comando:

| Bit | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| | 0 | ATTR_Q | 0 | PG1_Q | PG0_Q | **MAP_Q** | **FONT_Q** | 0 |

EXEC aceita bits 2/1 livres; o padrão conferido é bits 7/5/0 = 0
(P0 = /D′7·/D′5·/D′0). Os passos $A5/$5A não carregam registrador nenhum;
só o EXEC carrega ATTR/PG1/PG0/MAP/FONT de uma vez — trocar só a fonte
exige reenviar o estado inteiro dos outros bits. Exemplos: atributo+fonte
página 0 = $42; dividida atributo+fonte (página ignorada) = $42; opção 3
fonte+mapa = $06; atributo+fonte+mapa = $46; desligar tudo = $00. As
quatro escritas vão para o chip alvo **antes** da troca: o byte $9FFF
sacrificado é o do 6264 (TOP_EN=0), o da célula 511 do plano (alvo U2) ou
o byte 511 da sobra da fonte (alvo U12, formato 128×12; no 256×8 é a
linha 7 do código $FF) — reescrever depois, como na base.

Jumpers: JP1 ATTR_EN, JP2 PG0, JP3 PG1, JP4 A/S sem atributo (base,
inalterados); **JP5 MODE0** e **JP6 MODE1** (2 pinos, shunt=+5 V=1, sem
shunt pull-down R10/R11=0); **JP7 FONT_EN** (3 pinos como o JP1: 1–2
forçado ligado, 2–3 AUTO FONT_Q, sem shunt desligado pelo pull-down R9);
**JP8 FMT8** (v2, 2 pinos: shunt = formato 256 caracteres, sem shunt =
128×12 pelo pull-down R15; seção 5). MAP_Q não tem jumper: só pela
sequência mágica (bancada usa o comando $04/$06). Registradores nascem
em 0 no power-up (conferir datasheet do fabricante da GAL, como na base).
Byte $9FFF sacrificado por formato: 128×12 nas opções 1/3 = sobra;
256×8 = linha 7 do código $FF; dividida (qualquer formato) = célula 511
do atributo — reescrever depois, como na v1.

## 5. Fonte: código de 8 bits, formatos por JP8 (v2)

A conta que manda: **256 caracteres × 12 linhas = 3.072 B**. O chip de
fonte das opções 1/3 tem 2.048 B e o da dividida guarda fonte+atributo
nos mesmos 2.048 B — 256×12 não cabe em nenhuma opção com 6116 (seção
5.4). O que a v2 faz é gastar os bytes existentes no eixo que Marcelo
priorizou — 256 códigos — pagando em altura de glifo, com o formato
128×12 da v1 preservado por jumper para quem preferir altura cheia:

| JP8 | Opções 1/3 (fonte 2.048 B) | Opção 2 dividida (fonte 1.536 B + atributo 512 B) |
|---|---|---|
| shunt (FMT8=1) | **256×8** = 2.048 B exatos, chip inteiro, sem sobra | **256×6** = 1.536 B exatos |
| sem shunt (FMT8=0) | 128×12 = 1.536 B, sobram 512 B | 128×12 = 1.536 B |

Glifo: 256×8 comporta 5×7 com uma linha de respiro/descendente ou 6×8
cheio; linhas 8–11 da célula em branco (seção 9). 256×6 comporta no
máximo glifo de 6 linhas (5×5 + respiro, sem descendente de verdade) e
deixa 6 linhas em branco — é o limite declarado da opção 2 no formato
256, não do chip nem do código: quem precisa de altura na dividida usa
128×12, quem precisa dos 256 códigos com altura usa a opção 3 (256×8)
ou um chip de fonte maior (5.4). 128×12 segue como na v1: ASCII
$20–$7F direto, $00–$1F para acentos/símbolos, bit 7 livre para inverso
sem atributo.

### 5.1 Endereçamento FA (ordem de linha, só fiação + um mux)

```
FA0-FA6 = D'0-D'6                       (direto, como na v1)
FA7-FA10 = U30 (74HCT157, S=FMT8):
  FMT8=0 (128x12): FA7=LIN0 FA8=LIN1 FA9=LIN2 FA10=LIN3
                   FA = linha*128 + código7      (v1, inalterado)
  FMT8=1 (256):    FA7=D'7  FA8=LIN0 FA9=LIN1 FA10=LIN2
                   FA = (linha mod 8)*256 + código8
```

FA alimenta as entradas B do mux de endereço do U2 (U13–U15) e as
entradas A do mux do U12 (U18–U20); o resto da seleção de endereço
(FONT_ADDR_U2, fases, override da CPU) não muda. D′7 ganha dois loads
HCT novos (U30 e U31); LIN0–LIN3 ganham os do U30. Endereço da CPU:
128×12 = $9800 + linha×128 + código ($9800–$9DFF, sobra/atributo
$9E00–$9FFF); 256 nas opções 1/3 = $9800 + linha×256 + código
($9800–$9FFF, chip inteiro); 256 na dividida = $9800 + linha×256 +
código ($9800–$9DFF, atributo $9E00–$9FFF inalterado). Carregar é
escrever linha a linha no formato do JP8, uma vez na inicialização.

Nas linhas em branco do formato 256 o endereço FA continua contando
(linha 8–11 nas opções 1/3 endereça FA de linha 0–3 de novo pelo
`mod 8`; linha 6–7 na dividida endereçaria a região do atributo,
$600–$7FF do U2) — leitura na fase fonte, sem escrita e com DDc forçado
a 0 pelo /G (seção 9): o byte lido não aparece e nada é alterado.

### 5.2 Alternativa 192×8 na dividida — avaliada, não implementada

192×8 = 1.536 B fecharia com glifo de 8 linhas e 192 códigos, mas o
endereçamento não é fiação simples: `linha×192 + código` pede somador,
e o arranjo por blocos (códigos $00–$7F em `linha×128+código`, $80–$BF
em 1.024 + `linha×64 + código−128`) pede FA6–FA10 condicionais ao bit 7
do código **e** ao modo 10, branco para códigos $C0–$FF (senão
aliasam $80–$BF) e mapa de CPU em dois blocos não lineares. Custo
estimado sobre a v2: +1 74HCT157 e gates, e o U30 deixaria de servir
igual aos três modos. A v2 prefere 256×6/128×12 por JP8 com um mux só;
se Marcelo quiser 192×8, é esse o custo e essa a equação.

### 5.3 Passo 16 e sobra

Como na v1, passo 16 (ordem de caractere) não sai de graça e não está
incluído. A sobra de 512 B das opções 1/3 só existe no formato 128×12;
no 256×8 o chip de fonte é todo fonte e a sobra some — software que
usava a sobra como RAM precisa do JP8 aberto ou de outro lugar.

### 5.4 O que faltaria para 256×12

Fonte de 3.072 B: nas opções 1/3 faltam 1.024 B sobre o 6116; na
dividida, fonte+atributo = 3.584 B, faltam 1.536 B sobre o chip único.
Caminhos fora desta placa: (a) chip de fonte de 4 KiB (6264 no lugar do
U12, DIP28, mux de endereço de 12 bits e página/banco para a CPU
carregar 3 KiB por uma janela de 2 KiB — bit livre da sequência mágica
ou do atributo); (b) dois 6116 de fonte selecionados por linha/código;
(c) página de fonte de 128×12 trocada por bit de atributo (dois bancos
de 128, não 256 simultâneos por célula). Nenhum está implementado; o
limite é tamanho de SRAM e janela da CPU, não o código de 8 bits.

## 6. Endereço do U2, GAL adicional e lógica discreta

Mux de endereço do U2: U13–U15 (74HCT157 SOIC, 11 canais, 1 reserva),
seleção comum FONT_ADDR_U2:

| Bit | A (FONT_ADDR=0) | B (FONT_ADDR=1) |
|---|---|---|
| UA0–UA6 | Ap0–Ap6 | FA0–FA6 = código D′0–D′6 |
| UA7 / UA8 | Ap7 / Ap8 | FA7 / FA8 (U30, seção 5.1) |
| UA9 / UA10 | A9_NF / A10_NF | FA9 / FA10 (U30) |

```
FONT_ADDR_U2 = NOT CPU_TOP AND FONT_EFF AND NOT modo11
               AND (NOT ATTR_EFF OR PHASE_EFF)
A9_NF  = CPU_TOP ? Ap9  : (modo10 AND ATTR_EN) ? 1 : PG0
A10_NF = CPU_TOP ? Ap10 : (modo10 AND ATTR_EN) ? 1 : PG1
```

Leitura da tabela de FONT_ADDR_U2: modo 01 com fonte → sempre fonte
(precedência sobre o atributo); modo 10 fonte sem atributo → sempre
fonte; modo 10 com os dois → só na fase fonte (PHASE_EFF=1); modos 00/11
→ nunca (no 11 a fonte está no U12). **CPU no topo força endereço CPU**
(CPU_TOP zera FONT_ADDR_U2 e A9_NF/A10_NF viram Ap9/Ap10: UA = Ap0–10
inteiro). CPU na faixa baixa não força: o endereço segue a varredura com
Ap/D′ da CPU durante o blanking, sem escrita (/WE16 bloqueado) e sem 245
— mesmo comportamento da base, só muda o byte que AT mostra no blanking.


O que ficou em discreto SOIC, e por quê: FONT_SEL (precisa de ATB5/6/7 +
IE80/AG80/AS_SRC, 6 entradas que não cabem em nenhuma das GALs junto com
o resto), fase/captura (RC/Schmitt/XOR, analógico), REGION_IN (libera
D′1 na GAL de estado) e o contador (clock no /HS, incompatível com o
clock /WE da GAL de estado). Alocação: U24 74HCT32 (CLK574, ALPHA,
MODE_OR, BLANK_RAW na v2), U25 74HCT00 (4 inversões da seleção), U26/U27
74HCT08 (ALPHA_ATTR/ALPHA_80, mux por ATTR_EFF, FONT_SEL), U29 74HCT08
(REGION_IN, PHASE_EFF, BLANK na v2), U10/U28 74HCT86 (fase e janela /MS),
U9/U23 74HCT14 (atrasos /WE, DA0, /MS e clock do contador). **V2: U30
74HCT157 (mux FA7–FA10, S=FMT8), U31 74HCT08 (M10, LIN21, T6, INV_NF),
U32 74HCT00 (nMODE0, nG_DD, nFONT_FMT8, 1 reserva)** — as GALs não têm
saída livre (10/10 macrocélulas nas duas de controle) e as entradas
novas (FMT8, LIN, FONT_SEL) não cabem nelas; +3 SOIC é o custo mínimo
sem redesenhar as GALs. Gates sobrando têm entrada aterrada e saída
livre, declaradas no netlist.

## 7. Latch, fases e temporização da célula

### 7.1 Cadeia de fase

U8 74HCT574 **sempre populado**, D=AT0–7, Q=ATB0–7 direto (sem os 0 Ω
direto/latch da base; R101–R118 não existem nesta placa). ATB alimenta o
mux de modo e a seleção FONT_SEL — o atributo da célula fica congelado
enquanto o endereço do U2 troca para a fonte.

```
DA0 ─R6 2,2k/C14 100p─► Schmitt ─► DA0_N1 ─Schmitt─► DA0_D150 (~150 ns)
DA0_D150 ─R7 1,3k/C15 100p─► Schmitt ─► DA0_N2 ─Schmitt─► DA0_D240 (~240 ns)
CLK_DA     = DA0_D150 XOR DA0_D240   ; pulso, subida ~150 ns, largura ~90 ns
ATTR_PHASE = DA0 XOR DA0_D240        ; 1 nos primeiros ~240 ns da célula
FONT_PHASE = NOT ATTR_PHASE          ; 0 = fase atributo, 1 = fase fonte
PHASE_EFF  = FONT_PHASE AND NOT MS_WIN
CLK574     = CLK_DA OR MS_PULSE
```

Atrasos nominais por RC+limiar Schmitt, na mesma ordem dos da base
(conferir e ajustar R6/R7 no protótipo). FONT_PHASE troca **depois** da
captura, com ~90 ns de margem: o AT capturado já assentou e o hold do
574 está folgado (AT só muda ~85 ns depois da troca de endereço).

### 7.2 Captura pós-concessão (primeira célula)

MS_WIN = /MS XOR /MS_D240 (janela de 240 ns após cada borda do /MS) e
MS_PULSE = /MS_D150 XOR /MS_D240 (pulso com subida ~150 ns após a borda).
Na subida do /MS (fim da concessão), PHASE_EFF=0 força endereço de
atributo e o MS_PULSE recaptura ATB com o endereço já de volta ao DA —
cobre o caso sem borda de DA0 na célula 0 (correção 6). Na descida do
/MS o pulso captura lixo de blanking, sem efeito visível, e a janela
mascara a fase por 240 ns com a CPU dona do barramento (endereço de
atributo durante a janela não escreve nada: /WE16 só com alvo no topo).
Se o osciloscópio mostrar que DA0 sempre borda na primeira célula, a
captura pós-/MS é inofensiva e pode ficar.

### 7.3 Orçamento de tempo (célula ≈ 1,8 µs, nominal)

| Instante | Evento |
|---|---|
| 0 | fronteira: DA/A′ muda; 6264 entrega código em D′ (~85 ns) |
| ~85–115 ns | AT válido (mux endereço ~15 ns + 6116 70–100 ns) |
| ~150 ns | CLK574 captura atributo; pinos de modo assentam ~185 ns |
| ~240 ns | FONT_PHASE troca o mux de endereço do U2 para a fonte (dividida) |
| ~340–370 ns | byte de pontos válido em DDc (mux 15 + 6116 70–100 + mux DD 15) |
| resto (~1,45 µs) | folga; nada muda até a próxima fronteira |

Nas opções 1/3 não há fases: o endereço de fonte é contínuo e DDc válido
a ~185–215 ns (código 85 + mux 15 + SRAM 70–100 + mux DD 15; com atributo
ativo, FONT_SEL assenta junto com ATB, ~215 ns). **V2:** no formato 256
o FA7 passa pelo U30 depois do D′7, somando ~15 ns ao caminho do bit 7
do endereço nas opções 1/3 (DDc ~200–230 ns); na dividida o FA já
assentou quando a fase troca (~240 ns), sem custo. INV_NF soma ~20–30 ns
(NAND+AND) ao INV sem atributo — assenta muito antes de qualquer
amostragem plausível. nG_DD só troca no blanking horizontal. A dividida paga ~130 ns
a mais pela captura+troca — é o preço de um chip só, ainda ~20% da
célula. Se apertar, R6/R7 menores antecipam captura e fase (captura a
~120 ns e fase a ~190 ns levam DDc a ~290–320 ns, com setup do latch mais
justo para 6116 de 100 ns; especificar 6116 de 70 ns na dividida dá folga
dos dois lados).

## 8. Contador de linha U11 (74HCT161)

```
CLK161 = NOT /HS        ; borda de subida no fim da linha ativa
/LOAD  = RP             ; preset SÍNCRONO do 161, amostrado na borda
/CLR   = /FS            ; clear assíncrono
ENP=ENT=+5 V, preset PRE3..PRE0 = 0000 (R301-R304; R305-R308 DNP)
saídas LIN0-LIN3 (QA-QD)
```

Com o clock no fim da linha, LIN vale durante a linha ativa inteira e
incrementa ao sair dela. **Preset definido: 0000**, com a premissa de que
o RP baixo abrange a borda de CLK161 que encerra a última linha da
fileira anterior: nessa borda o contador carrega 0000 e a primeira linha
da fileira seguinte roda com LIN=0, depois 1…11 nas linhas seguintes. O
/FS zera no sincronismo vertical; quem ressincroniza fileira a fileira é
o RP. Durante blanking vertical e linhas fora de fileira, LIN conta o
que for — endereço de fonte no blanking não aparece.

**Preset e posição do glifo 256 (v2):** com o preset padrão 0000 o glifo
256×8 ocupa as linhas 0–7 da célula e o branco fica embaixo (4 linhas;
256×6: glifo 0–5, branco 6 embaixo) — degrau em relação à fonte interna
ao misturar. Placa dedicada ao formato 256 pode centralizar por
população do preset: **1110** nas opções 1/3 (LIN = 14,15,0–7,8,9:
branco 2+2, glifo nas linhas 2–9) ou **1101** na dividida 256×6
(LIN = 13,14,15,0–5,6,7,8: branco 3+3, glifo nas linhas 3–8) — provado
no modelo do contador na simulação. Preset de centralização **quebra o
alinhamento do formato 128×12** (a fonte apareceria deslocada e as
linhas de sobra/atributo entrariam na célula): é escolha de montagem
para placa que não vai trocar o JP8, não padrão.

**O que só o osciloscópio confirma:** a fase real RP × /HS no exemplar
(qual borda o RP abrange, polaridade/largura do RP) e se LIN=0 cai na
primeira linha de pontos da fileira. Sintoma de preset errado: primeira
linha do glifo cortada ou repetida. Correção sem redesenhar: trocar o
preset por população (R301–R308: 1111 se LIN estiver adiantado de 1,
0001 se atrasado de 1; nunca os dois 0 Ω do mesmo bit). Pontos de prova:
TP2 (/HS), TP19 (RP), TP23 (CLK161), TP18 (LIN0).

## 9. Mux DD e FONT_SEL

U16/U17 (74HCT157 SOIC): entrada A = DDm0–7 (dado da tela, lado mãe),
B = FONT0–7 (byte de pontos), saída DDc0–7 (lado chip), seleção FONT_SEL,
**/G = nG_DD (v2; na v1 era aterrado)**. DDc tem o mux como único driver,
sempre; com /G=1 a saída do 157 é 0 nos 8 bits.

```
M10       = MODE1 AND NOT MODE0                    ; modo 10 (dividida)
BLANK_RAW = LIN3 OR (M10 AND LIN2 AND LIN1)        ; linha >=8, ou >=6 na dividida
BLANK     = FMT8 AND BLANK_RAW
nG_DD     = NOT (FONT_SEL AND BLANK)               ; DDc=0: célula de fonte fora do glifo
```

FONT_SEL **não** é mascarado por BLANK: mascarar devolveria DDc ao byte
de código (correção 8). O branco pelo /G vale só na célula de fonte —
célula interna/semigráfica/gráfica na mesma linha mantém DDc = DDm nas
12 linhas. LIN muda no fim da linha ativa (clock do contador no /HS),
logo nG_DD troca no blanking horizontal e DDc já nasce 0 na linha em
branco, sem glitch na área ativa; FONT_SEL é estável dentro da linha
(atributo latched ou seleção global estática).

```
ALPHA_ATTR = ATB5 AND NOT ATB7 AND NOT ATB6     ; INT/EXT=1, A/G=0, A/S=0
ALPHA_80   = IE80 AND NOT AG80 AND NOT AS_SRC   ; idem pela porta $80
ALPHA      = ATTR_EFF ? ALPHA_ATTR : ALPHA_80
FONT_SEL   = FONT_EFF AND ALPHA
```

Por modo: **10/11 com atributo** e **01 sem fonte** (FONT_SEL=0 de
qualquer forma) usam o atributo latched da célula — mistura
interno/externo célula a célula, semigráfico (A/S=1) e gráfico (A/G=1)
nunca são tocados. **01 com fonte** (atributo não existe, ATTR_EFF=0),
**10/11 fonte sem atributo**: seleção global pela porta $80, tela
inteira. **00**: FONT_EFF=0, DDc=DDm sempre. Atenção ao JP4: sem atributo,
AS_SRC é a fonte do A/S; com JP4 em 2–3 (A/S=D′7), célula com bit 7=1
vira semigráfica e não seleciona fonte — coerente, mas para fonte global
o JP4 fica em 1–2 (porta $80) — no formato 256 isso é obrigatório para
códigos ≥ $80 (correção 10). FONT_SEL não é mascarado por CPU//MS:
durante a concessão DDc pode mostrar byte de fonte de código da CPU, em
blanking, sem briga de driver (e nG_DD pode zerá-lo se LIN estiver em
linha de branco, também em blanking).

### 9.1 INV: atributo manda, bit 7 é código (v2)

```
INV_NF = D'7 AND NOT (FONT_SEL AND FMT8)   ; U31/U32
INV_C  = ATTR_EFF ? ATB0 : INV_NF          ; mux U6 (A=INV_NF, B=ATB0)
```

| Situação | INV_C | Leitura |
|---|---|---|
| Atributo ativo (qualquer formato) | **ATB0 sempre** | bit 7 da célula é código (256) ou livre (128) |
| Sem atributo, fonte 256, célula de fonte | **0** | inverso por célula não existe; glifo invertido é outro código |
| Sem atributo, fonte 256, célula interna/semi/gráfica | D′7 | original preservado fora da fonte |
| Sem atributo, fonte 128×12 | D′7 | v1/original |
| Fonte e atributo desligados | D′7 | **compatibilidade original integral** |

O INV=0 nas linhas em branco é parte do branco: DDc=0 com INV=1 viraria
linha cheia. Como FONT_SEL não é mascarado por BLANK, a máscara de
INV_NF cobre as linhas em branco também. Na opção 1 com fonte ligada
não há atributo (ATTR_EFF=0 por construção), então o formato 256 nela é
256 códigos sem inverso por célula — declarado, é o preço do
um-ou-outro; inverso por célula com 256 códigos pede opção 2 ou 3.

## 10. Terceiro chip, CPU no topo e CS/WE/245

U12 6116 DIP24 em soquete, DNP nas opções base/1/2. Endereço por
U18–U20 (74HCT157 SOIC): A = FA0–10 (v2, seção 5.1), B = Ap0–10,
seleção U12_CPU — varredura endereça a fonte, CPU mirando o U12 endereça
RAM comum. I/O FIO0–7: CPU pelo segundo 245 (U21, /G=/G245B da GAL B,
DIR comum), fonte pelos 0 Ω R211–R218. Nas opções 1/2, FONT vem de AT
pelos R201–R208. Nunca os dois conjuntos.

CPU no topo ($9800–$9FFF): TOP_EN desabilita o 6264 só nesse acesso
(CS2_64=0, /WE64 bloqueado), como na base. Alvo único: modo 11 com
MAP_Q=1 → U12, senão U2 (se TOP_EN=1); TOP_EN=0 → 6264 integral.

```
/CS16 = NOT U2_EN        /WE16 = /WE_D OR NOT U2_CPU     /G245  = NOT U2_CPU
/CS12 = NOT U12_EN       /WE12 = /WE_D OR NOT U12_CPU    /G245B = NOT U12_CPU
DIR245 = /WE  (1 = escrita D'->AT/FIO, 0 = leitura AT/FIO->D')
CS2_64 = NOT CPU_TOP     /WE64 = /WE_D OR CPU_TOP       /OE SRAM = /WE
```

(U2_CPU/U12_CPU já incluem Y3A.) U2 é selecionado na varredura quando
atributo ou fonte-em-U2 ativos; U12 quando modo 11 + FONT_EN. Situações:

| Situação | 6264 | U2 | U12 | Quem dirige D′ |
|---|---|---|---|---|
| Varredura, TOP_EN=0 | lê tela | deselec. | deselec. | 6264 |
| Varredura, atributo/fonte | lê tela | lê (fases na dividida) | lê fonte (modo 11) | 6264 |
| CPU lê/escreve faixa baixa | alvo | sem escrita, 245 fora | idem | 6264 / CPU |
| CPU lê topo, TOP_EN=0 | alvo | — | — | 6264 |
| CPU lê topo, alvo U2/U12 | desabilitado | lê via U7 | lê via U21 | 245 do alvo |
| CPU escreve topo, alvo U2/U12 | desabilitado, /WE bloqueado | escreve via U7 | escreve via U21 | CPU |
| Janela /WE_D da escrita | tri-state (/OE) | tri-state (/OE), 245 dirige AT | idem FIO | CPU |

Sem briga em nenhum caso enumerado (simulação, seção 12), incluindo o
transitório /WE=0 com /WE_D ainda alto: nenhuma SRAM escreve antes do
/WE_D e nenhuma dirige contra CPU/245 graças ao /OE=/WE. Atraso novo a
conferir: /CS16 e /G245 passam por duas GALs em série (U22→U3, ~30 ns a
mais que a base) no acesso da CPU ao topo — dentro da concessão /MS, mas
medir a sobreposição D′ na leitura do topo como já previsto na base.

## 11. Mapa da CPU por opção e contagem

Janela $8000–$9FFF; faixa baixa $8000–$97FF sempre 6264 (tela). Topo
$9800–$9FFF conforme TOP_EN/alvo:

| Modo | TOP_EN=0 | Alvo U2 | Alvo U12 (MAP_Q=1) |
|---|---|---|---|
| 00 | 6264 integral | 4 planos atributo (página = Ap10/Ap9) | — |
| 01 | 6264 integral | fonte ligada: JP8 aberto fonte $9800–$9DFF + sobra $9E00–$9FFF, JP8 shunt fonte 256×8 $9800–$9FFF; fonte desligada: 4 planos | — |
| 10 | 6264 integral | fonte $9800–$9DFF (128×12 ou 256×6, pelo JP8) + atributo $9E00–$9FFF (um plano) | — |
| 11 | 6264 integral | 4 planos atributo | JP8 aberto fonte $9800–$9DFF + sobra $9E00–$9FFF; JP8 shunt fonte 256×8 $9800–$9FFF |

Endereço dentro da fonte: 128×12 = $9800 + linha×128 + código7;
256 = $9800 + linha×256 + código8 (linha 0–7 nas opções 1/3, 0–5 na
dividida). Formato é do JP8, não de software: o mesmo endereço guarda
bytes diferentes nos dois formatos, e trocar o jumper exige recarregar.

Contagem de chips (detalhe em `BOM-LOGICA.csv`, gerada por
`gerar_bom.py`): base/1/2 = **27 chips** (2 SRAM, 3 GAL, 8×157, 1×245,
574, 161, 2×14, 2×86, 32, 2×00, 4×08); opção 3 = **32 chips** (+6116,
+3×157, +245). A v2 soma +3 SOIC (U30–U32) sobre a v1 em todas as
populações. Corrente: +1 GAL sobre a base (pior caso da ordem de
dezenas de mA; versão CZ reduz), +1 SRAM na opção 3 e HCT desprezível —
somar à conferência de folga da fonte do exemplar já prevista na base.

## 12. Verificação

- **JEDEC** (`VERIFICACAO-JEDEC.md`): **GALs inalteradas na v2** —
  `.pld`/`.jed` idênticos aos da v1 (md5 conferidos), reverificados
  nesta pasta por enumeração exaustiva (`verificar_jedec_3op.py`).
  U3: 4.096 casos, U22: 2.048, U4: 65.536 (entradas × estados), **0
  divergências**, checksums de fusíveis CA672 / C11D7 / C91F3.
- **Simulação** (`sim_3op.py` → `SIMULACAO.txt`): **86.499 casos, 0
  falhas** — equações dos `.pld` contra a especificação, sistema
  modos×enables×fase×CPU×formato×vetores código8 nas duas populações
  (drivers únicos, alvo único, endereços UA/VA), FA exaustivo
  formato×linha×código8 (8.192 casos; coberturas 256×8=2.048,
  256×6=1.536 e 128×12=1.536 endereços exatos, sem invadir
  atributo/sobra), célula v2 FONT_SEL×branco×INV por
  modo×enables×formato×tipo de célula×linha 0–15×código8 (65.536
  casos, incluindo compatibilidade INV=D′7 com fonte desligada/128 e
  INV=ATB0 com atributo), sequência mágica, contador de linha
  (incl. presets de centralização 1110/1101) e netlist (174
  componentes, 237 redes, U30–U32/JP8 estruturais).

## 13. Riscos e o que só o osciloscópio confirma

1. **Amostragem de DD pelo MC6847** (risco principal, herdado do estudo):
   DDc válido a ~340–370 ns da fronteira na dividida, ~185–215 ns nas
   opções 1/3 no formato 128×12 e ~200–230 ns no 256 (U30 no FA7). Medir DDc0 (TP21) contra DA0 (TP1) e olhar o primeiro
   pixel em troca interno↔externo. Mitigação pronta: R6/R7 menores,
   6116 de 70 ns.
2. **Fase do contador de linha**: RP (TP19) × /HS (TP2) × CLK161 (TP23) ×
   LIN0 (TP18) contra a primeira linha de pontos da fileira; preset
   ajustável por R301–R308 (seção 8).
3. **Primeira célula pós-/MS**: DA0 (TP1) × /MS (TP8) × CLK574 (TP6) ×
   AT7 (TP9); confirmar a recaptura e que PHASE_EFF não atrasa a fonte
   da célula 0 além do orçamento.
4. **Atrasos RC reais** de DA0_D150/D240 e /MS_D150/D240 (tolerância de
   R/C e limiar Schmitt): medir CLK574/FONT_PHASE (TP6/TP17) contra DA0 e
   ajustar R6/R7/R13/R14.
5. **Concessão e topo**: largura do /WE após o /MS, setup de D′/A′ na
   borda que clocka a GAL de estado, sobreposição em D′ ao habilitar
   U7/U21 com duas GALs em série, /WE64 (TP5) bloqueado no topo.
6. **Glitch de modo na fronteira**: com latch sempre populado o modo muda
   limpo a ~185 ns; conferir AG_C (TP3) no primeiro pixel — se o MC6847
   reagir combinacionalmente, é aqui que aparece.
7. **GAL**: reset de power-up dos registradores (ATTR/PG/FONT/MAP nascem
   0), corrente das três, suporte a ATF22V10/GAL22V10 no gravador —
   pendências herdadas da base, agora ×3.
8. **Software**: topo deixa de ser VRAM de dados com TOP_EN=1; byte $9FFF
   sacrificado a cada sequência mágica; na dividida a página de atributo
   some (1 plano) e PRINT/rolagem precisam manter plano+fonte; formato
   da fonte é linha-major nas três opções.
9. **Herdados sem mudança**: mecânica interposer/conector, CLK real da
   máquina PAL-M, RAM de 64 KiB atrás da janela, folga da fonte (agora
   com +19/+24 chips sobre a base), níveis HCT/SRAM VIH ≤ 2,4 V.
10. **V2 — branco e INV no osciloscópio**: nG_DD (derivar de TP29 BLANK
    + TP16 FONT_SEL) e DDc0 (TP21) na transição linha 7→8 (256×8) ou
    5→6 (256×6): DDc tem de nascer 0 na linha em branco e INV_C tem de
    estar 0 na célula de fonte 256 sem atributo (TP30 INV_NF). FMT8 no
    TP28.
11. **V2 — software/formato**: JP8 é formato físico; fonte gravada num
    formato não serve no outro, a sobra das opções 1/3 some no 256×8,
    PRINT/rolagem na dividida 256×6 mantêm atributo+fonte como na v1, e
    código ≥ $80 em tela de fonte global exige JP4 em 1–2. Glifo 256
    encostado no topo da célula no preset padrão (centralização opcional
    por preset, seção 8, quebra o 128×12).

## 14. Delta para o layout em curso (v2 sobre a v1)

Para o executor de layout incorporar sem reler a v1 inteira. **Nada aqui
foi aplicado a `layout-final/`** — é a lista do que muda.

Componentes novos (todos populados nas populações base/1/2/3):

| Ref | Valor | Footprint | Função |
|---|---|---|---|
| U30 | 74HCT157 | SOIC-16 | mux FA7–FA10, S=FMT8 |
| U31 | 74HCT08 | SOIC-14 | M10, LIN21, T6, INV_NF |
| U32 | 74HCT00 | SOIC-14 | nMODE0, nG_DD, nFONT_FMT8, 1 reserva |
| JP8 | pin header 1×2 | 2,54 mm vertical | FMT8 (shunt=256) |
| R15 | 10 kΩ | 0805 | pull-down FMT8 |
| C40–C42 | 100 nF | 0805 | desacoplamento U30–U32 |
| TP28–TP30 | test point | THT pad | FMT8, BLANK, INV_NF |

Redes que mudam de destino (mesmo nome, novo trecho):

- `FA7–FA10` (novas): saída do U30 → entradas B de U14 (FA7) e U15
  (FA8–FA10) e entradas A de U19 (FA7) e U20 (FA8–FA10). Substituem as
  ligações diretas LIN0–LIN3 nesses pinos da v1.
- `LIN0–LIN3`: ganham entradas no U30 (LIN0: pinos 2 e 6; LIN1: 5 e 10;
  LIN2: 11 e 13; LIN3: 14) e LIN1/LIN2/LIN3 entram em U31/U24 (branco).
- `Dp7`: ganha entradas em U30 pino 3 e U31 pino 12; **sai** do U6
  pino 14, que passa a receber `INV_NF` (U31 pino 11).
- `nG_DD` (nova): U32 pino 6 → U16 pino 15 e U17 pino 15 (/G do mux DD,
  aterrado na v1 — desfazer o aterramento).
- `FMT8` (nova): JP8 pino 2 + R15 → U30 pino 1, U29 pino 12, U32
  pino 10, TP28.
- `FONT_SEL`: ganha entradas em U32 pinos 4 e 9. `MODE0/MODE1`: MODE0
  ganha U32 pinos 1/2, MODE1 ganha U31 pino 1.
- Gates reserva da v1 ocupados: U24 canal 4 (BLANK_RAW) e U29 canal 4
  (BLANK) — na v1 tinham entrada aterrada e saída livre.
- Redes internas novas, curtas se U30–U32 ficarem perto de
  U13–U17/U24/U29: `M10`, `LIN21`, `T6`, `BLANK_RAW`, `BLANK` (+TP29),
  `nMODE0`, `nFONT_FMT8`, `INV_NF` (+TP30).

Sem mudança: GALs e seus pinos, SRAMs, mux de modo, latch, fases,
contador, jumpers JP1–JP7, conjuntos 0 Ω, população por opção (U30–U32
e JP8 populados sempre, inclusive no modo base). Área: +3 SOIC
(1× SOIC-16, 2× SOIC-14) + JP8 + 4× 0805 + 3 TP sobre o placement da
v1; corrente HCT desprezível. Roteamento: FA7–FA10 cruzam do U30 para
os dois muxes de endereço (U2 sempre populado, U12 só na opção 3, mas
as trilhas existem nas duas populações).

Fabricação, compra e layout seguem só com aprovação expressa e as
conferências no exemplar.
