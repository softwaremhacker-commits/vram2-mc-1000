# API dos modos híbridos da VRAM2 nas ROMs B e C — desenho para aprovação

Preparado por Marcelo Coelho Silva. Desenho de 30/12/2026, a partir da
especificação de Marcelo do mesmo dia, atualizado em 31/12/2026 com a
especificação vigente da reconstrução da VRAM2 (GR8, HGR8 e MCS8
extintos — só como histórico datado). **Nada remontado**: implementação
só em rodada autorizada por ele, acumulando na fila das ROMs.

## Especificação recebida

- Comandos gráficos híbridos (TXH, CHy, RHy, MCS) implementados nas
  ROMs **B e C**; na **A e na T retornam erro**.
- Implementação na tabela de jumper em estilo API, da mesma forma que o
  pendrive: despachante único `B_EXT`, `CALL $C14E`, A = número da função.
- Funções individuais para: limpeza de tela, seleção de modo, carga da
  tabela de caracteres (TC), recomposição da TC após mudança de modo e
  atualização da tabela de atributos (TA) após gravação na VRAM.
- Codificação na COL32 (`$80`): normais gráficos `%100xxxxx`, MCS
  `%101xxxxx`, RHy `%110xxxxx`, CHy `%111xxxxx`, TXH `%010xxx1x`
  (66, ou 67 com `/BANK=1`). CHy numerado na sequência dos CG
  (CH1/CH2/CH3/CH6), RHy na dos RG (RH1/RH2/RH3/RH6).
- Nos RHy/CHy o GM vem da COL32 (o do RG/CG correspondente: RH
  `001`/`011`/`101`/`111`, CH `000`/`010`/`100`/`110`) e a paleta
  (CSS) vem de 1 bit da TABG por byte de tela. No MCS a TABG tem
  2 bits por byte de tela: o 1º bit escolhe CG6/RG6 e o 2º a paleta
  (`00` CG6 paleta 1, `01` CG6 paleta 2, `10` RG6 paleta 1, `11`
  RG6 paleta 2), com GM forçado `110` (CG6) ou `111` (RG6) e GM/CSS
  da COL32 ignorados.

## Mapa de memória envolvido (VRAM2, janela `$8000–$9FFF`)

| Região | Conteúdo |
|---|---|
| `$8000–$97FF` | tela, 6 KiB (U1 6264) |
| `$9800–$9DFF` | TC: glifos externos 128×12, 1.536 B — sobrescrita pela TABG nos híbridos gráficos, por desenho |
| `$9E00–$9FFF` | TA: atributos, 512 B, um plano; `$9FFF` é a célula sacrificada da sequência mágica |

TABG por modo gráfico híbrido: CHy/RHy, 1 bit por byte de tela
(tela ÷ 8: CH1/RH1 128 B, CH2 256 B, RH2 192 B, CH3/RH3 384 B,
CH6/RH6 768 B); MCS, 2 bits por byte (1.536 B na tela de 6 KiB).
A TABG mora no início da TC e a sobrescreve; voltar ao TXH/texto
externo exige recompor a TC — é a função `$64` abaixo.

## Faixa B_EXT proposta: `$60–$6F` (vídeo híbrido)

Faixas ocupadas hoje: `$00` info, `$10–$25` pendrive (`$26/$27`
reservados), `$28` E/S, `$30–$34` texto COLUMN, `$40–$46` inteiros,
`$50/$51` memória. A faixa `$60–$6F` está livre nas B e C e deixa
`$35–$3F`, `$47–$4F` e `$52–$5F` para crescer as faixas vizinhas.
Capacidade nova no `$00`: **bit 6 de D = vídeo híbrido presente**
(bits 0–4 ocupados, bit 5 é a SRAM — sempre 1 nas B e C, pois a
PL48 sempre tem SRAM e a PEN1000 só existe com SRAM; a forma de
detecção das B e C é exatamente a mesma das A e T, decisão de
Marcelo em 30/12/2026); versão do B_EXT sobe
para 1.3 nas duas.

Convenções iguais às do pendrive: retorno **A = status** (0 ok;
3 sem VRAM2 detectada/modo errado; 6 argumento inválido/função
desconhecida; 7 genérico), nunca para o BASIC, destrói
`AF/BC/DE/HL/IX`, `IY` preservado, buffers validados em RAM
(fim ≤ `$C000`), estado compartilhado com os comandos BASIC.

Códigos de modo (B nas funções abaixo): 0 = TXH, 1 = CH1, 2 = CH2,
3 = CH3, 4 = CH6, 5 = RH1, 6 = RH2, 7 = RH3, 8 = RH6, 9 = MCS,
255 = sair do híbrido (volta ao texto interno normal).

| Nº | Função | Entrada | Saída (além de A=status) |
|---|---|---|---|
| `$60` | vídeo info/status | — | B = modo híbrido vigente (255 = nenhum), C = presença da VRAM2 (0/1), HL = `$9800` (TC), DE = `$9E00` (TA) |
| `$61` | selecionar modo | B = código de modo, C = paleta CSS inicial (0/1) | grava a COL32 e a sombra `$00F5`, marca GFXACT; não limpa a tela nem a TC/TA |
| `$62` | limpar tela | B = byte de preenchimento da tela, C = byte de atributo/TABG | limpa só o gasto do modo vigente (tela + TABG/TA conforme o modo), teto 6 KiB |
| `$63` | carregar TC | HL = fonte em RAM, DE = bytes (≤1.536) | copia para `$9800`; parcial permitida, resto intacto |
| `$64` | recompor TC | — | restaura a TC após modo gráfico híbrido: da fonte padrão em ROM, ou da sombra do usuário se houver (decisão 2) |
| `$65` | atualizar TA | HL = fonte em RAM, DE = bytes (≤512), B = deslocamento inicial na TA ÷ 2 | copia para `$9E00+2·B`; chamar após gravar na VRAM para a TA acompanhar |
| `$66`–`$6F` | reserva da faixa | — | retornam 6 |

Detecção da VRAM2: pela sequência mágica em `$9FFF`
(`$A5,$5A,$A5,comando`) com leitura de confirmação, uma vez por
boot, resultado guardado em RAM de sistema; sem VRAM2, `$61`–`$65`
retornam 3 sem tocar na COL32. A detecção exata depende de
conferência em hardware/emulador — decisão 3.

## Comandos BASIC correspondentes (B e C)

Um token novo só, para não gastar a faixa: **`VMODE`**, token `$F1`
(o `$F0` é do `LING`), com subcomandos por palavra:

```basic
VMODE TXH          : REM seleciona o TXH
VMODE CH6          : VMODE RH6 : VMODE MCS
VMODE OFF          : REM volta ao texto interno
VCLS               : REM limpa no gasto do modo
VMODE TC,endereço  : REM carrega a TC de um bloco em RAM
VMODE TC           : REM recompõe a TC
VMODE TA,endereço  : REM atualiza a TA de um bloco em RAM
```

`VCLS` reusa o caminho de limpeza existente se o nome já existir no
grupo gráfico; senão entra como forma do mesmo token
(`VMODE CLS`). Erro de pendrive não para o BASIC, mas erro de modo
para: sem VRAM2, `?RECURSO INDISPONIVEL ERRO`; modo inválido,
`?PARAMETRO INVALIDO ERRO` — mesmo padrão dos demais comandos.

## ROMs A e T: erro limpo

Mesmo token `$F1` e mesma sintaxe reconhecidos nas quatro, pela
regra de igualdade de comandos: na A e na T, executar qualquer forma
dá `?FI` (recurso indisponível) **antes** de validar o parâmetro,
como o `LING` hoje. `LIST`/`EDIT` expandem `VMODE` normalmente.
Nenhum payload novo na A; na T, só o reconhecimento e o erro.

## Tamanhos estimados (a confirmar na implementação)

| Peça | B | C | A | T |
|---|---|---|---|---|
| Despachante: 6 entradas `$60–$65` | ~90 B banco 1 | ~90 B | — | — |
| Núcleo híbrido (modo/limpeza/TC/TA/detecção) | 900–1.400 B, banco livre (5+) | idem, banco livre | — | — |
| Parse BASIC `VMODE` + subcomandos | 250–400 B banco 1 | idem | 40–80 B (reconhecer + `?FI`) | 40–80 B, folga atual 94 B — conferir |
| TC padrão em ROM (fonte B/C de 96 caracteres 8×9, decisão de 2026-12-31) | 864 B no banco do núcleo | idem | — | — |
| Estado em RAM de sistema | ~8 B | ~8 B | 0 | 0 |

Bancos livres de sobra nas B/C (5–31 menos os ocupados por
LOGO/FORTH/sistemas); o gargalo é só a folga da T para o stub de
erro. Limpeza respeita a ordem de 30/12/2026 já na fila: apagar só
a VRAM do gasto de cada modo, teto 6 KiB.

## Interações

- **TABG × TC**: selecionar CHy/RHy/MCS não apaga a TC na hora; ela
  é sobrescrita conforme a TABG é gravada. Voltar ao TXH sem
  recompor mostra glifos corrompidos — a API oferece `$64`/`VMODE TC`
  e a documentação manda chamar; recomposição automática na troca
  é a alternativa da decisão 2.
- **TA**: no TXH a TA é lida célula a célula; gravar códigos na
  tela sem atualizar a TA deixa atributo velho — `$65`/`VMODE TA`
  existe para isso, e `$62` já limpa as duas juntas.
- **Sombra da COL32** (`$00F5`) e GFXACT/`PEEK(257)` atualizados em
  toda seleção, para `PRINT`/`HOME`/trava gráfica continuarem
  coerentes; a sombra em SCORE/RECORD já está na fila.
- **COLUMN/GR6/HGR** continuam donos dos modos normais; selecionar
  híbrido desativa a grade COLUMN como o `GR6` faz hoje.

## Decisões pendentes de Marcelo

1. **Sintaxe BASIC**: `VMODE TXH/CH6/...` com subcomandos como
   acima, ou comandos separados (`TXH`, `CH6`...)? Um token só
   economiza faixa; nomes separados são mais diretos.
2. **Recomposição da TC**: fonte padrão em ROM (864 B, 96 caracteres 8×9 iguais ao MC6847T1 sem linhas brancas, glifos do
   usuário se perdem), sombra em RAM do usuário (custa 1.536 B de
   RAM sempre que usada), ou só recarga manual via `$63`? E
   automática ao sair de modo gráfico, ou só quando chamada?
3. **Detecção da VRAM2**: aceitar a sequência mágica como prova de
   presença, ou exigir confirmação por leitura de assinatura a
   definir no hardware?
4. **Faixa `$60–$6F`** e bit 6 de capacidade: aprovar ou preferir
   outra faixa livre (`$35–$3F` junto ao texto)?

Implementação entra na fila da próxima rodada autorizada das ROMs,
junto com limpeza por gasto de modo, `NEW flag` em A/T e sombra da
porta `$80`. Nada remontado nem publicado.
