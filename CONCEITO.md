# Conceito da VRAM2

Preparado por Marcelo Coelho Silva.

## A placa original

No MC-1000, a VRAM fica numa plaquinha filha suspensa no meio da placa-mãe, "como um trampolim": três chips SRAM 6116 de 2 KiB, somando 6 KiB, com espaço e trilhas para um quarto chip que leva a VRAM a 8 KiB. A placa-mãe também tem jumpers para substituir a plaquinha por um único chip 6264 de 8 KiB. A plaquinha original é só barramento: não tem lógica própria.

## A proposta

A VRAM2 substitui essa plaquinha por uma placa com lógica de seleção:

1. **Texto e semigráfico misturados.** O MC6847 foi desenhado para alternar entre alfanumérico e semigráfico caractere a caractere pelo pino A/S. No MC-1000 original, o A/S é global, vindo do latch da porta $80: a tela inteira é texto ou semigráfico. A VRAM2 chaveia o A/S durante a varredura, sincronizado com o byte da célula, de modo que blocos gráficos convivem com texto na mesma tela. É a evolução do mod de blocos coloridos do grupo de usuários, que já faz a seleção pelo bit 7 do dado.
2. **Atributo próprio no quarto chip.** Em vez de consumir o bit 7 do byte da tela — que no MC-1000 já comanda o inverso (INV) —, a VRAM2 guarda um byte de atributo por célula no quarto chip 6116, na faixa que o MC6847 nunca lê. O atributo comanda os pinos de modo do MC6847 célula a célula: ver [ATRIBUTOS-PC6001.md](ATRIBUTOS-PC6001.md).
3. **Reversibilidade.** A placa entra nos conectores existentes — o conector de 28 pinos da plaquinha de VRAM e, na variante interposer, o soquete de 40 pinos do MC6847. Retirar a VRAM2 e recolocar a plaquinha original restaura a máquina.

## O que ela ganha

- Telas de texto com blocos gráficos embutidos, sem trocar de modo de vídeo.
- Paleta e inverso por célula. Nas ROMs novas do MC-1000, o comando `COLOR2` já muda a paleta do modo texto globalmente; o atributo refina isso por célula — não é paleta como novidade inteira, é granularidade.
- Com o atributo comandando também INT/EXT, bloco-6 por célula junto do texto, como o PC-6001 faz em produção.

## Limites do conceito

- Os pinos de modo do MC6847 e o endereço de leitura da VRAM não chegam ao conector de expansão: uma placa externa sozinha não alcança o vídeo. A VRAM2 é interna por necessidade.
- O software não mantém o plano de atributos sozinho: `PRINT`, `HOME` e rolagem precisariam manter o plano, ou o atributo zero precisa significar texto e paleta normais para o comportamento atual se preservar.
- Com o modo de atributos ligado, os últimos 2 KiB da janela deixam de ser VRAM comum; é necessário um bit de liga/desliga.
