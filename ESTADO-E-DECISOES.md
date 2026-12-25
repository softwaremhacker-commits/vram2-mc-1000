# Estado e decisões

Preparado por Marcelo Coelho Silva.

## Estado em 25/12/2026

Conceito nomeado e especificado em 25/12/2026, registrado neste repositório. Nada projetado, comprado ou fabricado. Projeto da placa e fabricação só com ordem nova.

Fatos estabelecidos pelas fontes:

- Plaquinha de VRAM suspensa com 3× 6116 e espaço/trilhas para o quarto chip; alternativa de fábrica com 6264 único nos jumpers da placa-mãe.
- Conector da plaquinha com /Y3 do quarto chip já decodificado no pino 27; escrita da CPU no plano de atributos pela janela $9800–$9FFF sob a concessão /MS existente.
- MC6847 soqueteado, com precedente de placa no soquete sem fio nem pino levantado.
- Precedente PC-6001 de atributos por célula comandando os pinos de modo, inclusive INT/EXT.
- Nas ROMs novas, `COLOR2` já muda a paleta do texto globalmente; atributos refinam por célula.

Inferências do conceito:

- Texto + bloco-4 + paleta por célula com risco moderado; bloco-6 por célula depende da sincronização do circuito na fronteira da célula.
- Interposer como caminho preferencial de mecânica e elétrica, se a geometria do exemplar permitir.

## Decisões pendentes

1. Variante de memória: 4× 6116 ou 6264 + 6116.
2. Interposer do MC6847: sim ou não.
3. Escopo: só texto/bloco-4/paleta, ou incluir bloco-6 por célula.

## A conferir no exemplar

- Distância e orientação entre o conector da plaquinha de VRAM e o soquete do MC6847.
- Altura livre sob o teclado para a placa com o chip sobre ela.
- Temporização fina da concessão /MS e da fronteira da célula, para o latch de atributos.
