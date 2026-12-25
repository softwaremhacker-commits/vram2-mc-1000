# Plano de atributos e o precedente PC-6001

Preparado por Marcelo Coelho Silva.

## O precedente: NEC PC-6001

O PC-6001 original usa o Mitsubishi M5C6847P-1, clone do MC6847, com um **plano de atributos de 512 bytes** antes dos dados da tela: um atributo por célula de 32×16. Cada byte de atributo comanda direto os pinos de controle do chip:

| Bit | Pino |
|---:|---|
| 7 | A/G |
| 6 | A/S |
| 5 | INT/EXT |
| 4–2 | GM0–GM2 |
| 1 | CSS |
| 0 | INV |

Com isso, texto interno, texto externo, semigráfico-4, semigráfico-6, paleta e inverso se misturam célula a célula. Os modos do BASIC: SCREEN 1, texto 32×16 com fonte externa e quatro combinações de CSS/INV por célula; SCREEN 2, semigráfico 64×48 com texto de verdade misturado pelos atributos; SCREEN 3, 128×192 em 4 cores, equivalente ao CG6; SCREEN 4, 256×192 em 2 cores, equivalente ao RG6, com cor de artefato NTSC aproveitada por jogos. Há ainda modos gráficos ocultos além do BASIC. Nos modos gráficos, os atributos dividem a tela em 32 faixas verticais de 8 pixels, cada atributo repetindo a cada 16 linhas — modos e paletas lado a lado, sem bandas horizontais por esse caminho.

A lição para a VRAM2: **chavear INT/EXT por célula funciona em produção**. O risco restante não é o MC6847, é a sincronização do circuito.

## O plano de atributos na VRAM2

- **Onde:** no quarto chip 6116, faixa $9800–$9FFF da janela. Cabem quatro planos de 512 bytes nos 2 KiB, selecionáveis por registrador; a CPU vê o chip inteiro como RAM comum com a janela ligada.
- **Endereçamento em paralelo:** os três primeiros chips recebem o endereço completo DA0–DA12 e entregam o byte da tela; o quarto chip recebe só DA0–DA8, que em texto/semigráfico é exatamente o índice da célula entre 512, e em CG6/RG6 dá a faixa vertical de 8 pixels repetindo a cada 16 linhas, como no PC-6001. Um endereçamento serve a todos os modos. Não é leitura em sequência: dado e atributo são lidos no mesmo instante — por isso um chip só para os dois não serve.
- **Formato:** o byte do PC-6001, sem decodificação: bit7 A/G, bit6 A/S, bit5 INT/EXT, bits4–2 GM0–GM2, bit1 CSS, bit0 INV.
- **Sincronização:** a saída do chip de atributos vai a um latch (por exemplo 74HC574) clockado na fronteira da célula, e daí a um multiplexador que escolhe atributo ou sinais globais da porta $80 — nunca os dois brigando. Sem o latch, a transição de endereço no meio da célula faz os pinos de modo tremerem. Um GAL22V10 pode fazer multiplexador e temporização num chip só.
- **Escrita:** pela janela, como RAM comum — habilitar a janela, `LDIR`/`POKE` em $9800–$99FF, desabilitar. A arbitragem /MS com wait state já existe.
- **Padrão seguro:** atributo zero significa texto e paleta normais, e um bit liga/desliga o modo, porque ligado ele os últimos 2 KiB deixam de ser VRAM comum. `PRINT`, `HOME` e rolagem precisariam manter o plano.

## Escopo e risco

- **Texto + bloco-4 + paleta por célula:** viável com risco moderado. O A/S seguindo o dado é o uso documentado do MC6847, como no CoCo/Dragon. A paleta por célula ajuda texto e bloco-6; o bloco-4 ignora o CSS, porque a cor já vem dos bits 4–6 do dado entre 8 cores.
- **Bloco-6 por célula:** exige chavear A/S e INT/EXT juntos por célula — texto A/S=0, INT/EXT=0; bloco-4 A/S=1, INT/EXT=0; bloco-6 A/S=1, INT/EXT=1. O PC-6001 prova o princípio; o passo de risco é o circuito acompanhar a fronteira da célula sem deslocar o modo nem partir o caractere.
- O período da célula é de cerca de 1,8 µs: um 6116 de 100 ns entrega com mais de dez vezes de margem.
