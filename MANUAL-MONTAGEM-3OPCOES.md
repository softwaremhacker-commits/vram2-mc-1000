# VRAM2 — manual de montagem e uso (placa única, três opções, lógica v2)

Preparado por Marcelo Coelho Silva.

Data: 26/12/2026. Referências reais da lógica v2
(`hardware/fonte-3opcoes/logica-v2/`, BOM em `BOM-LOGICA.csv`).

> **Estado: não fabricar ainda.** A lógica v2 está fechada e simulada,
> mas o layout não fechou em 2 camadas (237 unconnected, sem Gerbers/BOM
> finais) e a decisão de camadas é de Marcelo. Este manual descreve a
> montagem e o uso da placa como projetada; fabricação e compra só com
> aprovação expressa, depois das conferências no exemplar (§9).

A placa é uma só. O que muda entre as opções é população, resistores de
0 Ω e jumpers:

1. **Opção 1 — um-ou-outro**: o 6116 (U2) é plano de atributos **ou**
   fonte, nunca os dois; ligar a fonte desliga o atributo.
2. **Opção 2 — dividida**: o mesmo 6116 dividido em atributo de 512 B +
   fonte de 1.536 B; atributo e fonte ao mesmo tempo, mistura
   interno/externo célula a célula. É a leitura literal da
   especificação (fonte + atributos nos 2 KiB extras).
3. **Opção 3 — terceiro chip**: segundo 6116 (U12) só para a fonte; U2
   mantém os 4 planos de atributo; mistura por célula.

Mais o **modo base** (só atributos, sem fonte), que usa a mesma
população das opções 1/2. Em todos os modos, ao ligar a máquina nasce
como a original com 8 KiB de VRAM: registradores da sequência mágica em
0, atributo e fonte desligados.

## 1. O que cada opção entrega

| | Base (00) | 1 um-ou-outro (01) | 2 dividida (10) | 3 terceiro chip (11) |
|---|---|---|---|---|
| Chips populados | 27 | 27 | 27 | 32 |
| Memórias | U1 6264 + U2 6116 | idem | idem | + U12 6116 |
| Planos de atributo | 4 × 512 B | 4 × 512 B, só com a fonte desligada | 1 × 512 B | 4 × 512 B |
| Fonte (JP8 shunt / sem shunt) | — | 256×8 / 128×12 | 256×6 / 128×12 | 256×8 / 128×12 |
| Atributo + fonte juntos | — | não | sim | sim |
| Mistura interno/externo | — | não, global pela porta $80 | sim, pelo atributo | sim, pelo atributo |
| Inverso no formato 256 | — | sem inverso por célula (glifo invertido é outro código) | pelo atributo | pelo atributo |

256×12 = 3.072 B não cabe em nenhum 6116 desta placa. Na opção 2 o
formato 256 paga em altura de glifo (6 linhas, resto em branco): é o
limite declarado da opção — quem precisa de altura usa 128×12 na
dividida, ou 256×8 na opção 3.

## 2. População por opção

Base, opção 1 e opção 2 têm **a mesma população** — só JP5/JP6 mudam.
A lógica comum é populada em todas (é o preço da placa única).

### 2.1 Chips

| Ref | Chip | Base/1/2 | Opção 3 |
|---|---|---|---|
| U1 | 6264 SRAM 8 KiB, soquete DIP-28 | populado | populado |
| U2 | 6116 SRAM 2 KiB atributo/fonte, soquete DIP-24 | populado | populado |
| U12 | 6116 SRAM 2 KiB fonte, soquete DIP-24 | **DNP** | populado |
| U3 | ATF22V10C GAL controle A, soquete DIP-24 estreito | populado | populado |
| U22 | ATF22V10C GAL controle B, soquete DIP-24 estreito | populado | populado |
| U4 | ATF22V10C GAL estado, soquete DIP-24 estreito | populado | populado |
| U5, U6 | 74HCT157 mux de modo SOIC-16 | populado | populado |
| U16, U17 | 74HCT157 mux DD SOIC-16 | populado | populado |
| U13–U15 | 74HCT157 mux de endereço do U2 SOIC-16 | populado | populado |
| U30 | 74HCT157 mux de formato FA7–FA10 SOIC-16 (v2) | populado | populado |
| U18–U20 | 74HCT157 mux de endereço do U12 SOIC-16 | **DNP** | populado |
| U7 | 74HCT245 acesso CPU ao U2 SOIC-20W | populado | populado |
| U21 | 74HCT245 acesso CPU ao U12 SOIC-20W | **DNP** | populado |
| U8 | 74HCT574 latch de atributo SOIC-20W, sempre populado | populado | populado |
| U11 | 74HCT161 contador de linha SOIC-16 | populado | populado |
| U9, U23 | 74HCT14 Schmitt (atrasos) SOIC-14 | populado | populado |
| U10, U28 | 74HCT86 XOR (fase/janela /MS) SOIC-14 | populado | populado |
| U24 | 74HCT32 OR SOIC-14 | populado | populado |
| U25, U32 | 74HCT00 NAND SOIC-14 (U32 é v2) | populado | populado |
| U26, U27, U29, U31 | 74HCT08 AND SOIC-14 (U31 é v2) | populado | populado |
| J1 | pinos torneados 2×14 (conector da plaquinha) | populado | populado |
| J2 + J2S | pinos torneados 2×20 + soquete torneado DIP-40 (MC6847) | populado | populado |

Contagem: base/1/2 = **27 chips** (2 SRAM, 3 GAL, 8×157, 1×245, 574,
161, 2×14, 2×86, 32, 2×00, 4×08); opção 3 = **32 chips** (+6116,
+3×157, +245). Componentes populados no total: 157 (base/1/2) e 162
(opção 3), contando passivos, jumpers e pontos de teste da BOM lógica.

DNP = *do not populate*: footprint existe, componente não entra.
Família **HCT obrigatória** em toda a lógica (níveis compatíveis com
74LS da placa-mãe). SRAM de 70–100 ns com VIH ≤ 2,4 V; na opção 2
preferir 70 ns (margem da segunda fase da célula). Atenção na compra:
74HCT245/574 em SOIC são largos — encapsulamento **SOIC-20W (DW)**,
7,5 mm. GALs: gravar os `.jed` de `logica-v2/` (checksums de fusíveis
CA672 controle A, C11D7 controle B, C91F3 estado); suporte a ATF22V10
no XGecu T48 não foi verificável localmente — conferir no Xgpro antes
de gravar.

### 2.2 Resistores de 0 Ω de seleção FONT

| Conjunto | Base/1/2 | Opção 3 |
|---|---|---|
| R201–R208 (FONT vem de AT, saída do U2) | **soldar** | não soldar |
| R211–R218 (FONT vem de FIO, saída do U12) | não soldar | **soldar** |

> **Nunca soldar os dois conjuntos.** Com os dois, as saídas dos dois
> 6116 ficam em curto no barramento de pontos da fonte: contenção, dado
> errado e risco de dano. Conferir com multímetro antes de energizar.
> Trocar de opção exige **remover** o conjunto anterior (§8).

Preset do contador de linha: R301–R304 soldados (preset 0000, padrão),
R305–R308 DNP (alternativa por bit para ajuste de fase/centralização —
nunca os dois 0 Ω do mesmo bit; ver §9).

### 2.3 Jumpers

| Jumper | Função | Posições |
|---|---|---|
| JP1 | ATTR_EN (atributos) | 1–2 forçado ligado · 2–3 AUTO (sequência mágica) · sem shunt desligado |
| JP2 | PG0 (página de atributo, bit 0) | 1–2 = 1 · 2–3 AUTO |
| JP3 | PG1 (página de atributo, bit 1) | 1–2 = 1 · 2–3 AUTO |
| JP4 | A/S sem atributo | 1–2 porta $80 (padrão) · 2–3 bit 7 da célula |
| JP5 | MODE0 | shunt = 1 · sem shunt = 0 |
| JP6 | MODE1 | shunt = 1 · sem shunt = 0 |
| JP7 | FONT_EN (fonte externa) | 1–2 forçado ligado · 2–3 AUTO · sem shunt desligado |
| JP8 | FMT8 (formato da fonte) | shunt = 256 caracteres · sem shunt = 128×12 |

Modo (JP6 JP5): `00` base · `01` opção 1 · `10` opção 2 · `11` opção 3.
Padrão de montagem sugerido: JP5/JP6 conforme a opção montada (base:
sem shunt nos dois), JP1/JP2/JP3/JP7 em AUTO (2–3), JP4 em 1–2, JP8 com
shunt nas opções 1/3 (256×8) e sem shunt na opção 2 (128×12 altura
cheia; shunt só se os 256 caracteres valerem o glifo de 6 linhas).

MODE errado para a população = comportamento indefinido (ex.: modo `11`
sem U12 lê fonte de soquete vazio; placa da opção 3 em modo `01`/`10`
não tem fonte, porque FONT vem do U12, selecionado só no modo `11`).
Conferir MODE × população × 0 Ω como um conjunto, antes de energizar.
JP4 em 1–2 é **obrigatório** para fonte global no formato 256 (com
JP4 em 2–3, código ≥ $80 viraria semigráfico e não selecionaria a
fonte); com atributo ativo o JP4 é irrelevante. Trocar o JP8 exige
recarregar a fonte no outro formato — o conteúdo gravado não serve nos
dois.

## 3. Mapa da CPU na janela $9800–$9FFF

Com atributo/fonte/mapa ativos, o topo $9800–$9FFF (2 KiB) é RAM comum
para a CPU, sob a concessão /MS existente; com tudo desligado, é o 6264
integral (VRAM de dados, como no original). A faixa baixa $8000–$97FF é
sempre o 6264.

| Modo | Janela $9800–$9FFF com topo ativo |
|---|---|
| 00 base | U2: 4 planos de atributo de 512 B ($9800–$99FF, $9A00–$9BFF, $9C00–$9DFF, $9E00–$9FFF); a página exibida é a do comando |
| 01 um-ou-outro | U2 inteiro: com atributo ligado, os 4 planos; com fonte ligada, a fonte (JP8 shunt: 256×8 em $9800–$9FFF; sem shunt: 128×12 em $9800–$9DFF + sobra de 512 B em $9E00–$9FFF) |
| 10 dividida | Fonte em $9800–$9DFF (128×12 ou 256×6, pelo JP8) + atributo, 1 plano, em $9E00–$9FFF, sempre os dois visíveis; MAP não tem função |
| 11 terceiro chip | MAP = 0: U2, 4 planos de atributo · MAP = 1: U12, a fonte (JP8 shunt: 256×8 em $9800–$9FFF; sem shunt: 128×12 em $9800–$9DFF + sobra) |

## 4. O byte de comando (sequência mágica)

Escrever em $9FFF (recomendado; região $9E00–$9FFF): `$A5, $5A, $A5,
comando`. O byte de comando:

| Bit | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
|---|---|---|---|---|---|---|---|---|
| | 0 | ATTR | 0 | PG1 | PG0 | MAP | FONT | 0 |

Bits 7/5/0 = 0 é o padrão conferido. Cada comando carrega o estado
inteiro (atributo, página, mapa e fonte de uma vez) — trocar só a fonte
exige reenviar os outros bits como devem ficar. Página: PG1 PG0 =
`00`→0, `01`→1, `10`→2, `11`→3 (só opções base/1/3; na dividida há um
plano só, deixar `00`). MAP só tem efeito na opção 3. A sequência
sacrifica o byte $9FFF do chip alvo (célula 511 do plano, sobra da
fonte ou, no 256×8, linha 7 do código $FF): reescrever depois, se
importar.

## 5. Comandos de exemplo

Em BASIC, $9FFF = 40959, $A5 = 165, $5A = 90:

```basic
1000 POKE 40959,165:POKE 40959,90:POKE 40959,165:POKE 40959,CMD:RETURN
```

| Objetivo | Comando | CMD | Vale para |
|---|---:|---:|---|
| Desligar tudo (máquina original) | $00 | 0 | base, 1, 2, 3 |
| Só atributos, página 0 | $40 | 64 | base, 1, 2, 3 |
| Só atributos, página 1 / 2 / 3 | $48/$50/$58 | 72/80/88 | base, 1, 3 |
| Só fonte (global pela porta $80) | $02 | 2 | 1, 2, 3 |
| Atributos página 0 + fonte (mistura por célula) | $42 | 66 | 2, 3 (na 1 a fonte desliga o atributo) |
| Atributos página 1/2/3 + fonte | $4A/$52/$5A | 74/82/90 | 3 |
| Só mapa da fonte (janela = fonte, p/ carregar) | $04 | 4 | 3 |
| Fonte ligada + mapa da fonte | $06 | 6 | 3 |
| Atributos pág. 0 + fonte + mapa (carregar sem apagar) | $46 | 70 | 3 |
| Atributos pág. 0 + mapa da fonte | $44 | 68 | 3 |

Carregar a fonte: na opção 3, CMD=70 (ou 4/6), escrever na janela e
voltar com CMD=66. Na opção 2 a fonte já está na janela
($9800–$9DFF = 38912–40447) e o atributo em $9E00–$9FFF
(40448–40959): carregar é só escrever, com CMD=66 ou 64 já comandado.
Na opção 1, CMD=2 ou 64 põe o U2 na janela: escrever a fonte e exibir
com CMD=2, lembrando que com a fonte ligada não há atributo.

## 6. Como a mistura e o inverso funcionam

Com atributos e fonte ligados (opções 2 e 3), quem decide célula a
célula é o atributo: INT/EXT = 1 desenha pela fonte programável,
INT/EXT = 0 usa a fonte interna do MC6847; semigráfico e gráfico nunca
são tocados. Com fonte ligada e atributos desligados (CMD=2), o
INT/EXT vale globalmente pela porta $80 — na opção 1 é sempre esse modo
global.

Inverso: com atributo ativo, INV é o bit INV do atributo, nos dois
formatos, e o bit 7 da célula é código (256) ou livre (128). Sem
atributo, no formato 256 a célula de fonte tem INV = 0 (não há bit por
célula sobrando — os 8 bits são o código) e as demais células mantêm
INV = bit 7 original; no 128×12 e com tudo desligado, INV = bit 7,
compatibilidade original integral.

## 7. Formatos da fonte (ordem de linha)

A fonte é guardada **em ordem de linha** (linha-major), um byte por
linha, bit 7 = ponto mais à esquerda — é isso que dispensa somador:

```text
128×12 (JP8 sem shunt): endereço = $9800 + linha×128 + código7   linha 0–11
256 (JP8 com shunt):    endereço = $9800 + linha×256 + código8   linha 0–7 (opções 1/3) ou 0–5 (opção 2)
```

Ou seja: primeiro a linha 0 de **todos** os caracteres, depois a linha
1 de todos, e assim por diante. Nas linhas da célula fora do glifo do
formato 256 (8–11 nas opções 1/3, 6–11 na dividida), a célula de fonte
aparece em branco (DDc forçado a 0); com o preset padrão do contador o
glifo encosta no topo da célula — centralizar por preset é escolha de
montagem para placa dedicada ao 256 e quebra o alinhamento do 128×12
(ver `logica-v2/ESQUEMATICO-3OPCOES.md` §8).

Mapa de códigos sugerido no 128×12: código = ASCII de 7 bits ($20–$7F),
faixa $00–$1F livre para acentos e símbolos. No 256, os 256 códigos são
livres (ASCII + acentos maiúsculos/minúsculos + caixa/bloco + invertidos
como códigos próprios onde não há atributo). Glifo sugerido: 5×7 ou 6×8
no 256×8, 5×5 + respiro no 256×6, 5×7 ou 6×9 centrado no 128×12, linha
de base alinhada à fonte interna para misturar sem degrau.

Exemplo de carga (fonte já mapeada na janela; DATA em ordem de
caractere, transposta na carga):

```basic
REM 128X12: 128 CARACTERES X 12 LINHAS
FOR C=0 TO 127:FOR L=0 TO 11:READ B:POKE 38912+L*128+C,B:NEXT L:NEXT C
REM 256X8 (OPCOES 1/3): 256 CARACTERES X 8 LINHAS
FOR C=0 TO 255:FOR L=0 TO 7:READ B:POKE 38912+L*256+C,B:NEXT L:NEXT C
REM 256X6 (OPCAO 2): 256 CARACTERES X 6 LINHAS, MESMA FORMULA COM L ATE 5
```

(38912 = $9800.) Depois da carga, voltar o mapa se preciso e reescrever
o byte $9FFF se ele tiver sido sacrificado pela sequência.

## 8. Trocar de opção numa placa já montada

1. Desligar a máquina e retirar a placa.
2. Base ↔ 1 ↔ 2: só JP5/JP6 (mesma população, mesmos 0 Ω).
3. Para a opção 3: soldar soquete do U12 + U12, U18–U20 e U21;
   **remover R201–R208 antes** de soldar R211–R218.
4. Saindo da opção 3: remover U12 (chip no soquete com R201–R208
   soldados é contenção esperando o MAP), remover R211–R218 antes de
   soldar R201–R208; U18–U21 podem ficar DNP ou sair, sem efeito nos
   modos 00/01/10 desde que os 0 Ω estejam certos.
5. JP5/JP6 para a nova opção; JP1/JP7 de volta a AUTO; conferir
   continuidade dos 0 Ω e só então energizar; testar primeiro com
   CMD=0 (máquina original).

## 9. Cuidados e conferências

- **Nunca os dois conjuntos de 0 Ω FONT** (R201–R208 × R211–R218) — é o
  erro de montagem que pode danificar chip.
- **Layout não fechado**: não fabricar a partir do melhor estado atual
  (237 unconnected, sem Gerbers/BOM finais). Aguardar a decisão de
  camadas e o fechamento com DRC elétrico zero.
- **Conferir no exemplar antes de fabricar**: cotas J1×J2 e centros
  U18×U19, teto sob a tampa (plastilina), obstáculos sob faixa/braço
  na altura dos 18 SOIC da face de baixo, caixa do RF, gênero/passo dos
  pinos torneados (pino quadrado proibido no interposer), altura dos
  shunts JP5–JP8 contra MC6847/teclado.
- **Osciloscópio no protótipo, em qualquer opção**: instante em que o
  MC6847 amostra DD (DDc válido a ~340–370 ns da fronteira na dividida,
  ~185–230 ns nas opções 1/3); fase do contador de linha (RP × /HS ×
  primeira linha da fileira — preset ajustável por R301–R308); primeira
  célula pós-concessão /MS; glitch de modo/fonte na fronteira da célula;
  atrasos RC reais. Pontos de teste TP1–TP30 estão na placa para isso
  (lista na BOM lógica).
- **Corrente**: 3 GALs + lógica adicional somam dezenas de mA; incluir
  na conferência de folga da fonte do MC-1000.
- **Fabricação e compra só com aprovação expressa de Marcelo.** Este
  manual não autoriza fabricar.

Preparado por Marcelo Coelho Silva.
