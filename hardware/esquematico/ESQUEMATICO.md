# VRAM2 — esquemático lógico detalhado (sem layout)

Preparado por Marcelo Coelho Silva.

Desenho lógico pino a pino da VRAM2 do CCE MC-1000: placa única que substitui a
plaquinha de VRAM (conector de 28 pinos) e carrega o MC6847 em interposer
(soquete de 40 pinos na placa, pinos torneados embaixo). Só esquemático/lógica;
layout, geometria e fabricação dependem de medição no exemplar e de ordem nova.

Base: `../../CONCEITO.md`, `../../CIRCUITO-ORIGINAL.md`,
`../../ATRIBUTOS-PC6001.md`, `../../INTERPOSER.md` e
`../../../mc1000-esquemas/RELATORIO.md` (circuito original porta a porta).
Pinagem do MC6847 conferida no datasheet Motorola MC6847/MC6847Y (DS9823):
**VSS = pino 1, VCC = pino 17** (o pino 16 é DA8).

## Decisões fechadas neste desenho

1. **Memória: 6264 (8 KiB, dados) + 6116 (2 KiB, atributos).** O 6116 guarda
   quatro planos de 512 bytes; o plano ativo é endereçado em paralelo por
   A′0–A′8 (índice da célula em texto/semigráfico, faixa vertical em CG6/RG6),
   com A9/A10 = página durante a varredura.
2. **A11/A12 do 6264 reconstruídos dos /Y** (o conector só traz A′0–A′10):
   `A11 = NOT(/Y1 AND /Y3)`, `A12 = NOT(/Y2 AND /Y3)`. Válido nos dois donos
   do barramento, porque os /Y são decodificados na placa-mãe a partir do
   segmento A′, que é do MC6847 na varredura e da CPU durante a concessão /MS.
   DA11/DA12 do interposer **não** são usados para isso: durante o /MS eles
   estão em tri-state e não carregam o endereço da CPU — seria preciso um mux
   a mais para ganhar ~40 ns que o período de célula (~1,8 µs) não pede.
3. **Liga/desliga dos atributos: jumper + sequência mágica (AUTO).**
   JP1 escolhe a fonte de `ATTR_EN`: forçado desligado (sem shunt), forçado
   ligado (+5 V) ou AUTO (registrador da GAL de estado, desligado ao ligar a
   máquina, ligado/desligado por software pela sequência mágica da seção 6).
   Não há porta livre — a porta $80 está cheia — e roubar combinação de bits
   dela (ex.: GM com A/G=0) ligaria o modo por acidente em software existente.
   A sequência mágica só observa escritas da CPU no topo da janela, que a
   VRAM2 já enxerga pelo conector.
4. **Com atributos ligados**, /Y3 (acesso da CPU a $9800–$9FFF) seleciona o
   6116 e desabilita o 6264 no topo (CS2 baixo, /WE do 6264 bloqueado);
   **desligados**, o 6264 é integral nos 8 KiB, o 6116 fica deselecionado e a
   máquina é a original com 8 KiB. /WE é separado para cada chip (seção 5).
5. **Leitura do plano pela CPU existe**: buffer bidirecional 74HCT245 liga AT0–AT7 ao
   barramento D′ só durante acesso da CPU ao topo com atributos ligados
   (leitura e escrita do plano como RAM comum).
   Fora disso a saída do 6116 (AT) é separada de D′ e nunca briga com ele.
6. **Sem latch no caminho padrão**: a saída do 6116 vai direto ao mux de modo.
   A transição de modo fica ~85 ns após a fronteira da célula, alinhada com a
   transição do próprio dado DD (o uso documentado do A/S seguindo o DD7, como
   no CoCo/Dragon). Um 74HCT574 com clock derivado do DA0 fica como
   **footprint DNP** (não populado) com resistores de 0 Ω de seleção, para
   teste A/B no protótipo se o osciloscópio mostrar sensibilidade a glitch
   (seção 7).
7. **Lógica: 2× GAL22V10 + HCT discreto.** GAL de controle (decode/WE/CS/mux
   de página), GAL de estado (sequência mágica + registradores ATTR/página),
   2× 74HCT157 para o mux de modo de 8 bits (um GAL só não tem pinos: o mux
   precisa de 16 entradas de dado + seleção; a GAL22V10 tem no máximo 14
   entradas com 8 saídas), 74HCT245 de acesso ao plano e 74HCT14 (atraso do /WE e,
   se populado, clock do latch). Família **HCT**, não HC: as entradas recebem
   sinais 74LS da placa-mãe (VOH mínimo 2,7 V não garante o VIH de 3,15 V do HC).

## 1. Arquitetura e redes principais

```
J1 (28p, plaquinha)                VRAM2                         J2 (interposer 40p)
A'0–A'10 ──────┬────────────► U1 6264 A0–A10        DA0–DA12, DD0–DD7: passagem
/Y1,/Y2,/Y3 ───┼──► U3 GAL controle ─► A11/A12, CS2, /WE64, /WE16, /CS16,
/WE ───────────┤        ▲               /G245, DIR245, A9/A10 do 6116
D'0–D'7 ◄──────┼── U1 I/O        ATTR_EN/PG0/PG1 (JP1–JP3 ou U4)
               ├── U7 74HCT245 ◄─► AT0–AT7 ◄── U2 6116 I/O
               └──► U4 GAL estado (sequência mágica, clock = /WE)
A'0–A'8 ───────────► U2 6116 A0–A8
AT0–AT7 ──[0Ω direto | 574 DNP]──► U5/U6 74HCT157 B ◄─ seleção ATTR_EN
porta $80 (J2 lado mãe) ─────────► U5/U6 74HCT157 A
U5/U6 Y ─────────────────────────► pinos de modo do MC6847 (J2 lado chip)
```

Redes: `A'0–A'10`, `D'0–D'7`, `/Y0–/Y3`, `/WE` (R/W da placa-mãe), `AT0–AT7`
(saída do 6116), `ATB0–ATB7` (AT após seleção direto/latch, entrada B do mux),
`ATTR_EN`, `PG0`, `PG1`, `ATTR_Q`, `PG0_Q`, `PG1_Q` (saídas da GAL de estado),
`/WE_D` (/WE atrasado ~100 ns), sinais da porta $80 com sufixo `80`
(`AG80`, `AS80`, `IE80`, `GM0_80`, `GM1_80`, `GM2_80`, `CSS80`) e sinais de
modo lado chip com sufixo `_C` (`AG_C`, `AS_C`, `IE_C`, `GM0_C`, `GM1_C`,
`GM2_C`, `CSS_C`, `INV_C`).

Fato que simplifica tudo: o segmento A′ **é** o segmento DA (a placa-mãe liga
DA0–DA12 em A′0–A′12). Por isso A′0–A′8 do conector já carrega o índice da
célula durante a varredura e o endereço da CPU durante o /MS — o 6116 não
precisa de mux de endereço baixo, e o 6264 idem em A0–A10. Na VRAM2 **não**
se liga DA0–DA10 em A′0–A′10 nem DD0–DD7 em D′0–D′7: seria um caminho em
paralelo com o da placa-mãe, sem função e com capacitância a mais.

## 2. Problema 1 — reconstrução de A11/A12

A metade do 74139 da placa-mãe decodifica A′12/A′11 com enable aterrado:
exatamente um de /Y0–/Y3 está baixo sempre, seja quem for o dono do segmento
(MC6847 na varredura; CPU via buffers 244 durante o /MS). Logo:

| A′12 A′11 | /Y ativo | A11 = NOT(/Y1·/Y3) | A12 = NOT(/Y2·/Y3) |
|---|---|---|---|
| 0 0 ($8000–$87FF) | /Y0 | 0 | 0 |
| 0 1 ($8800–$8FFF) | /Y1 | 1 | 0 |
| 1 0 ($9000–$97FF) | /Y2 | 0 | 1 |
| 1 1 ($9800–$9FFF) | /Y3 | 1 | 1 |

- **Varredura**: DA11/DA12 → A′11/A′12 → 74139 (~22 ns) → GAL (~15 ns) →
  A11/A12 do 6264. Dado válido no pior caso (cruzando fronteira de 2 KiB)
  ~110 ns após a mudança de DA, contra célula de ~1,8 µs. O original já tinha
  atraso da mesma ordem no caminho do /CS (74139 + 6116).
- **CPU via /MS**: A11/A12 da CPU → 244 → A′11/A′12 → mesmo caminho. O /WE
  que chega aos chips é o `/WE_D` atrasado (seção 5), para a escrita só
  começar depois de A11/A12 assentarem.
- **Glitch de decode**: quando A′11 e A′12 mudam juntos ($8FFF→$9000), os /Y
  podem passar por estado intermediário por alguns ns e A11/A12 glitcham
  junto. Na varredura isso é só uma transição de endereço a mais na fronteira
  da célula, com /WE alto (pull-up na placa-mãe) — sem escrita. Na escrita da
  CPU o endereço está estável muito antes do /WE_D cair.
- /Y0 não é usado (pino 1 do J1 só em ponto de prova).

## 3. Problema 2 — conflito do topo e liga/desliga

Com `ATTR_EN=1`, o topo da janela ($9800–$9FFF) é do 6116 para a CPU e o 6264
é desabilitado **só nesse acesso** (CS2 baixo enquanto /Y3 ativo). Na
varredura /Y3 nunca ativa — o MC6847 lê no máximo 6144 bytes ($8000–$97FF) —
portanto o 6264 continua selecionado e entregando a tela inteira, inclusive
CG6/RG6 completos. Com `ATTR_EN=0`, o 6264 cobre os 8 KiB e o 6116 fica
deselecionado (/CS alto, AT em tri-state, buffer de leitura desligado).

Fonte de `ATTR_EN` (JP1, seção 9): desligado / ligado / AUTO. No AUTO o
registrador nasce em 0 ao ligar (reset de power-up da GAL22V10 — **conferir no
datasheet do fabricante escolhido**, ex. ATF22V10C) e o software liga pela
sequência mágica depois de inicializar o plano. Forçado ligado com plano não
inicializado mostra modos aleatórios célula a célula até o software escrever
o plano — só faz sentido com ROM que inicializa o plano cedo. O padrão de
montagem é **AUTO**: ao ligar, a máquina é a original com 8 KiB.

Com atributos desligados, o A/S pode seguir o bit 7 do dado (mod clássico de
blocos, JP4): perde-se o texto inverso, porque o mesmo D′7 comanda o INV.
Padrão do JP4 é a porta $80 (comportamento original); o bit 7 é opção.

## 4. Problema 3 — página do 6116, /CS, /OE e a concessão /MS

- A0–A8 do 6116 = A′0–A′8. A9/A10 = mux na GAL de controle:
  `/Y3 ativo ? A'9/A'10 : PG0/PG1`. Como /Y3 só ativa em acesso da CPU ao
  topo, durante a varredura a página é a do registrador/jumper e durante o
  acesso da CPU ao topo a CPU endereça os 2 KiB inteiros do 6116
  ($9800–$9FFF ↔ deslocamento 0–2047, página = bits A10/A9 do endereço).
- `/CS` do 6116 = `NOT ATTR_EN` (selecionado sempre que os atributos estão
  ligados, para a leitura paralela na varredura). `/OE` aterrado: saída AT
  sempre ativa quando selecionado; no ciclo de escrita o próprio 6116 põe a
  saída em tri-state com /WE baixo (tabela-verdade padrão do 6116).
- AT0–AT7 só vai ao mux de modo, ao buffer de acesso e ao latch DNP. Nunca
  encosta em D′ senão pelo **74HCT245** (U7, lado B = AT, lado A = D′),
  habilitado só em acesso da CPU ao topo com atributos ligados:
  `/G245 = NOT (ATTR_EN AND Y3A)`, `DIR245 = /WE` (leitura: AT→D′; escrita:
  D′→AT — mesma convenção do 245 da placa-mãe). Nesse instante o 6264 está
  desabilitado (CS2 baixo), logo não há briga; na concessão de escrita o
  buffer só habilita quando TOP assenta, já com DIR em escrita, nunca
  dirigindo D′ contra a CPU. Na leitura pode haver sobreposição de ~15 ns
  entre o 6264 soltando D′ e o buffer assumindo — corrente breve, sem
  amostragem da CPU nesse instante; ponto de conferência no osciloscópio.
- **Durante a concessão /MS com a CPU acessando a faixa baixa**, A′0–A′8 vira
  endereço da CPU e AT muda no meio do blanking; os pinos de modo seguem AT
  (mux em ATTR). Isso acontece só em blanking horizontal/vertical — a
  concessão só existe aí — e ao fim da concessão A′ volta ao DA e AT assenta
  em ~70 ns, antes ou na fronteira da primeira célula ativa. Sem efeito
  visível esperado; é o mesmo blanking em que DD também está com dado da CPU.

## 5. Equações da GAL de controle (U3, combinacional)

Entradas: `/Y1`, `/Y2`, `/Y3`, `/WE`, `/WE_D`, `A'9`, `A'10`, `ATTR_EN`,
`PG0`, `PG1`. Definições: `Y3A = NOT /Y3` (topo), `TOP = ATTR_EN AND Y3A`.

```
A11_64  = NOT (/Y1 AND /Y3)
A12_64  = NOT (/Y2 AND /Y3)
CS2_64  = NOT TOP                       ; 6264 desabilitado só no topo c/ attr
/WE64   = /WE_D OR TOP                  ; escrita no 6264 bloqueada no topo c/ attr
/CS16   = NOT ATTR_EN
/WE16   = /WE_D OR (NOT TOP)            ; 6116 só escreve em escrita da CPU no topo c/ attr
/G245   = NOT (ATTR_EN AND Y3A)         ; buffer AT<->D' só em acesso da CPU no topo c/ attr
DIR245  = /WE                           ; leitura AT->D', escrita D'->AT
A9_16   = (Y3A AND A'9)  OR ((NOT Y3A) AND PG0)
A10_16  = (Y3A AND A'10) OR ((NOT Y3A) AND PG1)
```

`/WE_D` é o /WE atrasado ~100 ns por RC + Schmitt (R5/C13 + duas portas do
74HCT14, seção 10). Motivo: na concessão de escrita no topo, o /WE cai
(~30 ns após o /MS, pelo canal do 244 da placa-mãe) **antes** de /Y3 e TOP
assentarem (~60 ns: 244 + 74139 + GAL). Sem o atraso, haveria um pulso breve
de escrita no 6264 com A11/A12 ainda em transição — podendo cair fora do
topo e corromper um byte de tela. Com o atraso, a escrita nos dois chips só
começa com endereço e seleção assentados; o pulso restante após a concessão
(dezenas a centenas de ns; medir em TP4/TP5) continua muito acima do tWP de
~50 ns dos SRAM. O DIR245 usa o /WE **sem** atraso, para a direção já estar certa quando o
buffer habilita.

Tabela-verdade dos modos (ATTR = ATTR_EN):

| Situação | CS2_64 | /WE64 | /CS16 | /WE16 | /G245/DIR | Quem entrega D′ / AT |
|---|---|---|---|---|---|---|
| Varredura, ATTR=0 | 1 | 1 | 1 | 1 | 1 | 6264 → DD; AT tri-state; modo = porta $80 |
| Varredura, ATTR=1 | 1 | 1 | 0 | 1 | 1 | 6264 → DD; 6116 → AT; modo = atributo |
| CPU lê faixa baixa | 1 | 1 | =/ATTR | 1 | 1 | 6264 → CPU |
| CPU escreve faixa baixa | 1 | /WE_D | =/ATTR | 1 | 1 | CPU → 6264; plano intacto |
| CPU lê topo, ATTR=0 | 1 | 1 | 1 | 1 | 1 | 6264 → CPU |
| CPU escreve topo, ATTR=0 | 1 | /WE_D | 1 | 1 | 1 | CPU → 6264 |
| CPU lê topo, ATTR=1 | 0 | 1 | 0 | 1 | 0 / 1 | 6116 → AT → 245 → CPU |
| CPU escreve topo, ATTR=1 | 0 | 1 | 0 | /WE_D | 0 / 0 | CPU → D′ → 245 → AT → 6116 |


## 6. Sequência mágica e GAL de estado (U4, registrada)

A GAL de estado observa escritas da CPU na janela: clock = borda de subida do
/WE (fim da escrita; o /WE só cai durante concessão de escrita, logo cada
escrita na VRAM clocka uma vez, leituras e escritas fora da janela não
clockam). Amostra endereço e dado no fim da escrita, quando ainda estão
estáveis (conferir setup no osciloscópio, TP4 contra D′/A′).

Definições: `REGION = (NOT /Y3) AND A'10 AND A'9` (endereço $9E00–$9FFF),
`P1 = D'7·D'5·D'2·D'0` (padrão de $A5), `P0 = /D'7·/D'5·/D'2·/D'0` (padrão
de $5A). Só 4 bits de dado são conferidos — com 4 escritas em sequência o
acionamento acidental é desprezível, e sobram bits do byte final para
comando e página.

Sequência (janela ligada, /BANK=0; endereço $9FFF recomendado):

| Passo | Escrita | Efeito |
|---|---|---|
| 1 | $A5 em $9FFF | estado 00→01 |
| 2 | $5A em $9FFF | estado 01→10 |
| 3 | $A5 em $9FFF | estado 10→11 |
| 4 | comando em $9FFF | executa e volta a 00 |

Byte de comando: bit6 = liga (1) / desliga (0) atributos, bit4 = PG1,
bit3 = PG0, bits 7,5,2,0 = 0 (padrão P0). Exemplos: ligar página 0 = $40,
ligar página 2 = $50, desligar = $00. A página é carregada em toda execução,
inclusive ao desligar.

Equações (S1S0 = estado, registradores com clock em /WE↑):

```
EXEC     = S1 AND S0 AND P0 AND REGION
S0.D     = P1 AND REGION
S1.D     = REGION AND ((NOT S1 AND S0 AND P0) OR (S1 AND NOT S0 AND P1))
ATTR_Q.D = (EXEC AND D'6) OR ((NOT EXEC) AND ATTR_Q)
PG1_Q.D  = (EXEC AND D'4) OR ((NOT EXEC) AND PG1_Q)
PG0_Q.D  = (EXEC AND D'3) OR ((NOT EXEC) AND PG0_Q)
```

Qualquer escrita na VRAM fora do padrão reinicia ou ressincroniza o estado
pelas próprias equações (escrita P1 na região sempre leva a S0=1). Como a
execução acontece na borda final da quarta escrita, as quatro escritas vão
para o chip selecionado **antes** da troca: o byte $9FFF do 6264 (atributos
desligados) ou a célula 511 da página 3 do 6116 (ligados) é sacrificado —
reescrever depois se for usado. Interrupção que escreva na VRAM entre os
passos quebra a sequência; fazer com interrupções desligadas ou sem escrita
de VRAM no caminho.

Saídas combinacionais de depuração de U4: REGION, P1, P0, EXEC, /ATTR_Q
(pinos 19–23, só pontos de prova).

## 7. Problema 4 — fronteira da célula: direto × latch

Período de célula ~1,8 µs (32 células/linha). Caminho direto: A′0–A′8 muda
na fronteira, 6116 de 70–100 ns entrega AT, mux 74HCT157 soma ~15 ns: pinos
de modo assentam ~85–115 ns após a fronteira (~5% da célula, ~0,4 pixel),
praticamente junto com a transição do dado DD vindo do 6264. É a mesma ordem
de atraso do A/S seguindo o DD7 no CoCo/Dragon, uso documentado do MC6847.
O risco do direto é glitch: vários bits de endereço mudam juntos e AT pode
passar por valores intermediários por dezenas de ns, fazendo A/G, INT/EXT ou
GM tremerem na fronteira. Se o MC6847 amostra os pinos de modo de forma
registrada por célula, o glitch é invisível; se reage combinacionalmente,
pode aparecer um fio de modo errado no primeiro pixel da célula. Não há dado
de bancada ainda — é o principal risco elétrico do desenho.

Latch (footprint DNP): 74HCT574 captura AT com clock derivado do DA0 (que
alterna a cada célula em todos os modos, pois são sempre 32 bytes/linha).
DA0 passa por dois atrasos RC+Schmitt (~150 ns cada, R6/C14 e R7/C15 com
portas do 74HCT14) e um XOR (74HCT86) entre os dois atrasos gera pulso cuja
borda de subida fica ~150 ns após a fronteira — AT já assentado — e largura
~150 ns. O modo muda então ~165 ns após a fronteira (~9% da célula, ~0,7
pixel), limpo de glitch mas mais tarde que o direto. Não há como capturar
antes da fronteira sem endereçar o atributo da célula seguinte (somador
DA+1), que este desenho não inclui.

Decisão: **montar direto** (R101–R108 de 0 Ω populados, U8/U10 e
R111–R118 DNP) e medir. Se houver artefato de fronteira, popular o latch e
trocar os 0 Ω — teste A/B sem redesenhar a placa. Nunca popular os dois
conjuntos de 0 Ω.

Pontos de prova para o osciloscópio: TP1 (DA0), TP2 (/HS), TP9 (AT7),
TP3 (AG_C), TP6 (CLK574, se populado), TP8 (/MS), TP4 (/WE), TP5 (/WE64).
Medir: atraso DA0→AT→AG_C, largura do /WE após a concessão, setup de
D′/A′ na borda de subida do /WE, e o primeiro pixel de células com troca de
modo (texto→bloco-6) com e sem latch.

## 8. Problema 5 — mux de modo e formato do atributo

Formato do byte de atributo (PC-6001), bit a bit para os pinos do MC6847:

| Bit | Pino MC6847 | U5/U6 (74HCT157) entrada A (porta $80) | entrada B (atributo) |
|---:|---|---|---|
| 7 | A/G (35) | AG80 (J2 mãe pino 35) | ATB7 |
| 6 | A/S (34) | AS_SRC (JP4: AS80 ou D′7) | ATB6 |
| 5 | INT/EXT (31) | IE80 (J2 mãe pino 31) | ATB5 |
| 4 | GM0 (30) | GM0_80 (J2 mãe pino 30) | ATB4 |
| 3 | GM1 (29) | GM1_80 (J2 mãe pino 29) | ATB3 |
| 2 | GM2 (27) | GM2_80 (J2 mãe pino 27) | ATB2 |
| 1 | CSS (39) | CSS80 (J2 mãe pino 39) | ATB1 |
| 0 | INV (32) | D′7 (original: INV = bit7 do dado) | ATB0 |

Seleção dos dois 74HCT157 = ATTR_EN, /G aterrado. Com atributos ligados, os
bits de modo da porta $80 são ignorados (só o /BANK continua valendo, e ele
não passa pelo interposer); o COLOR2 global das ROMs é refinado pelo CSS de
cada célula. Atributo $00 = texto interno, paleta normal, sem inverso — o
plano zerado preserva a tela de texto comum.

Todos os demais pinos do MC6847 passam direto pelo interposer (seção 10.2):
DA0–DA12, DD0–DD7, CLK (33), /HS (38), /FS (37), RP (36), Y (28), φA (11),
φB (10), CHB (9), /MS (12), VSS (1), VCC (17). Analógicos Y/φA/φB/CHB/RP:
trilha reta e curta entre pino torneado e soquete, sem tap, com terra em
volta e longe de CLK/DA. Desacoplamento junto ao soquete: 100 nF + 10 µF
entre VCC (17) e VSS (1).

## 9. Jumpers

| Jumper | Tipo | Posições | Padrão de montagem |
|---|---|---|---|
| JP1 ATTR_EN | 3 pinos: 1=+5 V, 2=ATTR_EN, 3=ATTR_Q | 1–2 ligado forçado; 2–3 AUTO; sem shunt desligado (R1 pull-down 10 kΩ) | 2–3 AUTO |
| JP2 PG0 | 3 pinos: 1=+5 V, 2=PG0, 3=PG0_Q | 1–2 bit=1; 2–3 AUTO; sem shunt bit=0 (R2 10 kΩ) | 2–3 AUTO |
| JP3 PG1 | 3 pinos: 1=+5 V, 2=PG1, 3=PG1_Q | idem JP2 (R3 10 kΩ) | 2–3 AUTO |
| JP4 A/S sem atributo | 3 pinos: 1=AS80, 2=AS_SRC, 3=D′7 | 1–2 original; 2–3 A/S pelo bit7 (mod blocos, perde inverso) | 1–2 original |

JP4 sem shunt deixa AS_SRC no pull-down R4 (10 kΩ, A/S=0, texto) — shunt é
obrigatório para o comportamento definido. LED D1 com R8 de 1 kΩ em ATTR_EN
indica atributos ligados.

## 10. Netlist completa pino a pino

Convenções: `+5V` e `GND` são planos/redes da placa; +5 V entra pelo J1
pino 26 e pelo J2 pino 17 (mesmo trilho da placa-mãe, ligados no plano da
VRAM2). Cada chip tem 100 nF entre VCC e GND junto ao encapsulamento
(C1–C10 na ordem U1–U10; C8/C10 acompanham os DNP). C11 = 10 µF junto ao J1,
C12 = 100 nF e C16 = 10 µF junto ao soquete do MC6847.

### 10.1 J1 — conector da plaquinha, 28 pinos (pinos torneados macho na VRAM2)

Pinagem da placa-mãe conforme o RELATORIO (folha n35 do manual CCE/Eltec).
Conferir gênero, passo e orientação no exemplar antes do layout.

| Pino | Sinal mãe | Destino na VRAM2 |
|---:|---|---|
| 1 | /Y0 | TP10 (não usado) |
| 2 | /Y1 | U3 pino 1 |
| 3 | A′7 | U1 pino 3, U2 pino 1 |
| 4 | A′6 | U1 pino 4, U2 pino 2 |
| 5 | A′5 | U1 pino 5, U2 pino 3 |
| 6 | A′4 | U1 pino 6, U2 pino 4 |
| 7 | A′3 | U1 pino 7, U2 pino 5 |
| 8 | A′2 | U1 pino 8, U2 pino 6 |
| 9 | A′1 | U1 pino 9, U2 pino 7 |
| 10 | A′0 | U1 pino 10, U2 pino 8 |
| 11 | D′0 | U1 pino 11, U7 pino 2, U4 pino 13 |
| 12 | D′1 | U1 pino 12, U7 pino 3 |
| 13 | D′2 | U1 I/O2, U7 pino 4, U4 pino 10 |
| 14 | GND | GND |
| 15 | D′3 | U1 I/O3, U7 pino 5, U4 pino 9 |
| 16 | D′4 | U1 I/O4, U7 pino 6, U4 pino 8 |
| 17 | D′5 | U1 I/O5, U7 pino 7, U4 pino 7 |
| 18 | D′6 | U1 I/O6, U7 pino 8, U4 pino 6 |
| 19 | D′7 | U1 I/O7, U7 pino 9, U4 pino 5, U6 pino 14, JP4 pino 3 |
| 20 | GND | GND |
| 21 | A′10 | U1 pino 21, U3 pino 7, U4 pino 3 |
| 22 | GND | GND |
| 23 | /WE | U3 pino 4, U4 pino 1, R5, TP4 |
| 24 | A′9 | U1 pino 24, U3 pino 6, U4 pino 4 |
| 25 | A′8 | U1 pino 25, U2 pino 23 |
| 26 | +5 V | +5V, C11 |
| 27 | /Y3 | U3 pino 3, U4 pino 2 |
| 28 | /Y2 | U3 pino 2 |


### 10.2 J2 — interposer do MC6847, 40 pinos

Soquete torneado de 40 pinos na face de cima (chip), 40 pinos torneados
embaixo (placa-mãe). Pino quadrado é proibido: abre o soquete original.
"Lado mãe" = pino torneado; "lado chip" = contato do soquete.

| Pino | Sinal MC6847 | Lado mãe | Lado chip |
|---:|---|---|---|
| 1 | VSS | GND | GND |
| 2 | DD6 | passagem | DD6 |
| 3 | DD0 | passagem | DD0 |
| 4 | DD1 | passagem | DD1 |
| 5 | DD2 | passagem | DD2 |
| 6 | DD3 | passagem | DD3 |
| 7 | DD4 | passagem | DD4 |
| 8 | DD5 | passagem | DD5 |
| 9 | CHB | passagem (analógico curto) | CHB |
| 10 | φB | passagem (analógico curto) | φB |
| 11 | φA | passagem (analógico curto) | φA |
| 12 | /MS | passagem + TP8 | /MS |
| 13 | DA5 | passagem | DA5 |
| 14 | DA6 | passagem | DA6 |
| 15 | DA7 | passagem | DA7 |
| 16 | DA8 | passagem | DA8 |
| 17 | VCC | +5V + C12/C16 | VCC |
| 18 | DA9 | passagem | DA9 |
| 19 | DA10 | passagem | DA10 |
| 20 | DA11 | passagem | DA11 |
| 21 | DA12 | passagem | DA12 |
| 22 | DA0 | passagem + TP1 + R6 | DA0 |
| 23 | DA1 | passagem | DA1 |
| 24 | DA2 | passagem | DA2 |
| 25 | DA3 | passagem | DA3 |
| 26 | DA4 | passagem | DA4 |
| 27 | GM2 | GM2_80 → U6 pino 5 | GM2_C ← U6 pino 7 |
| 28 | Y | passagem (analógico curto) | Y |
| 29 | GM1 | GM1_80 → U6 pino 2 | GM1_C ← U6 pino 4 |
| 30 | GM0 | GM0_80 → U5 pino 14 | GM0_C ← U5 pino 12 |
| 31 | INT/EXT | IE80 → U5 pino 11 | IE_C ← U5 pino 9 |
| 32 | INV | D′7 da mãe (só TP; não ligar ao J1) | INV_C ← U6 pino 12 |
| 33 | CLK | passagem + TP11 | CLK |
| 34 | A/S | AS80 → JP4 pino 1 | AS_C ← U5 pino 7 |
| 35 | A/G | AG80 → U5 pino 2 | AG_C ← U5 pino 4 + TP3 |
| 36 | RP | passagem (analógico curto) | RP |
| 37 | /FS | passagem + TP13 | /FS |
| 38 | /HS | passagem + TP2 | /HS |
| 39 | CSS | CSS80 → U6 pino 11 | CSS_C ← U6 pino 9 |
| 40 | DD7 | passagem | DD7 |

### 10.3 U1 — 6264, SRAM 8 KiB × 8, DIP-28 (dados)

| Pino | Função | Rede |
|---:|---|---|
| 1 | NC | — |
| 2 | A12 | A12_64 (U3 pino 15) |
| 3 | A7 | A′7 |
| 4 | A6 | A′6 |
| 5 | A5 | A′5 |
| 6 | A4 | A′4 |
| 7 | A3 | A′3 |
| 8 | A2 | A′2 |
| 9 | A1 | A′1 |
| 10 | A0 | A′0 |
| 11 | I/O0 | D′0 |
| 12 | I/O1 | D′1 |
| 13 | I/O2 | D′2 |
| 14 | GND | GND |
| 15 | I/O3 | D′3 |
| 16 | I/O4 | D′4 |
| 17 | I/O5 | D′5 |
| 18 | I/O6 | D′6 |
| 19 | I/O7 | D′7 |
| 20 | /CS1 | GND |
| 21 | A10 | A′10 |
| 22 | /OE | GND |
| 23 | A11 | A11_64 (U3 pino 14) |
| 24 | A9 | A′9 |
| 25 | A8 | A′8 |
| 26 | CS2 | CS2_64 (U3 pino 16) |
| 27 | /WE | /WE64 (U3 pino 17) + TP5 |
| 28 | VCC | +5V, C1 |

### 10.4 U2 — 6116, SRAM 2 KiB × 8, DIP-24 (atributos)

| Pino | Função | Rede |
|---:|---|---|
| 1 | A7 | A′7 |
| 2 | A6 | A′6 |
| 3 | A5 | A′5 |
| 4 | A4 | A′4 |
| 5 | A3 | A′3 |
| 6 | A2 | A′2 |
| 7 | A1 | A′1 |
| 8 | A0 | A′0 |
| 9 | I/O0 | AT0 |
| 10 | I/O1 | AT1 |
| 11 | I/O2 | AT2 |
| 12 | GND | GND |
| 13 | I/O3 | AT3 |
| 14 | I/O4 | AT4 |
| 15 | I/O5 | AT5 |
| 16 | I/O6 | AT6 |
| 17 | I/O7 | AT7 + TP9 |
| 18 | /CS | /CS16 (U3 pino 18) |
| 19 | A10 | A10_16 (U3 pino 23) |
| 20 | /OE | GND |
| 21 | /WE | /WE16 (U3 pino 19) |
| 22 | A9 | A9_16 (U3 pino 22) |
| 23 | A8 | A′8 |
| 24 | VCC | +5V, C2 |

### 10.5 U3 — GAL22V10 de controle (combinacional)

| Pino | Rede | Pino | Rede |
|---:|---|---:|---|
| 1 | /Y1 (J1-2) | 14 | A11_64 → U1-23 |
| 2 | /Y2 (J1-28) | 15 | A12_64 → U1-2 |
| 3 | /Y3 (J1-27) | 16 | CS2_64 → U1-26 |
| 4 | /WE (J1-23) | 17 | /WE64 → U1-27 |
| 5 | /WE_D (U9 pino 4) | 18 | /CS16 → U2-18 |
| 6 | A′9 (J1-24) | 19 | /WE16 → U2-21 |
| 7 | A′10 (J1-21) | 20 | /G245 → U7-19 |
| 8 | ATTR_EN (JP1-2) | 21 | DIR245 → U7-1 |
| 9 | PG0 (JP2-2) | 22 | A9_16 → U2-22 |
| 10 | PG1 (JP3-2) | 23 | A10_16 → U2-19 |
| 11 | GND | 24 | VCC (+5V, C3) |
| 12 | GND | 13 | GND |

Equações na seção 5. Programar todas as macrocélulas como combinacionais.

### 10.6 U4 — GAL22V10 de estado (registrada + depuração)

| Pino | Rede | Pino | Rede |
|---:|---|---:|---|
| 1 | CLK = /WE (J1-23) | 14 | S0 (registrado, só interno/TP) |
| 2 | /Y3 (J1-27) | 15 | S1 (registrado, só interno/TP) |
| 3 | A′10 (J1-21) | 16 | ATTR_Q → JP1 pino 3 |
| 4 | A′9 (J1-24) | 17 | PG0_Q → JP2 pino 3 |
| 5 | D′7 (J1-19) | 18 | PG1_Q → JP3 pino 3 |
| 6 | D′6 (J1-18) | 19 | REGION (combinacional, TP) |
| 7 | D′5 (J1-17) | 20 | P1 (combinacional, TP) |
| 8 | D′4 (J1-16) | 21 | P0 (combinacional, TP) |
| 9 | D′3 (J1-15) | 22 | EXEC (combinacional, TP) |
| 10 | D′2 (J1-13) | 23 | /ATTR_Q (combinacional, TP) |
| 11 | /OE = GND | 24 | VCC (+5V, C4) |
| 12 | GND | 13 | D′0 (J1-11) |

Equações na seção 6. Pinos 14–18 registrados, 19–23 combinacionais;
clock comum no pino 1, /OE comum no pino 11 aterrado.

### 10.7 U5/U6 — 74HCT157, mux de modo

U5: pino 1 S=ATTR_EN; 2 1A=AG80; 3 1B=ATB7; 4 1Y=AG_C; 5 2A=AS_SRC;
6 2B=ATB6; 7 2Y=AS_C; 8 GND; 9 3Y=IE_C; 10 3B=ATB5; 11 3A=IE80;
12 4Y=GM0_C; 13 4B=ATB4; 14 4A=GM0_80; 15 /G=GND; 16 VCC (C5).

U6: pino 1 S=ATTR_EN; 2 1A=GM1_80; 3 1B=ATB3; 4 1Y=GM1_C; 5 2A=GM2_80;
6 2B=ATB2; 7 2Y=GM2_C; 8 GND; 9 3Y=CSS_C; 10 3B=ATB1; 11 3A=CSS80;
12 4Y=INV_C; 13 4B=ATB0; 14 4A=D′7; 15 /G=GND; 16 VCC (C6).

### 10.8 U7 — 74HCT245, acesso da CPU ao plano

Pino 1 DIR=DIR245; 2 A1=D′0; 3 A2=D′1; 4 A3=D′2; 5 A4=D′3; 6 A5=D′4;
7 A6=D′5; 8 A7=D′6; 9 A8=D′7; 10 GND; 11 B8=AT7; 12 B7=AT6; 13 B6=AT5;
14 B5=AT4; 15 B4=AT3; 16 B3=AT2; 17 B2=AT1; 18 B1=AT0; 19 /G=/G245;
20 VCC (C7).

### 10.9 U8 — 74HCT574, latch de atributo (DNP)

Pino 1 /OE=GND; 2–9 D0–D7=AT0–AT7; 10 GND; 11 CLK=CLK574;
12 Q7=ATL7; 13 Q6=ATL6; 14 Q5=ATL5; 15 Q4=ATL4; 16 Q3=ATL3; 17 Q2=ATL2;
18 Q1=ATL1; 19 Q0=ATL0; 20 VCC (C8, DNP junto).

Seleção direto/latch: R101–R108 (0 Ω, AT0–AT7 → ATB0–ATB7, populados no
padrão direto) **ou** R111–R118 (0 Ω, ATL0–ATL7 → ATB0–ATB7, DNP). Nunca os
dois conjuntos.

### 10.10 U9 — 74HCT14, Schmitt (atrasos); U10 — 74HCT86, XOR (DNP)

U9: pino 1 entrada do nó /WE via R5 (1,5 kΩ) com C13 (100 pF) para GND;
pino 2 → pino 3; pino 4 = /WE_D. Pino 5 entrada do nó DA0 via R6 (2,2 kΩ)
com C14 (100 pF) para GND; pino 6 = DA0_D1 → R7 (2,2 kΩ) → pino 9 com C15
(100 pF) para GND; pino 8 = DA0_D2. Pinos 11 e 13 = GND (entradas sobrando);
pinos 10 e 12 sem ligação; pino 7 GND; pino 14 VCC (C9).

Atrasos nominais: /WE_D ~100 ns após /WE; DA0_D1 ~150 ns e DA0_D2 ~300 ns
após a borda do DA0 (tolerância de RC e limiar do Schmitt: conferir e
ajustar R6/R7 no protótipo).

U10 (DNP): pino 1 = DA0_D1; pino 2 = DA0_D2; pino 3 = CLK574 + TP6;
pinos 4, 5, 9, 10, 12, 13 = GND; pinos 6, 8, 11 sem ligação; pino 7 GND;
pino 14 VCC (C10, DNP junto).

### 10.11 Passivos, jumpers e pontos de prova

- R1/R2/R3: 10 kΩ de ATTR_EN/PG0/PG1 para GND. R4: 10 kΩ de AS_SRC para GND.
- R5: 1,5 kΩ (/WE→U9-1); C13: 100 pF (U9-1→GND). R6/R7: 2,2 kΩ; C14/C15:
  100 pF. R8: 1 kΩ em série com D1 (LED) entre ATTR_EN e GND.
- C1–C10: 100 nF por chip; C11: 10 µF no J1; C12: 100 nF e C16: 10 µF no J2.
- JP1–JP4 conforme seção 9. TP1 DA0, TP2 /HS, TP3 AG_C, TP4 /WE, TP5 /WE64,
  TP6 CLK574, TP7 ATTR_EN, TP8 /MS, TP9 AT7, TP10 /Y0, TP11 CLK do MC6847,
  TP12 GND, TP13 /FS.

## 11. GAL × discreto, BOM lógica e JEDEC

Contagem de lógica da solução adotada: **5 chips populados** (2× GAL22V10,
2× 74HCT157, 1× 74HCT245) + 74HCT14 dos atrasos = 6, mais 2 SRAM. A mesma
função em discreto pediria: 2× 157 (mux), 245, 74HCT00/32/08 (decode, WE,
CS — umas 9 portas), 3× 74HCT74 (5 flip-flops: estado 2, ATTR, página 2) e
comparadores de padrão da sequência mágica — 10 a 12 chips, com a máquina de
estados espalhada em fiação. A GAL ganha em contagem, área e correção
mudando equação sem refazer placa; perde na dependência de programação.

| Item | Qtd | Observação |
| --- | ---: | --- |
| 6264 SRAM 8 KiB DIP-28, ≤100 ns, VIH ≤2,4 V | 1 | dados |
| 6116 SRAM 2 KiB DIP-24, 70–100 ns, VIH ≤2,4 V | 1 | atributos |
| ATF22V10C-15 (ou equiv.) DIP-24 | 2 | controle + estado; conferir reset de power-up e corrente |
| 74HCT157 / 74HCT245 / 74HCT14 | 2/1/1 | HCT obrigatório (níveis LS) |
| 74HCT574 + 74HCT86 | 1+1 | DNP (latch opcional) |
| Soquete torneado 40p + 40 pinos torneados + 28 pinos torneados | 1 jogo | pino quadrado proibido |
| Jumpers, LED, R/C, 0 Ω | — |  |
| PCB | 1 | fora deste desenho |

Corrente
adicional estimada: SRAM ~60 mA, GALs até ~90 mA no pior caso (versão CZ de
baixo consumo reduz), HCT desprezível — conferir a folga da fonte do exemplar.

**JEDEC**: as equações das seções 5 e 6 são completas e estão transcritas em
`gal-controle.pld` e `gal-estado.pld` nesta pasta, em sintaxe estilo
GALasm/galette. **Não foram compiladas**: não há galette, CUPL nem galasm
instalado neste ambiente, e a fonte do galasm baixada para compilação foi
barrada pela trava de segurança de execução de código externo. Gerar o JEDEC
exige instalar uma dessas ferramentas (ou usar o software do gravador) e
conferir a sintaxe na primeira compilação. Programação: conferir se o
gravador XGecu T48 já comprado lista ATF22V10/GAL22V10 no software dele.

## 12. Riscos e conferências antes de layout/fabricação

1. **Mecânica**: distância e orientação entre o conector de 28 pinos e o
   soquete do MC6847, altura livre sob o teclado, gênero/passo dos conectores
   — medir no exemplar. A placa faz ponte entre os dois pontos; apoio
   mecânico para não forçar os pinos torneados.
2. **Fronteira da célula** (risco elétrico principal): glitch de AT nos pinos
   de modo no caminho direto; artefato de primeiro pixel. Mitigação pronta:
   latch DNP com teste A/B (seção 7).
3. **Tempos da concessão**: largura do /WE após o /MS, setup de D′/A′ na
   borda que clocka a GAL de estado, sobreposição breve no D′ ao habilitar o
   245 no topo. Medir nos TPs listados.
4. **CLK do MC6847 no exemplar**: o desenho assume ~3,58 MHz e célula de
   ~1,8 µs; a máquina é PAL-M e a frequência real deve ser medida (TP11) —
   os atrasos RC têm margem larga, mas o número entra no orçamento de tempo.
5. **GAL**: reset de power-up dos registradores, corrente e suporte do
   gravador, JEDEC ainda não gerado (seção 11).
6. **Níveis**: lógica HCT e SRAM com VIH ≤2,4 V são requisitos de compra;
   HC puro pode não reconhecer o nível alto do 74LS da placa-mãe.
7. **Software**: com atributos ligados, $9800–$9FFF deixa de ser VRAM de
   dados (software que use o topo como rascunho quebra); a sequência mágica
   sacrifica o byte $9FFF; PRINT/HOME/rolagem das ROMs precisam manter o
   plano ou o plano zerado precisa bastar (atributo $00 = texto normal).
8. **Herdado do original, sem mudança**: a RAM de 64 KiB atrás da janela não
   é desabilitada pelo /BANK — escrita na janela espelha na RAM e leitura tem
   a RAM respondendo junto. A VRAM2 não corrige nem piora isso.
9. **Fonte**: corrente adicional estimada em até ~150 mA; conferir folga e
   aquecimento no exemplar.
