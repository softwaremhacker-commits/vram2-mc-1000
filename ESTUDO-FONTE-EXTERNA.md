# VRAM2 — estudo da variante dividida (atributos + fonte externa no 6116)

Preparado por Marcelo Coelho Silva.

Data: 25/12/2026. Pedido de Marcelo (25/12/2026, 20h55): estudar a variante
em que o segundo chip da VRAM2 (6116, 2 KiB) é dividido entre o plano de
atributos e uma fonte externa de caracteres programável para o modo
alfanumérico externo do MC6847 (INT/EXT = 1).

**Este documento é só estudo para decisão.** Não altera a placa, o
esquemático nem os arquivos do projeto; a frente que fecha o roteamento
atual segue intacta. Nada comprado, fabricado ou publicado.

Base: `PROJETO.md`, `hardware/esquematico/ESQUEMATICO.md` (arquitetura,
temporização da célula, sequência mágica) e o datasheet do MC6847
(Motorola DS9823), incluindo o circuito de gerador externo de caracteres
recomendado nele (contador de linha 74LS161 + ROM de fonte).

## 0. Como o gerador externo do MC6847 funciona de fato

Ponto que muda o desenho e precisa ficar claro: no modo alfanumérico
externo, o MC6847 **não** recebe o código do caractere nos pinos DD0–DD7.
Ele espera receber, já pronto, **o byte de pontos da linha atual do
caractere** (8 pontos). Quem traduz código → desenho é o circuito externo:

- a memória de tela (6264) entrega o código do caractere (DD0–DD6; o bit 7
  continua sendo inverso/semigráfico);
- esse código endereça a memória de fonte junto com um **contador de
  linha** (0–11, a linha dentro da célula de 12), que o MC6847 não expõe
  em pino nenhum — o circuito externo conta as linhas por conta própria,
  clockado pelo /HS e ressincronizado pelo /RP (Row Preset, pulso a cada
  12 linhas) e pelo /FS. É o contador 74LS161 do circuito do datasheet;
- a saída da memória de fonte é que entra nos pinos DD do MC6847, no lugar
  do dado da tela, **só** nas células alfanuméricas externas. Nas demais
  (texto interno, semigráfico, gráfico), DD recebe o dado da tela como
  hoje. Logo a variante precisa de um multiplexador de 8 bits no caminho
  DD, dentro do interposer — hoje DD é passagem direta.

É assim que o PC-6001 tem kana e que os kits de minúsculas do CoCo/Dragon
funcionavam. Na VRAM2 a memória de fonte seria o próprio 6116, dividido
com os atributos — e é aí que mora o problema deste estudo: **atributo e
linha da fonte são necessários no mesmo ciclo de célula, mas o 6116 só
entrega um byte por vez.**

## 1. Divisão do 6116

Contas de tamanho (célula 8×12, um byte por linha de caractere):

| Conteúdo | Bytes |
|---|---:|
| Plano de atributos (32×16) | 512 |
| Fonte 64 caracteres × 12 linhas | 768 |
| Fonte 96 caracteres × 12 linhas | 1.152 |
| Fonte 128 caracteres × 12 linhas | 1.536 |
| Fonte 128 caracteres com passo 16 (12 úteis + 4 de folga) | 2.048 |
| **6116 total** | **2.048** |

Partições possíveis:

| Partição | Atributo | Fonte | Sobra | Observação |
|---|---|---|---:|---|
| **A (recomendada)** | 512 (1 plano) | 128 car. × 12 = 1.536 | 0 | fecha exato: 512 + 1.536 = 2.048 |
| B | 512 (1 plano) | 64 car. × 16 (passo) = 1.024 | 512 | sobra vira 2º plano de atributo ou 2ª fonte |
| C | 1.024 (2 planos) | 64 car. × 16 = 1.024 | 0 | mantém 2 páginas de atributo, fonte só 64 |
| D | 512 | 96 car. × 12 = 1.152 | 384 | sobra sem uso natural |

Correção a uma conta anterior: 128 × 12 = 1.536 **cabe** com o atributo
integral de 512 — a soma é exatamente os 2.048 do chip. O que não cabe é
128 caracteres com passo de 16 bytes (o arranjo clássico das ROMs de
fonte, 12 linhas + 4 de alinhamento), que sozinho ocupa o chip inteiro.

O custo técnico da partição A é perder 3 das 4 páginas de atributo: resta **um**
plano de 512 bytes. Página de atributo é recurso de troca de tela inteira
de modos; um plano só continua permitindo mistura célula a célula, que é
o uso principal.

### Endereçamento sem somador

Fonte em ordem de caractere (`código × 12 + linha`) exigiria multiplicar
por 12 — um somador de 11 bits em lógica. Não precisa: guardando a fonte
**em ordem de linha** (`linha × 128 + código`), o endereço é só fiação:

- Fonte nos deslocamentos 0–1.535 do 6116:
  `A10–A7 = linha (0–11)`, `A6–A0 = código (0–127)`.
- Atributo nos deslocamentos 1.536–2.047:
  `A10 = 1`, `A9 = 1`, `A8–A0 = índice da célula` (A′0–A′8, como hoje).

O custo é só de software: carregar a fonte é escrever linha a linha
(transpor a tabela), uma vez, na inicialização — laço trivial. O formato
gravado no chip fica definido como linha-major e o manual declara isso.

Código de 7 bits (DD0–DD6) dá 128 caracteres: maiúsculas, minúsculas,
dígitos, pontuação e ainda sobra a faixa 0–31 para acentos
(á é í ó ú â ê ô ã õ ç e maiúsculas acentuadas) e símbolos de caixa/bloco.
O bit 7 do byte de tela continua livre para inverso, e o atributo já tem
INV próprio — não se perde nada.

## 2. Temporização dentro do ciclo de célula

Célula ≈ 1,8 µs. Na variante dividida o ciclo vira **duas fases**:

| Instante (após a fronteira da célula) | O que acontece |
|---|---|
| 0 | DA/A′ muda para a nova célula; 6264 entrega o código (~85 ns); 6116 endereçado pelo índice da célula entrega o atributo (~70–100 ns) |
| ~100–150 ns | **Latch captura o atributo** (o 74HCT574 hoje DNP vira obrigatório); pinos de modo assentam a partir do latch (~165 ns, como já calculado no ESQUEMATICO.md §7) |
| ~150 ns | Multiplexador de endereço do 6116 troca: de índice da célula para `linha × 128 + código` |
| ~150 + 15 (mux) + 70–100 (6116) + 15 (mux DD) ≈ **250–280 ns** | Byte de pontos da fonte válido nos pinos DD do MC6847 |
| resto da célula (~1,5 µs) | Folga total; nada mais muda até a próxima fronteira |

Margens: com 6116 de 70 ns, DD válido a ~250 ns da fronteira, ou seja
~14% da célula — da mesma ordem do caminho clássico código→ROM de fonte
dos kits de minúsculas (RAM + ROM em série, 200–300 ns), que funcionava.
Com 6116 de 150 ns (variante lenta), ~330 ns — ainda cabe, mas a compra
deve especificar 70–100 ns, como já está na BOM.

Riscos, declarados:

1. **Quando o MC6847 amostra DD.** O datasheet não publica um setup time
   de DD em relação à fronteira da célula que feche esta conta no papel.
   Se ele carrega o registrador de deslocamento cedo demais, os primeiros
   pontos da célula sairiam com o byte anterior. É o risco elétrico
   principal da variante e **só o protótipo em osciloscópio confirma** —
   medir DD contra DA0 e olhar o primeiro pixel de células com troca
   interno↔externo. Mitigação se apertar: capturar o atributo a ~100 ns
   (RC mais curto) e 6116 de 70 ns levam DD a ~210 ns.
2. **Glitch nos pinos de modo**: resolvido pelo latch, que aqui é
   obrigatório — o atributo capturado não treme quando o endereço do 6116
   troca de fase. É o mesmo latch do teste A/B já previsto; a variante o
   promove a populado.
3. **Glitch em DD na troca de fase**: entre o atributo sair do 6116 e a
   linha da fonte entrar, AT passa por valores intermediários por dezenas
   de ns. O mux DD só seleciona a fonte quando a célula é alfanumérica
   externa (ver §3), e a seleção vem do atributo já latched — a transição
   em DD acontece uma vez, ~150–280 ns após a fronteira, antes de
   qualquer amostragem plausível.
4. **Concessão /MS (CPU na janela)**: durante o blanking o endereço do
   6116 tem que ser o da CPU, não o das fases. A seleção do mux de
   endereço ganha um termo de override pelo acesso da CPU ao topo
   ($9800–$9FFF), reaproveitando o sinal TOP que a GAL de controle já
   gera. Sem isso, carregar a fonte escreveria no endereço errado.
5. **Contador de linha**: clock no /HS, preset pelo /RP, clear pelo /FS.
   O valor de preset e a fase exata são o ponto historicamente chato
   desse circuito (kit de minúsculas com a primeira linha cortada é o
   sintoma clássico de preset errado). Conferir em osciloscópio: linha do
   contador contra a primeira linha de pontos da primeira fileira de
   texto.

## 3. Lógica adicional

Sobre a lógica atual (2× GAL22V10, 2× 74HCT157, 74HCT245, 74HCT14,
574+86 DNP), a variante dividida acrescenta:

| Item | Qtd | Função |
|---|---:|---|
| 74HCT157 | 3 | mux de endereço do 6116 (11 bits: índice da célula × linha+código) |
| 74HCT157 | 2 | mux DD (dado da tela × byte de pontos da fonte) |
| 74HCT574 | 1 | latch do atributo (hoje DNP → populado) |
| 74HCT161 | 1 | contador de linha 0–11 (clock /HS, preset /RP) |
| 74HCT08 | 1 | seleção do mux DD e override de fase no /MS |
| 74HCT86 | 1 | gerador de fase (hoje DNP → populado; XOR de DA0 com DA0 atrasado dá o pulso da fase de atributo) |

Total: **+8 chips lógicos** (2 deles já têm footprint DNP na placa
atual), nenhum chip de memória a mais. A GAL de estado não absorve o
contador: o clock dela é o /WE da sequência mágica, e o contador precisa
de clock no /HS — clocks diferentes não dividem a mesma GAL22V10.

**Controle novo**: um bit FONT_EN. Sem porta livre, entra na sequência
mágica existente: o byte de comando tem o bit 1 livre (bit 6 = atributos,
bits 4/3 = página, bits 7/5/2/0 = padrão de conferência). Comando novo:
bit 1 = liga a fonte externa. Na partição A os bits de página perdem a
função (um plano só) e podem virar página de fonte numa variante futura.
Jumper JP5 opcional força FONT_EN para bancada, no mesmo espírito do JP1.

**Mistura interno/externo na mesma tela: sim.** A seleção do mux DD é
`FONT_EN AND atributo.INT/EXT AND NOT A/G AND NOT A/S`, vinda do atributo
latched da própria célula. Célula com INT/EXT = 0 usa a fonte interna do
MC6847; com 1, a fonte programável; semigráfico e gráfico nunca são
tocados. É exatamente o comportamento do PC-6001, com a fonte em RAM.

Com atributos desligados e FONT_EN ligado, a seleção cai para o INT/EXT
da porta $80 (global, tela inteira) — modo fonte-sem-atributo, útil para
software que só quer minúsculas/acentos.

## 4. Software

- **Carregamento**: com atributos ligados, a janela $9800–$9FFF já é o
  6116 como RAM comum. Na partição A: fonte em $9800–$9DFF
  (linha-major: `endereço = $9800 + linha×128 + código`), atributo em
  $9E00–$9FFF. A sequência mágica continua sacrificando o byte $9FFF
  (célula 511 do atributo) — reescrever depois, como hoje.
- **Formato**: 12 bytes por caractere, um por linha, bit 7 = ponto mais à
  esquerda. Desenho sugerido: glifo 5×7 ou 6×9 centrado na célula 8×12,
  com linha de base alinhada à fonte interna para misturar sem degrau.
- **Mapa de códigos sugerido**: código = ASCII de 7 bits (espaço $20 …
  DEL $7F), faixa $00–$1F para acentos e símbolos. Assim PRINT de texto
  ASCII comum cai direto no desenho certo, e acento vira código de
  controle documentado.
- **Fila para as ROMs (registrar, não remontar)**: numa rodada futura
  autorizada, as ROMs B/C ganhariam — detecção da VRAM2, carga da fonte
  padrão na partida, PRINT/HOME/rolagem mantendo o plano de atributo,
  e um comando ou convenção para ligar fonte/atributo. Nada disso entra
  sem ordem nova; fica registrado aqui como fila.

## 5. Impacto físico

- **Chips**: +8 lógicos HCT/SOIC, sem memória nova. Soquetes não se
  aplicam (SOIC soldado, como o resto da lógica).
- **Área**: 8 SOIC com courtyard ≈ 500 mm². O braço norte tem 48×79 =
  3.792 mm² e já carrega memórias, lógica e o roteamento parcial com
  gargalos declarados. Cabe em área, mas **não cabe de graça no
  roteamento**: aprovar a variante depois do fechamento atual significa
  reabrir placement/roteamento do braço — na prática, uma rodada nova de
  layout, não um remendo.
- **Altura no gabinete**: SOIC soldado fica abaixo do topo de 16,7 mm dos
  chips soqueteados; a folga estimada de 6,3 mm não muda.
- **Corrente**: +8 HCT ≈ dezenas de mA; somar à conferência de folga da
  fonte já prevista.

## 6. Comparativo das três saídas

| | Um-ou-outro (controle) | **Dividida (este estudo)** | Terceiro chip (6116 só fonte) |
|---|---|---|---|
| Atributos | desligados quando fonte liga | 1 plano de 512 B | 4 planos, como hoje |
| Fonte | 128 car. × 16 (passo) | 128 car. × 12 | 128 car. × 16 (passo) |
| Mistura célula a célula | não (global) | sim | sim |
| Chips a mais | +3 (161 + 2×157) | +8 lógicos | +4 (6116 + 161 + 2×157) |
| Área a mais | ~180 mm² | ~500 mm² | ~500 mm² (DIP-24 soqueteado domina) |
| Temporização | direta, sem fases | duas fases, DD a ~250–280 ns | direta, sem fases |
| Risco principal | perder atributo | amostragem de DD + contador | contador (só) |
| Decisão de 2 chips | mantida | mantida | quebrada (3 memórias) |

## Recomendação

A variante dividida **funciona no papel e fecha exata** (512 + 1.536 =
2.048, endereçamento sem somador, DD válido a ~250–280 ns de uma célula
de 1.800 ns, mistura interno/externo por célula). Se a decisão de 2
chips de memória é inegociável, ela é o caminho — ao custo técnico de
3 páginas de atributo, +8 chips lógicos e uma rodada nova de layout
do braço.

Mas o comparativo mostra o ponto incômodo: o **terceiro chip entrega
mais** (4 planos de atributo, fonte com passo de 16, temporização
direta sem fases) com metade dos chips adicionais. A única coisa que
ele quebra é a contagem de memórias. Se o critério for função e
risco, terceiro chip; se o critério for manter 2 memórias, dividida;
um-ou-outro só se a fonte for recurso ocasional e atributo puder sair
de cena.

O que só o protótipo em osciloscópio confirma, em qualquer das três:
instante de amostragem de DD pelo MC6847, fase/preset do contador de
linha contra a primeira fileira de texto, e glitch de primeiro pixel na
troca interno↔externo. Fabricação e compra seguem só com aprovação
expressa, depois das conferências no exemplar.
