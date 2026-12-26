# VRAM2 — três opções de fonte externa numa placa só (lógica/esquemático) — v3 partição 4+2+2

Preparado por Marcelo Coelho Silva.

Data: 26/12/2026. Revisão v3 sobre a v2 (código de 8 bits/256, JP8),
incorporando duas especificações de Marcelo:

1. **03:13** — "A vram terá 3 chips, um fornecerá 4kB, o segundo 2kb e
   terceiro 2kb (sendo este extensão da vram para 8kb não lido pelo
   Mc6847)."
2. **03:15** — "Sendo que os modos texto ocupam 512 B, onde ficaria
   (qual chip) melhor para leitura pelo vdp, a rom de caracteres e onde
   a tabela de atributos?" — análise das alocações (a)/(b)/(c) na
   seção 2; **adotada a (b): fonte no segundo chip, atributo na
   extensão**.

Esta pasta (`logica-v3/`) é a cópia revisada; `logica-v2/`, `logica/` e
as frentes de layout não foram tocadas. Só lógica/esquemático: netlist
executável em `circuit_3op.py`, GALs em `gal-*.pld/.jed`, prova em
`sim_3op.py`/`SIMULACAO.txt`, população em `BOM-LOGICA.csv`. Nada
comprado, fabricado ou publicado.

**Resumo da v3:** três chips de VRAM sempre populados — U1 fornece
4 KiB de tela ($8000–$8FFF), U2 2 KiB de tela ($9000–$97FF), somando os
6 KiB lidos pelo MC6847; U12 2 KiB de extensão ($9800–$9FFF), não lido
pelo MC6847, com a tabela de atributos. A fonte externa mora no U2
($9000–$97FF, livre em modo texto), lida **em paralelo** com o código
(U1) e o atributo (U12): acabam as duas fases da dividida, o 256×6, o
MAP e o TOP_EN. População única nos quatro modos; **160 componentes,
210 redes, 837 pinos** (v2: 174/237/907 — delta na seção 10, a favor do
fechamento em 2 camadas).

## 0. Conformidade ponto a ponto

| Especificação | v3 |
|---|---|
| 3 chips de VRAM | U1 + U2 + U12, sempre populados (sem DNP de opção) |
| Um fornece 4 kB | U1: 6264 DIP-28 usando metade (A12=GND), fornece 4 KiB em $8000–$8FFF, cobre /Y0+/Y1 (seção 3) |
| Segundo 2 kB | U2: 6116, tela $9000–$97FF (/Y2); em modo texto guarda a fonte externa |
| Terceiro 2 kB, extensão até 8 kB, não lido pelo MC6847 | U12: 6116, $9800–$9FFF (/Y3); o MC6847 lê no máximo 6 KiB ($8000–$97FF), /Y3 nunca ativa na varredura; guarda a tabela de atributos |
| Decodificação /Y0–/Y3 da mãe | U1 = /Y0+/Y1 (CS2_64 = /Y2·/Y3 inativos), U2 = /Y2, U12 = /Y3 — sem reconstruir A12 |
| Texto ocupa 512 B: onde fonte, onde atributo | Fonte no U2, atributo no U12 (alocação (b), seção 2) |
| Código 8 bits/256 (v2) | Mantido: JP8 shunt = 256×8, sem shunt = 128×12, agora **em todos os modos** (256×6 extinto) |

Correção declarada ao enunciado da tarefa: o I/O do chip de tela U2
fica no barramento **D′** (rede `Dp`, via 245 U21), não direto em
`DDm`. É D′ o barramento da VRAM (CPU escreve/lê por ele na concessão
/MS; a mãe entrega D′ aos pinos DD do MC6847, rede `DDm` na placa).
Ligar o U2 direto em `DDm` dependeria da ligação da mãe para a CPU
alcançar $9000–$97FF e poria o chip de tela no nó de entrada do mux DD.
Com o 245, fora de /Y2 o U2 lê a fonte isolado em `FIO`→`FONT`, sem
tocar D′ — é o isolamento que permite os três bytes em paralelo.

## 1. Arquitetura

```
J1 (28p)                         VRAM2 v3                       J2/J2S (40p)
A'0-A'10 ─┬─► U1 6264 metade 4KiB tela $8000-$8FFF ─► Dp0-7 (codigo)
          ├─► U13-U15 157 mux endereco U2 ─► UA0-10 ─► U2 6116 2KiB
          │     A=Ap0-10 (tela/CPU)  B=FA0-10 (fonte)   tela/fonte $9000-$97FF
          │     S=FONT_ADDR_U2                            │ FIO0-7
          │                                               ├─0R R211-218─► FONT0-7
          │                                               └─U21 245 (/G=/Y2)─► Dp
          ├─► U12 6116 extensao atributo $9800-$9FFF ─► AT0-7 ─► U8 574 latch ─► ATB
          │     endereco Ap0-8 + A9_NF/A10_NF direto       └─U7 245 (/G=/Y3)─► Dp
/Y1-/Y3 ──┼─► U3 GAL A ─► A11_64, CS2_64, /WE64, /CS_U2, /WE_U2, DIR245,
/WE, D' ──┤        ▲        /CS_U12, /WE_U12
          │   U22 GAL B ─► FONT_SEL, FONT_ADDR_U2, U12_EN, A9_NF/A10_NF, ATTR_EFF
          │        ▲ MODE/ATTR_EN/FONT_EN/FONT_SEL_RAW//Y2//Y3/PG/A'9/A'10
          ├─► U4 GAL estado (sequencia magica: ATTR/PG/FONT; MAP_Q ignorado)
          ├─► U30 157 mux FA7-10 (S=FMT8/JP8): 128x12=LIN0-3, 256=D'7/LIN0-2
          ├─► U11 161 contador de linha ─► LIN0-3
          ├─► U16/U17 157 mux DD: A=DDm B=FONT S=FONT_SEL /G=nG_DD ─► DDc (chip)
          └─► U5/U6 157 mux de modo (S=ATTR_EFF): porta $80 x ATB ─► MC6847
Captura: DA0 ─RC/Schmitt─► CLK574 (~150 ns) + captura pos-/MS (sem fases)
```

Três bytes simultâneos por célula de texto com fonte externa: **código**
do U1 em D′, **atributo** do U12 em AT (latched em ATB), **linha da
fonte** do U2 em FONT. Nenhum chip lê dois bytes na mesma célula — é
exatamente o que a partição 4+2+2 permite e a v2 (6264+6116) não
permitia sem fases ou sem o terceiro chip opcional.

Redes que somem da v2: `A12_64`, `TOP_EN`, `MAP` (como decode),
`U2_EN/U2_CPU/U12_CPU`, `VA0-10`, `PHASE_EFF/FONT_PHASE/ATTR_PHASE`,
`BLANK_RAW/M10/LIN21/T6/nMODE0`, `nG245/nG245B` (/G dos 245 vira fio
/Y2 e /Y3). Redes novas: `nCS_U2/nWE_U2/nCS_U12/nWE_U12`,
`FONT_SEL_RAW` (FONT_SEL efetivo sai da GAL B, com máscara /Y2).

## 2. Onde moram fonte e atributo — alocações (a), (b), (c)

Fatos que mandam: texto = 512 B ($8000–$81FF, dentro do U1); a fonte só
é lida em célula alfanumérica externa (texto), nunca em gráfico; o
atributo também é lido em modo gráfico, com a tela ocupando até 6 KiB
(plano de 512 B repetido a cada 512 bytes da varredura — faixas de
8 px), ou seja, atributo não pode morar em área que a tela gráfica
ocupa.

| | (a) fonte+atributo na extensão | (b) atributo na extensão, fonte na área livre da tela | (c) fonte na extensão, atributo na área livre da tela |
|---|---|---|---|
| Divisão dos 2 KiB da extensão | atributo 512 + fonte 1.536 (dividida) ou um-ou-outro | atributo 2.048 (4 planos × 512) | fonte 2.048 |
| Leitura na célula | **duas fases** (atributo, depois fonte, mesmo chip) | **paralela** (U1 código, U12 atributo, U2 fonte) | paralela no texto |
| Fonte | 256×6 ou 128×12 (1.536 B) | **256×8 ou 128×12 (2.048 B, chip U2 inteiro)** | 256×8 ou 128×12 |
| Atributo gráfico (tela 6 KiB) | sim, 1 plano | **sim, 4 planos** | **não**: atributo no U2 briga com o byte de tela em $9000–$97FF (terço inferior gráfico sem atributo) e no U1 briga com o código; exigiria cópia/modo |
| Fonte após tela gráfica >4 KiB | preservada | **sobrescrita** (ver abaixo), recarregar | preservada |
| DDc válido (nominal) | ~340–370 ns (fases) | **~200–230 ns** | ~200–230 ns no texto |
| CPU carrega | topo compartilhado (MAP/TOP_EN) | fonte = RAM comum $9000–$97FF; atributo = RAM comum $9800–$9FFF | idem (b) |
| Hardware | mux de endereço da extensão + fase | mux de endereço do U2; sem fase | mux do atributo + conflito gráfico |

**Adotada: (b).** A fonte é o único dos três bytes que só existe no
texto — logo é ela que pode morar na área livre do texto sem perder
nada; o atributo, que precisa existir também no gráfico de 6 KiB, fica
na extensão, sempre disponível. Ganha-se: leitura paralela sem fases
(sem PHASE_EFF, sem mux de fase, sem depender do atraso RC para trocar
de endereço no meio da célula), fonte cheia 256×8 em todos os modos
(256×6 extinto), 4 planos de atributo sempre, carregamento pela CPU
como RAM comum nas duas áreas, e −14 componentes/−27 redes sobre a v2.

**Onde exatamente a fonte mora em (b): $9000–$97FF, o U2 inteiro.**
Não é escolha livre: fonte paralela precisa de um chip que não esteja
entregando o código — o código do texto está no U1, sobra o U2. Área
livre do U1 ($8200–$8FFF) não serve: mesmo chip do código (conflito) e
base $8200 pediria somador de offset. Em $9000 o offset da fonte é o
próprio FA (linha×256+código8 ou linha×128+código7), sem somador.
Endereçamento: mux U13–U15, A = A′0–A′10 (tela/CPU), B = FA0–FA10
(fonte), seleção FONT_ADDR_U2 estática durante a varredura de texto
(seção 4). I/O em FIO: FONT pelos 0 Ω R211–R218; D′ pelo 245 U21 só em
/Y2 (tela gráfica ou CPU), isolado durante a leitura da fonte.

**O que a CPU vê na janela (sempre, sem MAP/TOP_EN):** $8000–$8FFF tela
U1, $9000–$97FF tela/fonte U2, $9800–$9FFF extensão/atributo U12 — 8 KiB
de RAM legível/gravável sob a concessão /MS, dos quais o MC6847 lê os
6 KiB de tela. Carregar a fonte é escrever $9000–$97FF; carregar o
atributo é escrever $9800–$9FFF (plano = bits A′10/A′9 do endereço).

**Conflito declarado de (b):** programa que usa tela gráfica além de
4 KiB (CG6/RG6 de 6 KiB, ou qualquer modo com DA além de $8FFF)
sobrescreve a fonte com dados de tela — ao voltar ao texto com fonte
externa, **recarregar a fonte** (2 KiB, uma vez). Telas até 4 KiB e o
texto de 512 B não tocam o U2. Simetricamente, célula alfanumérica
externa com código em $9000–$97FF (fora do texto normal) não tem fonte
externa: código e fonte estariam no mesmo chip; o hardware mascara
FONT_SEL em /Y2 (DDc cai para DDm, o byte de código) em vez de entregar
lixo. Fonte externa é recurso das células de código no U1
($8000–$8FFF; o texto usa $8000–$81FF, folga de 3,5 KiB).

## 3. O chip de 4 KiB: 6264 metade (concreto) e o 6232

**Tipo concreto adotado: 6264 (8K×8) em soquete DIP-28, usando metade**
— A12 (pino 2) fixo em GND, A11 reconstruído de /Y1//Y3 pela GAL A,
CS2_64 seleciona só em /Y0+/Y1. Fornece exatamente 4 KiB endereçáveis
($8000–$8FFF); a outra metade é inacessível. Mantém o soquete DIP-28
da v2, sem mudar footprint.

Por que não um 6232 4K×8: **não há SRAM 4K×8 DIP-28 padrão** na família
SRAM DIP-28: “HM6232” aparece como módulo híbrido Hitachi de 11 pinos
(SIP), sem pinagem DIP-28 garantida. Alternativa quantificada sem trocar a
especificação: o 6264-metade usa o mesmo chip da v2 e fornece os 4 KiB
pedidos; um 4K×8 “de verdade”, se existisse em DIP-28, não economizaria
área (mesmo soquete).

Fontes da busca (26/12/2026):

## 4. Enables, modos e reconciliação das opções

```
FONT_EFF     = FONT_EN AND (MODE0 OR MODE1)       ; modo 00 ignora fonte
ATTR_EFF     = ATTR_EN AND NOT (modo01 AND FONT_EN) ; opção 1: fonte vence
FONT_ADDR_U2 = FONT_EFF AND NOT /Y2 AND NOT /Y3   ; U2 endereca a fonte
FONT_SEL     = FONT_SEL_RAW AND NOT /Y2           ; mascara celula em /Y2
U12_EN       = ATTR_EFF OR /Y3                    ; varredura ou CPU no topo
```

FONT_ADDR_U2 não depende da célula: com a fonte ligada e a varredura
fora de /Y2//Y3, o U2 já endereça FA continuamente — o byte de pontos
assenta junto com o código, e quem decide por célula é só o mux DD
(FONT_SEL). Em /Y2 (tela gráfica/CPU no U2) e /Y3 (CPU no topo) o U2
volta ao endereço A′/deseleciona: prioridade da tela e da CPU no chip.

**População única** — os três chips e toda a lógica sempre populados
(29 chips U; único DNP é o preset alternativo R305–R308). Some a matriz
população×modo da v2 e os conjuntos de 0 Ω exclusivos (R201–R208
eliminados; FONT = FIO sempre, R211–R218). A "opção 3" vira a
arquitetura base; as opções 1/2 seguem como **configuração por jumper**
(JP5/JP6), com a divisão física da opção 2 extinta:

| MODE1 MODE0 (JP6/JP5) | Modo v3 | Atributo (U12) | Fonte (U2) | Mistura por célula |
|---|---|---|---|---|
| 0 0 | base | 4 planos de 512 B | — (FONT_EN ignorado) | — |
| 0 1 | 1 um-ou-outro (semântica mantida) | 4 planos, **desligado se fonte ligada** | 256×8 ou 128×12 (JP8) | não, global pela porta $80 |
| 1 0 | 2 plano único (dividida física extinta) | 1 plano, $9E00–$9FFF | **256×8 cheia** ou 128×12 (não mais 256×6) | sim, pelo atributo |
| 1 1 | 3 completo | 4 planos de 512 B | 256×8 ou 128×12 (JP8) | sim, pelo atributo |

JP7 FONT_EN e JP8 FMT8 inalterados (JP8: shunt = 256×8, sem shunt =
128×12, todos os modos; branco nas linhas 8–11 do 256 pelo /G do mux
DD, como na v2). JP1–JP4 inalterados. **MAP extinto:** o bit 2 do byte
de comando da sequência mágica segue aceito (GAL de estado inalterada)
e é ignorado — não há alvo a mapear, o topo é sempre a extensão e a
fonte é RAM comum em $9000. Exemplos de comando: atributo+fonte = $42;
desligar tudo = $00. Byte $9FFF sacrificado a cada sequência: célula
511 do plano 3 do atributo — reescrever depois, como antes.

Diferença de comportamento declarada vs v2: com tudo desligado, a CPU
vê $9800–$9FFF como RAM da extensão (na v2 via o topo do 6264). Como o
MC6847 lê no máximo 6 KiB, nenhum modo de tela perde área; software
que usava o topo como VRAM de dados continua com 2 KiB de RAM ali, só
não exibidos.

## 5. GALs (A e B regeneradas; estado inalterada)

GAL A (U3, 8 saídas usadas + 2 reserva sempre 0): A11_64, CS2_64,
/WE64, /CS_U2, /WE_U2, DIR245, /CS_U12, /WE_U12 — decodificação da
partição a partir de /Y1–/Y3, /WE, /WE_D, FONT_ADDR_U2 e U12_EN. /G dos
245 fora da GAL: fios diretos /Y2 (U21) e /Y3 (U7). Escrita: U1 só em
/Y0+/Y1, U2 só em /Y2, U12 só em /Y3, sempre pelo /WE_D atrasado;
leitura da fonte nunca escreve (WE_U2 bloqueado fora de /Y2). /OE das
três SRAM = /WE, como na v2 (sem briga na janela do /WE_D).

GAL B (U22, 6 saídas + 4 reserva): FONT_SEL (máscara /Y2),
FONT_ADDR_U2, U12_EN, A9_NF/A10_NF (endereço alto do atributo: CPU no
topo = A′9/A′10; modo 10 com atributo = 1/1; demais = PG0/PG1),
ATTR_EFF. Equações só em entradas primárias, máx. 4 termos por
macrocélula. GAL de estado (U4) idêntica à v2 (sequência mágica
$A5,$5A,$A5,comando em $9E00–$9FFF; MAP_Q gerado e ignorado).

## 6. Latch, captura e temporização (sem fases)

U8 74HCT574 sempre populado, D=AT, Q=ATB, captura ~150 ns após a
fronteira da célula (cadeia DA0_D150/DA0_D240 da v2) e recaptura
pós-/MS na primeira célula. Sem troca de endereço no meio da célula:
o endereço do atributo (A′0–A′8+PG) e o da fonte (FA) são estáveis a
célula inteira; FONT_PHASE/PHASE_EFF e os gates de fase somem (U10/U28
ganham gates reserva).

Orçamento nominal (célula ≈ 1,8 µs): código em D′ ~85 ns (U1); atributo
AT válido ~85–115 ns (endereço direto, sem mux: A′ + 6116), capturado a
~150 ns, pinos de modo assentam ~185 ns; fonte FONT válido ~185–215 ns
(código 85 + mux de endereço 15 + 6116 70–100; FA7 pelo U30 soma ~15 ns
no formato 256); DDc válido **~200–230 ns** com atributo+fonte, contra
~340–370 ns da dividida em duas fases — ganho de ~130–150 ns e, mais
importante, sem depender do instante da troca de fase. No modo 01
(fonte global, sem atributo) FONT_SEL é estático e DDc assenta no
caminho da fonte, ~200 ns. Branco (linhas 8–11 do 256×8) e INV_NF
como na v2: DDc=0 pelo /G do mux DD só na célula de fonte;
INV = ATB0 com atributo, INV_NF sem atributo (0 na célula de fonte
256, D′7 nos demais casos — compatibilidade original com fonte
desligada ou formato 128×12).

Contador de linha U11 inalterado (preset 0000 padrão; centralização
1110 opcional para placa dedicada ao 256×8, agora válida em todos os
modos; preset 1101 da dividida 256×6 extinto com ela).

## 7. Mapa da CPU

| Faixa | Chip | Varredura | CPU |
|---|---|---|---|
| $8000–$8FFF | U1 6264 metade (4 KiB) | tela (texto 512 B em $8000–$81FF) | RAM comum |
| $9000–$97FF | U2 6116 (2 KiB) | tela gráfica além de 4 KiB; fonte externa em modo texto | RAM comum (carregar fonte aqui) |
| $9800–$9FFF | U12 6116 extensão (2 KiB) | nunca lido pelo MC6847; atributo lido pela lógica (A′0–A′8+plano) | RAM comum (carregar atributo; plano = A′10/A′9) |

Endereço dentro da fonte: 256×8 = $9000 + linha×256 + código8;
128×12 = $9000 + linha×128 + código7 (sobra $9600–$97FF livre como RAM
da CPU em modo texto). Formato é do JP8, não de software; trocar o
jumper exige recarregar a fonte.

## 8. Verificação

- **JEDEC** (`VERIFICACAO-JEDEC.md`): GAL A e B regeneradas com a
  ferramenta do projeto e verificadas por enumeração exaustiva —
  U3: 4.096 casos, U22: 4.096, U4 (inalterada): 65.536, **0
  divergências**, checksums de fusíveis **C85D0 / C9E4E / C91F3**.
- **Simulação** (`sim_3op.py` → `SIMULACAO.txt`): **93.368 casos, 0
  falhas** — GAL B × especificação (2.048 + A9/A10 1.472), GAL A ×
  especificação (128), sistema modos×enables×região×ação×formato
  (3.072; drivers únicos em D′/AT/FIO/FONT, alvo único por região,
  partição, paralelo código+atributo+fonte), atributo gráfico cíclico
  DA 0–6143 (6.144), fonte no U2 (2.048), FONT_SEL com máscara /Y2
  (4.096), FA exaustivo (8.192; coberturas 256×8=2.048 e
  128×12=1.536 exatas), célula FONT_SEL/branco/INV (65.536), sequência
  mágica (257), contador de linha e netlist (160 componentes, 210
  redes).

## 9. Riscos e o que só o osciloscópio confirma

Herdados da v2, sem mudança: amostragem de DD pelo MC6847 (agora com
~130–150 ns a mais de folga), fase RP×/HS do contador, primeira célula
pós-/MS, atrasos RC reais, glitch de modo na fronteira, reset de
power-up e corrente das 3 GALs, suporte ATF22V10 no gravador, mecânica
do interposer, folga da fonte. Novos/declarados da v3: (i) fonte
sobrescrita por tela gráfica >4 KiB — comportamento de software,
recarregar ao voltar ao texto; (ii) célula alfa-externa com código em
/Y2 cai para o byte de código (máscara FONT_SEL) — conferir no
protótipo que não há glitch de DDc na fronteira /Y1→/Y2 em tela mista;
(iii) 6264 com A12 aterrado: especificar VIH ≤ 2,4 V e 70–100 ns como
antes; metade não usada não consome nada além do standby do chip.

## 10. Delta de componentes/redes/pinos vs v2 (impacto no layout)

| | v2 | v3 | Delta |
|---|---:|---:|---:|
| Componentes no netlist | 174 | **160** | **−14** |
| Redes | 237 | **210** | **−27** |
| Pinos declarados | 907 | **837** | **−70** |
| Chips U populados | 27 (base/1/2) ou 32 (opção 3) | **29 sempre** | população única |
| SRAM | 6264 + 6116 (+6116 DNP) | 6264 metade + 6116 + 6116 | 3 sempre |

Saem: U18–U20 (mux de endereço do antigo U12-fonte, 3× SOIC-16),
C28–C30 (desacoplamento deles), R201–R208 (0 Ω FONT=AT). Entram como
sempre populados: U12 (soquete DIP-24), U21 (SOIC-20), R211–R218 — que
na população opção 3 da v2 já existiam; contra ela, a v3 é −3 SOIC,
−3 capacitores, −8 resistores e −27 redes (VA0–10, fases, TOP/MAP,
enables antigos), com os /G dos 245 virando fios /Y2//Y3. Para o
fechamento em 2 camadas é alívio líquido de densidade e de cruzamentos
(o mux de endereço restante, U13–U15, fica entre A′/FA e o U2; o U12
endereça direto de A′). Nada aplicado às frentes de layout em curso —
este delta é a lista para o executor incorporar.

Fabricação, compra e layout seguem só com aprovação expressa e as
conferências no exemplar.
