# VRAM2 — manual de montagem e uso (TXH + MCS + RHy + CHy, mapa glifos/atributos no U12, 2 chips, sem jumpers)


## Revisão de 31/12/2026 — TXH, MCS, RHy, CHy, mapa novo, 2 chips (vigente)

GR8, HGR8 e MCS8, da revisão de 28/12/2026, estão extintos — só
como histórico datado. Vale a codificação desta seção.

Preparado por Marcelo Coelho Silva.

Onde este manual abaixo (revisão de 26/12/2026) conflitar com esta
seção, vale esta seção. A revisão anterior está preservada em
`historico/pre-txh-2026-12-28/`. Nada fabricado ou comprado;
fabricação só com aprovação expressa e conferências no exemplar.

**Mapa.** U1 6264: 6 KiB de tela `$8000–$97FF` (lida pelo MC6847).
U12 6116: glifos 128 caracteres × 12 linhas em `$9800–$9DFF`
(1.536 B, ordem linha×128+código7) e tabela de atributos, um plano
só, em `$9E00–$9FFF` (512 B, um byte por célula). Não há mais U2 nem
245 U21; não há formato 256×8 nem quatro planos. Carregar glifos e
atributos escrevendo em /Y3 nos endereços acima.

**TXH.** No modo texto SG4 da COL32 (A/G=0, A/S=1, INT/EXT=0),
codificação `%010xxx1x` — 66, ou 67 com /BANK=1:

| COL32 | TXH | Comportamento |
|---|---|---|
| SG4, CSS=0 | desligado | SG4 comum |
| SG4, CSS=1 | **ligado** | modo e INV célula a célula do atributo |
| demais modos, qualquer CSS | desligado | comportamento anterior |

Byte de atributo: bit7=A/G, 6=A/S, 5=INT/EXT, 4=GM0, 3=GM1, 2=GM2,
1=CSS, 0=INV. No TXH o bit 7 do caractere não comanda o inverso
(quem manda é o bit 0 do atributo). TXH ignora o flip-flop
`ATTR_Q` e o bit de atributo do comando mágico; com a fonte ligada
(flip-flop `FONT_Q`, pelo comando mágico),
célula alfa-externa do atributo (bits 7/6/5 = 0/0/1) usa o glifo
externo, em fases com o atributo. Sair do SG4 ou limpar CSS desliga
o TXH na hora, sem estado residual. Programa antigo em SG4 deve
limpar CSS para o SG4 comum.

**Sem jumpers.** A seleção é só pela porta COL32 e pela TA, com
flip-flop onde é preciso guardar estado: atributo e fonte pelos
flip-flops `ATTR_Q`/`FONT_Q` da GAL de estado (comando mágico, bits
`$40` e `$02`; bits de plano/MAP aceitos e ignorados) e A/S por
AS80 direto fora do atributo. JP1–JP8 não existem mais nesta
revisão — nada para shuntar na montagem. Perde-se o forçado ligado
de bancada e o A/S pelo bit 7 sem atributo.

**Híbridos gráficos MCS, RHy e CHy.** Em modo gráfico (A/G=1), bits
6–5 da COL32: `00` gráficos normais (`%100xxxxx`, GM e CSS da COL32),
`01` **MCS** (`%101xxxxx`), `10` **RHy** (`%110xxxxx`:
RH1/RH2/RH3/RH6), `11` **CHy** (`%111xxxxx`: CH1/CH2/CH3/CH6), CHy e
RHy numerados na mesma sequência dos CG e RG. Nos RHy/CHy o GM vem da
COL32 (o do RG/CG correspondente) e a paleta (CSS) vem de um bit da
TABG: um bit por byte lido da VRAM de tela, cada byte da TABG para 8
bytes lidos (bit = índice do byte & 7, LSB primeiro; tamanho = bytes
de tela ÷ 8 — CH1/RH1 128 B, CH2 256 B, RH2 192 B, CH3/RH3 384 B,
CH6/RH6 768 B, a partir de `$9800`). No MCS, dois bits da TABG por
byte lido (cada byte da TABG para 4 bytes lidos, pares `[1:0]` a
`[7:6]`): o 1º bit escolhe CG6/RG6 e o 2º a paleta — `00` CG6
paleta 1, `01` CG6 paleta 2, `10` RG6 paleta 1, `11` RG6 paleta 2;
GM forçado `110` (CG6) ou `111` (RG6), GM/CSS da COL32 ignorados;
TABG de 1.536 B `$9800–$9DFF` na tela de 6 KiB. A TABG sobrescreve a
tabela de glifos por desenho — voltar ao texto externo/TXH exige
recompor a fonte. Atributos `$9E00–$9FFF` ficam intactos.

**GALs.** Lógica otimizada de 31/12/2026: gravar os `.jed` de
`hardware/fonte-3opcoes/logica-v3/` — A (U3, ATF22V10C-10) checksum
C9701, B (U22, ATF22V10C-7) C9D7C, estado (U4, ATF22V10C-10) C7321.
População única: 121 componentes (117 populados; DNP só o preset
alternativo R305–R308), 27 chips U, nenhum jumper. Montagem híbrida: SMT do fabricante no que
montar bem/barato e o restante em casa, encapsulamentos
soldáveis/inspecionáveis à mão.

---

Data: 26/12/2026. Referências reais da lógica v3
(`hardware/fonte-3opcoes/logica-v3/`, BOM em `BOM-LOGICA.csv`).

> **Estado: não fabricar ainda.** A lógica v3 está fechada e simulada
> (93.368 casos, 0 falhas). O layout em 2 camadas não fechou (170
> unconnected) e o PCB passou a **4 camadas** por decisão de Marcelo
> (26/12/2026, 07:07), mesmo contorno em L 108×109 mm e mesma
> altura, e fechou: layout v3 em **4 camadas fechado: DRC elétrico zero item a item** (clearance, hole_clearance, unconnected, solder_mask_bridge, copper_edge_clearance, track_dangling, via_dangling, via_diameter, annular_width, hole_near_hole e shorting_items — todos 0), netlist 837 pinos/0 divergências, 5.326 trilhas (F.Cu 1.444/In2.Cu 1.899/B.Cu 1.983) e 716 vias (228 GND); não elétricos declarados: silk_overlap 175, silk_over_copper 55, courtyards_overlap 95, lib_footprint_issues 160. Gerbers de 4 camadas gerados (`gerbers/`: F_Cu, In1_Cu, In2_Cu, B_Cu, máscaras, serigrafias, Edge_Cuts, furação e job), BOM (`bom-3op.csv`, 79 linhas, qty 160, mais `bom-base/opcao1/opcao2/opcao3.csv`) e pick-and-place (`pick-place-3op.csv` 160; topo 87, baixo 73), com renders SVG/PNG e `vram2-3op.pdf`, em `hardware/fonte-3opcoes/layout-4camadas/`. Este manual descreve a montagem
> e o uso da placa como projetada; fabricação e compra só com
> aprovação expressa, depois das conferências no exemplar (§9) e da
> conferência da via do R412-2/drill 0,15 mm com o fabricante. Não
> fabricar a partir dos layouts em 2 camadas
> (`layout-2camadas-longa/` e `layout-final/`), que são histórico não
> fechado.

A placa é uma só e a **população é única**: os três chips de VRAM e
toda a lógica são sempre populados. O que muda entre as opções é só
jumpers (JP5/JP6):

- **Base (00)** — só atributos (4 planos), sem fonte externa.
- **Opção 1 — um-ou-outro (01)**: atributo de 4 planos **ou** fonte,
  nunca os dois; ligar a fonte desliga o atributo.
- **Opção 2 — plano único (10)**: atributo de 1 plano ($9E00–$9FFF) +
  fonte cheia ao mesmo tempo, mistura interno/externo célula a célula.
  (A dividida física da v2 está extinta: a fonte não divide mais chip
  com o atributo.)
- **Opção 3 — completo (11)**: 4 planos de atributo + fonte, mistura
  por célula. É a arquitetura base da v3.

Em todos os modos, ao ligar a máquina nasce como a original:
registradores da sequência mágica em 0, atributo e fonte desligados.
A CPU vê sempre 8 KiB de RAM em $8000–$9FFF sob a concessão /MS; o
MC6847 lê os 6 KiB de tela ($8000–$97FF).

## 1. Partição 4+2+2 e onde moram fonte e atributo

| Chip | Fornece | Faixa | Varredura do MC6847 |
|---|---|---|---|
| U1 6264 DIP-28, metade (A12=GND) | 4 KiB de tela | $8000–$8FFF (/Y0+/Y1) | lê (texto de 512 B em $8000–$81FF) |
| U2 6116 2 KiB | 2 KiB de tela / fonte | $9000–$97FF (/Y2) | lê como tela gráfica; em modo texto guarda a **fonte externa** |
| U12 6116 2 KiB | 2 KiB de extensão | $9800–$9FFF (/Y3) | **não lê**; guarda a **tabela de atributos** (4 planos × 512 B) |

Não há SRAM 4K×8 DIP-28 padrão (6232 é raro/caro, sem DIP-28
garantido): o chip de 4 KiB concreto é o 6264 usando metade, no mesmo
soquete DIP-28. Código (U1), atributo (U12) e linha da fonte (U2) são
lidos em paralelo, sem fases. O atributo também vale em modo gráfico
com tela de até 6 KiB (plano de 512 B repetido a cada 512 bytes da
varredura).

**Onde carregar, sempre como RAM comum, sem mapa:**

- **Fonte externa: escrever em $9000–$97FF** (36864–38911), o U2
  inteiro. Formato pelo JP8 (§7).
- **Atributo: escrever em $9800–$9FFF** (38912–40959), o U12 inteiro.
  Plano 0 = $9800–$99FF, plano 1 = $9A00–$9BFF, plano 2 =
  $9C00–$9DFF, plano 3 = $9E00–$9FFF. No modo 10 (plano único) só vale
  o plano de $9E00–$9FFF.

**Recarga após gráfico:** programa que usa tela gráfica além de 4 KiB
(qualquer modo com varredura além de $8FFF) sobrescreve a fonte no U2
com dados de tela — ao voltar ao texto com fonte externa, **recarregar
a fonte** (2 KiB, uma vez). Telas até 4 KiB e o texto de 512 B não
tocam o U2. Simetricamente, célula alfa-externa com código em
$9000–$97FF (/Y2, fora do texto normal) não tem fonte externa: cai
para o byte de código. Fonte externa é recurso das células de código
em $8000–$8FFF (o texto usa $8000–$81FF).

## 2. O que cada modo entrega

| | Base (00) | 1 um-ou-outro (01) | 2 plano único (10) | 3 completo (11) |
|---|---|---|---|---|
| Chips populados | 29 | 29 | 29 | 29 |
| Planos de atributo | 4 × 512 B | 4 × 512 B, só com a fonte desligada | 1 × 512 B ($9E00–$9FFF) | 4 × 512 B |
| Fonte (JP8 shunt / sem shunt) | — | 256×8 / 128×12 | 256×8 / 128×12 | 256×8 / 128×12 |
| Atributo + fonte juntos | — | não | sim | sim |
| Mistura interno/externo | — | não, global pela porta $80 | sim, pelo atributo | sim, pelo atributo |
| Inverso no formato 256 | — | sem inverso por célula (glifo invertido é outro código) | pelo atributo | pelo atributo |

256×12 = 3.072 B não cabe em nenhum 6116 desta placa. O 256×6 da
dividida da v2 está extinto: na v3 o formato 256 é 256×8 em todos os
modos.

## 3. População única

### 3.1 Chips (sempre populados)

| Ref | Chip |
|---|---|
| U1 | 6264 SRAM, metade = 4 KiB de tela (A12=GND), soquete DIP-28 |
| U2 | 6116 SRAM 2 KiB tela/fonte, soquete DIP-24 |
| U12 | 6116 SRAM 2 KiB extensão/atributo, soquete DIP-24 |
| U3 | ATF22V10C GAL controle A, soquete DIP-24 estreito |
| U22 | ATF22V10C GAL controle B, soquete DIP-24 estreito |
| U4 | ATF22V10C GAL estado, soquete DIP-24 estreito |
| U5, U6 | 74HCT157 mux de modo SOIC-16 |
| U16, U17 | 74HCT157 mux DD SOIC-16 |
| U13–U15 | 74HCT157 mux de endereço do U2 SOIC-16 |
| U30 | 74HCT157 mux de formato FA7–FA10 SOIC-16 |
| U7 | 74HCT245 acesso CPU ao U12 (atributo) SOIC-20 |
| U21 | 74HCT245 tela/CPU ao U2 SOIC-20 |
| U8 | 74HCT574 latch de atributo SOIC-20, sempre populado |
| U11 | 74HCT161 contador de linha SOIC-16 |
| U9, U23 | 74HCT14 Schmitt (atrasos) SOIC-14 |
| U10, U28 | 74HCT86 XOR SOIC-14 |
| U24 | 74HCT32 OR SOIC-14 |
| U25, U32 | 74HCT00 NAND SOIC-14 |
| U26, U27, U29, U31 | 74HCT08 AND SOIC-14 |
| J1 | pinos torneados 2×14 (conector da plaquinha) |
| J2 + J2S | pinos torneados 2×20 + soquete torneado DIP-40 (MC6847) |

Contagem: **29 chips U** (3 SRAM, 3 GAL, 8×157, 2×245, 574, 161,
2×14, 2×86, 32, 2×00, 4×08) e **156 componentes populados** no total
(netlist de 160 componentes/210 redes/837 pinos, contando o DNP abaixo).
Família **HCT obrigatória** em toda a lógica (níveis compatíveis com
74LS da placa-mãe). SRAM de 70–100 ns com VIH ≤ 2,4 V. Conferir o
encapsulamento SOIC-20 dos 74HCT245/574 contra o footprint da BOM
antes de comprar. GALs: gravar os `.jed` de `logica-v3/` (checksums de
fusíveis C85D0 controle A, C9E4E controle B, C91F3 estado); suporte a
ATF22V10 no XGecu T48 não foi verificável localmente — conferir no
Xgpro antes de gravar.

### 3.2 Resistores de 0 Ω

FONT vem sempre de FIO (saída do U2): **R211–R218 sempre soldados**.
Os R201–R208 da v2 não existem na v3 — não há conjunto alternativo nem
troca de 0 Ω por opção. Preset do contador de linha: R301–R304
soldados (preset 0000, padrão), R305–R308 DNP (alternativa por bit
para ajuste de fase/centralização — nunca os dois 0 Ω do mesmo bit;
ver §9). R305–R308 são o **único DNP** da placa.

### 3.3 Jumpers

| Jumper | Função | Posições |
|---|---|---|
| JP1 | ATTR_EN (atributos) | 1–2 forçado ligado · 2–3 AUTO (sequência mágica) · sem shunt desligado |
| JP2 | PG0 (plano de atributo, bit 0) | 1–2 = 1 · 2–3 AUTO |
| JP3 | PG1 (plano de atributo, bit 1) | 1–2 = 1 · 2–3 AUTO |
| JP4 | A/S sem atributo | 1–2 porta $80 (padrão) · 2–3 bit 7 da célula |
| JP5 | MODE0 | shunt = 1 · sem shunt = 0 |
| JP6 | MODE1 | shunt = 1 · sem shunt = 0 |
| JP7 | FONT_EN (fonte externa) | 1–2 forçado ligado · 2–3 AUTO · sem shunt desligado |
| JP8 | FMT8 (formato da fonte) | shunt = 256×8 · sem shunt = 128×12, em todos os modos |

Modo (JP6 JP5): `00` base · `01` opção 1 um-ou-outro · `10` opção 2
plano único · `11` opção 3 completo. Padrão de montagem sugerido:
JP5/JP6 no modo desejado (completo = shunt nos dois), JP1/JP2/JP3/JP7
em AUTO (2–3), JP4 em 1–2, JP8 conforme o formato da fonte carregada.
Trocar de opção é só JP5/JP6 — sem soldar nem remover nada.

JP4 em 1–2 é **obrigatório** para fonte global no formato 256 (com
JP4 em 2–3, código ≥ $80 viraria semigráfico e não selecionaria a
fonte); com atributo ativo o JP4 é irrelevante. Trocar o JP8 exige
recarregar a fonte no outro formato — o conteúdo gravado não serve nos
dois.

### 3.4 A placa em 4 camadas

PCB de **4 camadas**, contorno em L 108×109 mm, empilhamento F.Cu sinal / In1.Cu plano GND / In2.Cu sinal / B.Cu sinal, pours GND em F.Cu/B.Cu; sinal 0,15 mm, clearance 0,127 mm, +5V 0,30 mm, copper-edge 0,30 mm; via padrão 0,45×0,20 mm, mínimo real 0,30×0,15 mm com anel 0,075 mm (3 vias),
componentes nas duas faces como no projeto em 2 camadas. Ao receber
as placas do fabricante, conferir antes de soldar: contorno em L e
furos J1/J2 contra o desenho, marcação de pino 1 do J2S (MC6847) e
dos soquetes na serigrafia das duas faces, e a via junto ao pad
R412-2 (encosta na borda do pad; conferir tenting/máscara). Placa em
2 camadas deste projeto não existe fabricável — se chegar placa de
2 camadas, é do lote errado.

## 4. Mapa da CPU

| Faixa | Chip | CPU |
|---|---|---|
| $8000–$8FFF | U1 (4 KiB de tela) | RAM comum |
| $9000–$97FF | U2 (tela gráfica / fonte) | RAM comum — **carregar a fonte aqui** |
| $9800–$9FFF | U12 (extensão/atributo) | RAM comum — **carregar o atributo aqui** (plano = bits altos do endereço) |

Não há MAP nem janela comutável: as três faixas estão sempre visíveis
para a CPU sob a concessão /MS, com atributo/fonte ligados ou não. Com
tudo desligado, $9800–$9FFF continua sendo RAM da extensão (não
exibida, pois o MC6847 lê no máximo 6 KiB).

## 5. O byte de comando (sequência mágica)

Escrever em $9FFF (recomendado; região $9E00–$9FFF): `$A5, $5A, $A5,
comando`. O byte de comando:

| Bit | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| | 0 | ATTR | 0 | PG1 | PG0 | MAP (ignorado) | FONT | 0 |

Bits 7/5/0 = 0 é o padrão conferido. Cada comando carrega o estado
inteiro (atributo, plano e fonte de uma vez) — trocar só a fonte exige
reenviar os outros bits como devem ficar. Plano: PG1 PG0 = `00`→0,
`01`→1, `10`→2, `11`→3 (modos base/1/3; no modo 10 há um plano só,
$9E00–$9FFF, deixar `00`). O bit 2 (MAP) segue aceito e é **ignorado**
— o MAP está extinto na v3. A sequência sacrifica o byte $9FFF (célula
511 do plano 3 do atributo): reescrever depois, se importar.

## 6. Comandos de exemplo

Em BASIC, $9FFF = 40959, $A5 = 165, $5A = 90:

```basic
1000 POKE 40959,165:POKE 40959,90:POKE 40959,165:POKE 40959,CMD:RETURN
```

| Objetivo | Comando | CMD | Vale para |
|---|---:|---:|---|
| Desligar tudo (máquina original) | $00 | 0 | base, 1, 2, 3 |
| Só atributos, plano 0 | $40 | 64 | base, 1, 2, 3 |
| Só atributos, plano 1 / 2 / 3 | $48/$50/$58 | 72/80/88 | base, 1, 3 |
| Só fonte (global pela porta $80) | $02 | 2 | 1, 2, 3 |
| Atributos plano 0 + fonte (mistura por célula) | $42 | 66 | 2, 3 (na 1 a fonte desliga o atributo) |
| Atributos plano 1/2/3 + fonte | $4A/$52/$5A | 74/82/90 | 3 |

Carregar a fonte é escrever em $9000–$97FF e o atributo em
$9800–$9FFF, a qualquer momento, sem comando de mapa — inclusive com
atributo e fonte já ligados (CMD=66). Depois da sequência mágica,
reescrever o byte $9FFF se ele tiver sido sacrificado. E lembrar da
**recarga da fonte após tela gráfica além de 4 KiB** (§1).

## 7. Como a mistura e o inverso funcionam

Com atributos e fonte ligados (modos 10 e 11), quem decide célula a
célula é o atributo: INT/EXT = 1 desenha pela fonte programável,
INT/EXT = 0 usa a fonte interna do MC6847; semigráfico e gráfico nunca
são tocados. Com fonte ligada e atributos desligados (CMD=2), o
INT/EXT vale globalmente pela porta $80 — no modo 01 é sempre esse modo
global.

Inverso: com atributo ativo, INV é o bit INV do atributo, nos dois
formatos, e o bit 7 da célula é código (256) ou livre (128). Sem
atributo, no formato 256 a célula de fonte tem INV = 0 (não há bit por
célula sobrando — os 8 bits são o código) e as demais células mantêm
INV = bit 7 original; no 128×12 e com tudo desligado, INV = bit 7,
compatibilidade original integral.

## 8. Formatos da fonte (ordem de linha)

A fonte é guardada **em ordem de linha** (linha-major), um byte por
linha, bit 7 = ponto mais à esquerda — é isso que dispensa somador:

```text
256×8  (JP8 com shunt): endereço = $9000 + linha×256 + código8   linha 0–7
128×12 (JP8 sem shunt): endereço = $9000 + linha×128 + código7   linha 0–11
```

Ou seja: primeiro a linha 0 de **todos** os caracteres, depois a linha
1 de todos, e assim por diante. No 128×12 sobram $9600–$97FF livres
como RAM da CPU em modo texto. Nas linhas 8–11 da célula no formato
256, a célula de fonte aparece em branco (DDc forçado a 0); com o
preset padrão do contador o glifo encosta no topo da célula —
centralizar por preset é escolha de montagem para placa dedicada ao
256×8 e quebra o alinhamento do 128×12 (ver
`logica-v3/ESQUEMATICO-3OPCOES.md` §6).

Mapa de códigos sugerido no 128×12: código = ASCII de 7 bits ($20–$7F),
faixa $00–$1F livre para acentos e símbolos. No 256, os 256 códigos são
livres (ASCII + acentos maiúsculos/minúsculos + caixa/bloco + invertidos
como códigos próprios onde não há atributo). Glifo sugerido: 5×7 ou 6×8
no 256×8, 5×7 ou 6×9 centrado no 128×12, linha de base alinhada à
fonte interna para misturar sem degrau.

Exemplo de carga (DATA em ordem de caractere, transposta na carga;
36864 = $9000):

```basic
REM 256X8 (JP8 COM SHUNT): 256 CARACTERES X 8 LINHAS
FOR C=0 TO 255:FOR L=0 TO 7:READ B:POKE 36864+L*256+C,B:NEXT L:NEXT C
REM 128X12 (JP8 SEM SHUNT): 128 CARACTERES X 12 LINHAS
FOR C=0 TO 127:FOR L=0 TO 11:READ B:POKE 36864+L*128+C,B:NEXT L:NEXT C
```

## 9. Cuidados e conferências

- **População única**: não omitir U12/U21 nem os R211–R218 "porque o
  modo não usa" — todos os modos pressupõem a placa completa; opção se
  escolhe em JP5/JP6.
- **Layout em 4 camadas fechado**: DRC elétrico zero item a item,
  netlist 837 pinos/0 divergências, com Gerbers, BOM e
  pick-and-place finais em
  `hardware/fonte-3opcoes/layout-4camadas/`; mesmo assim, não
  fabricar antes das conferências abaixo e da aprovação expressa.
  Os arquivos de 2 camadas são histórico superado. Ressalva pré-fabricação: a última ilha GND (R412-2) foi ligada por via 0,30×0,15 mm ao plano In1.Cu após rip-up/re-rota do Ap5, e essa via encosta na borda do pad (sobreposição ≈0,10 mm) — conferir tenting/máscara e a capacidade do fabricante para drill 0,15 mm/anel 0,075 mm antes de fabricar.
- **Conferir no exemplar antes de fabricar**: geometria
  conector×soquete (cotas J1×J2 e centros U18×U19, gênero/passo
  dos pinos torneados — pino quadrado proibido no interposer),
  altura sob o teclado/tampa (plastilina; altura estimada
  16,7 mm, folga estimada ≈6,3 mm), obstáculos na face de baixo
  sob faixa/braço na altura dos SOIC, caixa do RF,
  marcação/orientação do MC6847 contra a serigrafia do J2S (pino 1
  do chip no pino 1 do soquete, deslocamento do interposer
  +2,54 mm em x e y), altura dos shunts JP5–JP8 contra
  MC6847/teclado.
- **Osciloscópio no protótipo, em qualquer modo**: instante em que o
  MC6847 amostra DD (DDc válido a ~200–230 ns da fronteira da célula,
  sem fases); fase do contador de linha (RP × /HS × primeira linha da
  fileira — preset ajustável por R301–R308); primeira célula
  pós-concessão /MS; glitch de modo/fonte na fronteira da célula,
  inclusive /Y1→/Y2 em tela mista; atrasos RC reais. Pontos de teste
  TP1–TP30 estão na placa para isso (lista na BOM lógica).
- **Corrente**: 3 GALs + lógica adicional somam dezenas de mA; incluir
  na conferência de folga da fonte do MC-1000.
- **Fabricação e compra só com aprovação expressa de Marcelo.** Este
  manual não autoriza fabricar.

Preparado por Marcelo Coelho Silva.
