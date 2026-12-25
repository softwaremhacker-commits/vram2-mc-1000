# Interposer do MC6847

Preparado por Marcelo Coelho Silva.

## O chip é soqueteado

O MC6847 vem em soquete de 40 pinos na placa-mãe do MC-1000. A prova prática é o mod de blocos coloridos de Victor Trucco: uma plaquinha entra direto no soquete original, o VDP é retirado, encaixado na plaquinha, e a plaquinha no soquete da máquina — sem levantar pino nem soldar fio.

## A VRAM2 carregando o MC6847

Na variante interposer, a VRAM2 tem um soquete próprio para o MC6847 e, embaixo, 40 pinos redondos torneados que encaixam no soquete da placa-mãe:

- Os pinos de modo A/G, A/S, INT/EXT, GM0–GM2, CSS e INV chegam pelo soquete, vindos do latch da porta $80. A lógica de atributos fica **entre** esses sinais e o chip, multiplexando atributo contra porta $80 — sem fio voando, sem corte de trilha e sem duas saídas brigando.
- DA0–DA12, DD0–DD7, CLK, HS e FS ficam locais, para endereçar VRAM e atributos e travar o latch em sincronismo com a célula.
- Retirar a placa e recolocar o MC6847 no soquete restaura a máquina original.

Sem o interposer, a seleção por célula precisaria de ao menos um fio de saída até o pino A/S do MC6847, e os demais pinos de modo continuariam globais.

## Cuidados

Os cuidados são mecânicos e analógicos, não lógicos:

- A placa faz ponte entre dois pontos da placa-mãe — o conector da plaquinha de VRAM e o soquete do MC6847. A distância e a orientação entre eles governam o desenho e precisam ser medidas no exemplar.
- Apoio mecânico para não forçar os pinos, e altura total cabendo sob o teclado.
- Saídas analógicas Y, φA, φB e CHB atravessam a placa: trilhas curtas, plano de terra e desacoplamento junto ao chip.
- **Pinos redondos torneados são obrigatórios.** Pino quadrado de barra de pinos abre o soquete original e estraga o contato para o chip sozinho depois.
