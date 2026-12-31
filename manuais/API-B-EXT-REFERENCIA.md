# API B_EXT das ROMs B e C — referência detalhada

Preparado por Marcelo Coelho Silva.

Documento de referência para os manuais, conferido em 30/12/2026 no
manual do BASIC da ROM B incorporada (capítulo 18 e apêndices E/F),
no manual da ROM C da PEN1000 e na classificação de instruções
A/B/C/T. Onde o manual da B está defasado em relação à paridade
B/C de 28/12/2026 (funções `$50`/`$51`, que valem nas duas), vale
esta referência.

## 1. O que é e onde mora

O `B_EXT` é o despachante único de serviços em linguagem de
máquina das ROMs B (PL48) e C (PEN1000): pendrive, E/S da PL48,
texto `COLUMN`, inteiros de 32 bits e memória por blocos, tudo por
um ponto de entrada só, com convenções únicas. É o modelo que a API
dos modos híbridos de vídeo vai seguir.

Endereços envolvidos:

| Endereço | O que é |
|---|---|
| `$C14E` | stub de entrada, 6 bytes, no banco 0 da flash |
| `$D000`–`$F1BC` | faixa onde mora o despachante (alvo do stub) |
| `$FB8A` | vetor jumper da troca de blocos (`NEW flag` em LM), igual nas B/C |
| `$F882` (63618) | `CALL` de boot MCS-CPM/MSC-DOS, igual nas B/C |
| `$0004`–`$0007` | bytes de controle da BIOS: flag, tamanho da interna, estado, resumo |
| `$00F0` (240) | resultado/contador de arquivos |
| `$00F1` (241) | código de erro da última operação |
| `$00F2`/`$00F3` (242/243) | contador de bytes, 16 bits baixos |
| `$01D5`/`$01D6` (469/470) | contador de bytes, 16 bits altos |
| `$02D4`/`$02D5` (724/725) | resultado e valor da mailbox/E/S |
| `$00F5` (245) | sombra da porta `$80` (COL32) |
| `$003B` (59) | `CURBANK`, banco corrente da flash |
| portas `$08`/`$09` | CH376S dados/comando — detalhe interno, não é API |
| porta `$0A` | MEM64, banco da flash e flag de blocos — detalhe interno |
| portas `$0B`–`$0F` | PS/2, Centronics e UART da PL48 — detalhe interno |

## 2. Chamada, detecção e convenções

Chamada: `CALL $C14E` com **A = número da função**, só com o
banco 0 paginado. Retorno: **A = status**, 0 = sucesso; erro nunca
para o BASIC nem trava a máquina — operação sem pendrive faz
polling com timeout e registra o código.

Assinatura do stub: `CD A5 FF lo hi C9`, hoje
`CD A5 FF ED D1 C9`. **Detecção segura é obrigatória**: na ROM
original, na A e na T, `$C14E` é código comum e chamar às cegas é
proibido. Antes do primeiro uso, com o banco 0 paginado, conferir
os três primeiros bytes `CD A5 FF`, o último `C9` e o endereço do
meio dentro de `$D000`–`$F1BC`. É assim que um programa em
linguagem de máquina distingue B/C de A/original/T.

Detecção comum às quatro ROMs (decisão de Marcelo em
30/12/2026): a forma de detecção das ROMs B e C é exatamente a
mesma das ROMs A e T. A sonda de RAM do boot/warm roda com a
janela `$8000`–`$9FFF` em RAM (bit 0 da porta `$80` em 1), sem
confundir VRAM com RAM, e devolve no máximo 48 em `PEEK(100)`:
16, 32 ou 48 KiB utilizáveis sob a ROM, com banner, `FRE(0)` e
HIMEM correspondentes. Nas B e C a SRAM das placas completa os
blocos até os mesmos 48 KiB contíguos e `PEEK(100)` continua 48;
a presença da SRAM não é objeto de detecção dinâmica, porque a
PL48 sempre tem SRAM e a PEN1000 só existe com SRAM. O que
continua diferente por hardware: só B e C têm o stub `B_EXT` e a
assinatura acima, a flag de blocos/JP64 e os bytes
`$0004`–`$0007` preenchidos (na A e na T, zerar esses bytes no
boot frio segue na fila), e só a B tem a E/S da PL48.

Convenções gerais:

- Slot de arquivo **1/2 = `PR#3`/`PR#4`**, com o mesmo estado do
  BASIC: arquivo aberto pela API conta no `FRE(2)`, fecha no
  `EXIT`/`EXIT N`, e `PRINT`/`INPUT` e ler/gravar bloco veem o
  mesmo offset, buffer e pushback. O diretório corrente é
  compartilhado entre API e comandos.
- Nomes são **ASCIIZ 8.3 em RAM**, validados: nome de 1 a 8
  caracteres, ponto opcional, extensão de 1 a 3, letras, dígitos,
  `_`, `-` e `$`; minúsculas são normalizadas para maiúsculas.
  Sem barra, exceto nas funções `$21`–`$25`, que aceitam caminho
  de um nível (`"NOME"`, `"/NOME"`, `"/DIR/NOME"`) e padrão com
  `*` e `?`.
- Buffers são validados para não escrever em ROM; o fim do buffer
  deve ficar até `$C000`.
- A ativação do pendrive é implícita por operação: cada função de
  arquivo monta o pendrive no CH376S, navega até o diretório
  corrente guardado pelo driver e executa. Não há função de
  montar/desmontar para o programa chamar, e no boot comum nada é
  montado.
- Sistema de arquivos FAT12/16/32, tratado pelo CH376S, com
  subdiretórios de um nível por comando.

Registradores destruídos, salvo as saídas declaradas de cada
função:

| Faixa | Destrói |
|---|---|
| arquivos `$10`–`$25` | `AF`, `BC`, `DE`, `HL`, `IX` |
| E/S `$28` | `A`, `C`, `D`, `F` (preserva `B`, `E`, `HL`, `IX`, `IY`) |
| texto `$30`–`$34` | `AF`, `BC`, `DE`, `HL` |
| inteiros `$40`–`$46` | `AF`, `AF'`, `BC`, `DE`, `HL`, `IX` |
| memória `$50`/`$51` | conforme a função |

O `IY` é sempre preservado. Código que use os registradores
alternativos (`EXX`, `EX AF`) deve lembrar que o gate de troca de
banco os usa como área de trabalho durante operações de pendrive.

## 3. Códigos de status

O status volta em A e é gravado também em `PEEK(241)`; o
resultado em `PEEK(240)` vale 1 para sucesso e 0 para falha, com
os usos especiais da seção 8.

| Código | Significado |
|---:|---|
| 0 | sucesso |
| 1 | sem pendrive, sem chip ou sem driver |
| 2 | não encontrado; na enumeração, fim do diretório |
| 3 | sem arquivo aberto, modo errado, sem enumeração ativa ou sem `COLUMN` |
| 4 | fim de arquivo (EOF) ou campo inválido |
| 5 | já existe |
| 6 | argumento inválido, em uso ou função desconhecida/reservada |
| 7 | erro genérico ou timeout |
| 8 | diretório ou caminho inválido |
| 9 | só memória: falta continuação/pilha para troca de bloco 0 ou topo |
| 34 | só memória: sem SRAM, recurso indisponível |

## 4. Função $00 — info, versão e capacidades

Propósito: identificar o despachante sem tocar em hardware.
Entrada: nenhuma. Saída: A = 0, D = capacidades, HL = `$C14E`, e
a versão do despachante (1.2 nas B e C).

Capacidades em D, bit a bit:

| Bit | Significado | B | C |
|---:|---|---|---|
| 0 | pendrive | sim | sim |
| 1 | E/S da PL48 (RS-232, Centronics, PS/2) | sim | não |
| 2 | texto `COLUMN` | sim | sim |
| 3 | inteiros de 32 bits | sim | sim |
| 4 | `FORMAT` real | sim | sim |
| 5 | SRAM de 64 KiB | sim, sempre | sim, sempre |

Valores: B devolve `$3F` e C devolve `$3D`. O bit 1 difere porque
a PL48 tem as portas de E/S e a PEN1000 não; o bit 5 vale sempre
nas duas, porque a PL48 sempre tem SRAM e a PEN1000 só existe com
SRAM (correções de Marcelo em 30/12/2026). Nas imagens vigentes
(v0.08) o bit 5 ainda pode sair condicional ao estado detectado;
forçá-lo sempre 1 nas B e C é correção para a próxima rodada
autorizada. Atenção: o bit 0 diz
que a ROM suporta pendrive; quem diz se há mídia presente é a
primeira operação de arquivo, pelo status 1.

```asm
        XOR  A            ; função $00
        CALL $C14E
        BIT  0,D          ; suporta pendrive?
        JR   Z,SEM_PEN
```

## 5. Arquivos do pendrive — $10 a $25

### $10 — abrir para leitura
Entrada: B = slot (1 ou 2), HL = nome ASCIIZ. Fecha o arquivo
anterior do slot antes de abrir; se a abertura falhar, o slot fica
fechado. Erros típicos: 1 sem pendrive, 2 não encontrado, 6 nome
ou slot inválido, 8 é diretório.

### $11 — abrir para escrita
Entrada: B = slot, HL = nome. Cria o arquivo ou trunca o
existente, deixando-o aberto para gravação. Mesma regra de fechar
o anterior e de slot fechado em caso de falha.

### $12 — ler bloco
Entrada: B = slot, HL = buffer em RAM, DE = bytes pedidos.
Saída: BC = bytes efetivamente lidos; menos que o pedido indica
EOF, e 0 é EOF imediato. Atualiza o contador de bytes com o
transferido. Erro 3 se o slot não está aberto para leitura.

### $13 — gravar bloco
Entrada: B = slot, HL = buffer, DE = bytes. Saída: BC = bytes
gravados. Atualiza o contador de bytes. Erro 3 se o slot não está
aberto para escrita; 7 em falha de mídia ou pendrive cheio.

### $14 — fechar slot
Entrada: B = slot. Grava o que estiver pendente e fecha. Slot
vazio devolve status 3.

### $15 — fechar os dois slots
Entrada: nenhuma. Sem nenhum arquivo aberto, é sucesso. Não mexe
no canal serial `PR#5`.

### $16 — seek
Entrada: B = slot, HL = offset baixo, DE = offset alto, formando
o deslocamento de 32 bits. Saída: HL/DE = posição efetiva,
limitada ao tamanho do arquivo; pedir `$FFFFFFFF` posiciona no
fim. Serve para leitura e escrita.

### $17 — posição e tamanho
Entrada: B = slot, HL = buffer de 8 bytes. Saída no buffer:
`[posição32][tamanho32]`, little-endian.

### $18 — enumerar primeiro
Entrada: HL = buffer de 32 bytes. Saída: o registro FAT cru da
primeira entrada do diretório corrente — bytes 0–7 nome, 8–10
extensão, 11 atributo, 28–31 tamanho little-endian. Fim do
diretório: status 2. Inicia uma enumeração que o `$19` continua.

### $19 — enumerar próximo
Entrada: HL = buffer de 32 bytes. Saída: próximo registro FAT,
mesmo formato do `$18`. Sem enumeração ativa: status 3. Fim:
status 2.

### $1A — apagar arquivo
Entrada: HL = nome. Arquivo aberto num slot devolve 6; diretório
devolve 8; inexistente devolve 2. Para apagar diretório vazio,
usar o `$21`.

### $1B — criar diretório
Entrada: HL = nome. Cria sem entrar. Já existe: status 5.

### $1C — entrar em diretório
Entrada: HL = nome, `".."` para subir ou `"/"` para a raiz.
Trocar de diretório fecha os dois arquivos abertos, como o
comando `LOAD "/NOME"` do BASIC. O diretório corrente é
compartilhado com os comandos BASIC.

### $1D — bytes livres
Entrada: nenhuma. Saída: HL = parte baixa, DE = parte alta do
total de bytes livres, inteiro de 32 bits exato. Grava o contador
de bytes. Em erro, HL/DE voltam zerados. É a função que monta e
testa a mídia: status 1 aqui significa sem pendrive.

### $1E — contagem no diretório corrente
Saída: HL/DE = quantidade de arquivos regulares do diretório
corrente, sem recursão, em 32 bits. Grava `PEEK(240)` saturado em
255, como o `FRE(1)`.

### $1F — contagem recursiva
Saída: HL/DE = total de arquivos regulares de todo o pendrive,
descendo os subdiretórios, em 32 bits.

### $20 — slots abertos
Saída: C = quantidade de slots abertos, 0 a 2; D = modos, bits
0–1 do slot 1 e bits 2–3 do slot 2, valendo 1 para escrita e 2
para leitura. Não acessa o pendrive: responde mesmo sem mídia. C
= 0 é a condição segura para retirar o pendrive.

### $21 — KILL
Entrada: HL = caminho ASCIIZ, com um nível de diretório aceito.
Apaga arquivo ou diretório vazio, como o comando `KILL` do BASIC.

### $22 — RENAME
Entrada: HL = origem, DE = destino, no mesmo diretório. Destino
existente nunca é sobrescrito: status 5.

### $23 — COPY
Entrada: HL = origem, DE = destino, caminho de um nível aceito.
Exige os dois slots fechados; slot aberto devolve 6. Grava o
tamanho copiado no contador de bytes. Destino existente: 5.

### $24 — MOVE
Entrada: HL = origem, DE = destino. Move ou renomeia entre
diretórios, como o comando `MOVE`; destino existente: 5.

### $25 — consulta LIST
Entrada: HL = padrão ASCIIZ com `*` e `?`, ou nome exato. Não
imprime nada: é o "existe?" da API. Saída: C = quantidade que
casou, saturada em 255, e os contadores como no `LIST` string do
BASIC — `PEEK(240)` com a quantidade, `PEEK(241)` com o código e
o contador de bytes com a soma dos tamanhos. Nome exato não
encontrado: A = 2.

### $26 e $27 — reservados
Reservados para o pendrive; retornam status 6. Função
desconhecida qualquer também retorna 6.

Exemplo completo — abrir, ler um bloco e fechar:

```asm
        LD   A,$10        ; abrir leitura
        LD   B,1          ; slot 1 = PR#3
        LD   HL,NOME
        CALL $C14E
        OR   A
        JR   NZ,ERRO      ; A = status
        LD   A,$12        ; ler bloco
        LD   B,1
        LD   HL,$6000     ; buffer em RAM
        LD   DE,256
        CALL $C14E
        OR   A
        JR   NZ,ERRO
        ; BC = bytes lidos, menos de 256 é EOF
        LD   A,$14        ; fechar o slot
        LD   B,1
        CALL $C14E
ERRO:   RET
NOME:   DB   "DADOS.BIN",0
```

## 6. E/S da PL48 — $28, só na ROM B

Propósito: acessar a mailbox da PL48 por registradores, sem
passar pelas células 720–767. Na ROM C a função não existe,
porque a PEN1000 não tem RS-232, Centronics nem PS/2.

Entrada: B = função da mailbox, 0 a 21, ou `$FF` para GETKEY;
C = argumento; D = segundo argumento. Saída: A = resultado da
mailbox (0 ok, 1 timeout ou sem dado, 2 erro, 3 argumento
inválido, 4 fila cheia), C = valor devolvido, D = segundo valor.
Preserva B, E, HL, IX e IY. O resultado também fica em
`PEEK(724)` e o valor em `PEEK(725)`, os mesmos endereços que
`INP`/`OUT` -1/-2 do BASIC atualizam.

Funções da mailbox:

| Nº | Função |
|---:|---|
| 1 | inicializar Centronics |
| 2 | status da Centronics |
| 3 | enviar byte à Centronics |
| 4 | baud serial: 0 = 300 até 9 = 115200, com 5 = 9600 |
| 5 | enviar byte serial |
| 6 | receber byte serial, poll sem esperar |
| 7 | receber com espera, argumento em décimos de segundo |
| 8 | status serial |
| 9–12 | PS/2: poll, pega, espera, flush da fila |
| 15 | enviar byte ao teclado PS/2 |
| 16 | inicializar PS/2: limpa a fila, envia `$F4`, espera o `$FA` |
| 17 | ler a resposta crua do teclado, por exemplo o ACK 250 |
| 18 | layout PS/2: 0 US, 1 ABNT2, que é o padrão |
| 19 | editor PS/2: 1 liga `INPUT` e edição pelos dois teclados |
| 20 | divisor serial arbitrário |
| 21 | inicializar serial em 9600 8N1 só se ainda não inicializada, preservando baud configurado |

As portas por trás são `$0B` PS/2, `$0C`/`$0D` Centronics e
`$0E`/`$0F` UART 16C550 — detalhe interno; o caminho público é
esta função e os comandos BASIC do capítulo 16.

## 7. Texto COLUMN — $30 a $34

| Nº | Função | Entrada | Saída |
|---|---|---|---|
| `$30` | texto mono 64×32 | — | ativa o modo de 64 colunas |
| `$31` | texto colorido 32 colunas | — | ativa sobre `GR6` |
| `$32` | desligar | — | volta ao `TEXT` sem limpar a VRAM |
| `$33` | ler cursor | — | B = linha, C = coluna, D = linhas, E = colunas |
| `$34` | posicionar cursor | B = linha, C = coluna | fora da grade: status 6 sem mover |

Sem `COLUMN` ativo, `$33` e `$34` devolvem status 3. É o mesmo
estado dos comandos `COLUMN 80`, `COLUMN 32` e `TEXT` do BASIC;
alternar não limpa variáveis nem fecha arquivos.

## 8. Inteiros de 32 bits — $40 a $46

Aritmética com sinal de 32 bits, independente do `CLEAR2` e do
acumulador de ponto flutuante: nada do estado do BASIC é tocado.
Operandos são 4 bytes little-endian em RAM; o destino pode
sobrepor os operandos.

| Nº | Operação | Entrada | Saída |
|---|---|---|---|
| `$40` | somar | HL = destino, DE = operando A, BC = operando B | resultado gravado e em DE = baixo, BC = alto, HL = destino |
| `$41` | subtrair | idem | idem |
| `$42` | multiplicar | idem | idem |
| `$43` | dividir | idem | trunca para zero |
| `$44` | resto | idem | resto com o sinal do dividendo |
| `$45` | comparar | DE = A, BC = B | B = -1, 0 ou 1 conforme A menor, igual ou maior; nada gravado |
| `$46` | negar | HL = destino, DE = A | como o `$40` |

O carry sinaliza overflow com sinal; o resultado gravado é o
valor módulo 2 elevado a 32. Divisão ou resto por zero devolve
status 6 com o destino inalterado. Na negação, o overflow só
ocorre no menor inteiro representável.

## 9. Memória por blocos — $50 e $51, nas B e C

Valem nas duas ROMs, com a mesma semântica: quanto à memória,
PEN1000 e PL48 funcionam exatamente iguais, e a PL48 sempre tem
SRAM. Na PL48 atual, sem flag gravável, a troca de blocos falha
limpo por limitação de hardware, não por falta de SRAM.

A flag de blocos, um byte: bits 0, 1 e 2 selecionam os blocos
`$0000`, `$4000` e `$8000` (0 = RAM interna, 1 = SRAM); bits 4–3
selecionam o topo `$C000` (`00` ROM externa, `01` SRAM, `10` RAM
interna, `11` reservado); bits 7–5 sempre zero. A sombra vigente
fica em `PEEK(4)`, com `PEEK(5)` = tamanho da RAM interna,
`PEEK(6)` = estado detectado e `PEEK(7)` = resumo da origem dos
blocos e do topo, sem espelho nos endereços antigos 258/297/298.

### $50 — informações de memória
Entrada: nenhuma. Saída: B = sombra da flag vigente, C = estado
detectado, D = tamanho da RAM interna, E = flag de nascimento
conforme o JP64, HL = `$0004`.

### $51 — gravar flag
Entrada: B = flag pedida. Valida antes de qualquer efeito:
combinação inválida para o tamanho da interna detectado ou bits
reservados devolve A = 6; sem SRAM devolve A = 34; flag igual à
vigente devolve A = 0 sem gravar. Troca que não envolve o bloco 0
nem o topo retorna normalmente.

Trocar o bloco 0 ou o topo não retorna ao BASIC, porque pilha,
variáveis ou o próprio interpretador somem: exige HL = endereço de
continuação em linguagem de máquina fora da janela
`$8000`–`$9FFF` e, se o bloco 0 troca, DE = nova pilha; sem isso
devolve A = 9, sem efeito. A transição sincroniza sombra e estado
nas duas páginas baixas e chega à continuação com A = 0,
B = flag, interrupções desligadas e a janela ainda em VRAM; a
continuação instala o vetor de interrupção da página nova antes
de religá-las e repõe a porta `$80` a partir da sombra `$00F5`
quando quiser a RAM atrás da janela.

Não gravar a flag por `OUT` direto na porta `$0A` sem conhecer o
tamanho da RAM interna: combinação inválida pode pôr a SRAM em
contenção com a RAM interna. A função `$51` já valida.

### Vetor jumper $FB8A — troca no estilo NEW flag
A mesma rotina de troca do comando `NEW flag` tem ponto de
entrada na tabela de jumper, mesmo endereço e convenções nas B/C:
`CALL $FB8A` com B = flag pedida e pilha normal de `CALL`. Se o
PC de quem chamou e o SP estiverem no mesmo bloco de 16 KiB,
falha sem efeito; topo diferente de ROM não é aceito aqui, só
pelo `$51`. Saída: A = 0 sucesso, 6 flag inválida ou topo
não-ROM, 9 PC e pilha no mesmo bloco, 34 sem SRAM; carry = 1 em
erro, Z = 1 só no sucesso; B = flag vigente, HL = `$0004`, SP
balanceado, interrupções como na entrada; destrói `AF`, `BC`,
`DE`, `HL`, `IX` e `IY`. Chamador no bloco 0 retorna ao mesmo
endereço já na página nova, com os essenciais `$0000`–`$03FF`
preservados só pela pilha, sem usar VRAM; chamador fora do bloco
0 segue ao prompt, sem retorno.

```asm
        LD   B,7          ; blocos 0-2 na SRAM, topo na ROM
        CALL $FB8A        ; SP fora do bloco 0
        JR   C,ERRO       ; A = 6, 9 ou 34
        ; A = 0, B = flag vigente, HL = $0004
```

## 10. Endereços de estado compartilhados com o BASIC

| Endereço | Uso |
|---|---|
| 240 (`$00F0`) | resultado: 1 sucesso, 0 falha; no `LIST`/consulta, quantidade que casou saturando em 255; no `INPUT A$,n`, bytes lidos. `FRE(1)` grava e `FRE(5)` lê |
| 241 (`$00F1`) | código de erro da última operação, tabela da seção 3 |
| 242/243 (`$00F2`/`$00F3`) | contador de bytes, 16 bits baixos |
| 469/470 (`$01D5`/`$01D6`) | contador de bytes, 16 bits altos |
| 724 (`$02D4`) | resultado da última operação serial/PS/2 ou da mailbox |
| 725 (`$02D5`) | valor devolvido pela mailbox |
| 4–7 (`$0004`–`$0007`) | flag, tamanho da interna, estado e resumo |

Total do contador de bytes:
`PEEK(242)+256*PEEK(243)+65536*(PEEK(469)+256*PEEK(470))`.
Quem grava: ler e gravar bloco gravam o transferido, `$1D` grava
os bytes livres, `$23`/`$24` gravam o tamanho, a consulta `$25`
grava a soma dos tamanhos que casaram.

## 11. Diferenças B × C e A/T

- **B × C**: mesma API de arquivos, texto, inteiros e memória, e
  a mesma forma de detecção das ROMs A e T (seção 2). Diferenças:
  bit 1 de capacidades e função `$28` só na B; bit 5 de SRAM
  sempre nas duas; na PL48 atual,
  sem flag gravável, a troca de blocos falha limpo. Comandos de RS-232, Centronics e PS/2 na C são
  reconhecidos e falham com erro de recurso indisponível.
- **A/T**: sem stub `B_EXT`; comandos de arquivo reconhecidos com
  a mesma sintaxe e falhando por limitação de hardware. A
  detecção por assinatura é o que protege o programa em linguagem
  de máquina de chamar `$C14E` nelas.
- **Boot de sistemas**: `CALL 63618` (`$F882`), igual nas B e C,
  sem alias dos endereços antigos; não é função do `B_EXT`, mas
  vizinho de API na tabela de jumper.

## 12. Faixas livres e evolução

Faixas ocupadas: `$00`, `$10`–`$28`, `$30`–`$34`, `$40`–`$46`,
`$50`–`$51`. A faixa `$60`–`$6F` está reservada no desenho para a
API dos modos híbridos de vídeo, no mesmo estilo: um bit novo de
capacidades na função `$00` e versão do despachante subindo.
Função desconhecida retorna status 6, o que permite ao programa
testar a existência de uma função sem efeito colateral.
