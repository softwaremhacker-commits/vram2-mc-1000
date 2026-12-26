# VRAM2 — projeto da placa

Preparado por Marcelo Coelho Silva.

Data: 25/12/2026. Ordem de Marcelo (25/12/2026, 16h25): projetar a VRAM2
fisicamente compatível com a placa principal do MC-1000, substituindo a
plaquinha de VRAM, com 2 chips de memória e alojando o MC6847 nela.
Complemento (16h29): verificar se cabe dentro do gabinete.

Documentos do projeto:

- [hardware/esquematico/ESQUEMATICO.md](hardware/esquematico/ESQUEMATICO.md)
  — circuito completo, netlist pino a pino, equações das GALs
  (`gal-controle.pld`, `gal-estado.pld`).
- [hardware/geometria/GEOMETRIA.md](hardware/geometria/GEOMETRIA.md) +
  `geometria.svg` — cotas em planta e 14 conferências no exemplar.
- [hardware/gabinete/GABINETE.md](hardware/gabinete/GABINETE.md) +
  `pilha-alturas.svg` — cabimento no gabinete, pilha de alturas.
- [hardware/layout/LAYOUT.md](hardware/layout/LAYOUT.md) — placa KiCad,
  DRC, Gerbers, BOM, pick-place, renders.

## Arquitetura final

- **2 chips de memória**: 6264 de 8 KiB (dados da tela) + 6116 de 2 KiB
  (plano de atributos: quatro planos de 512 bytes, um atributo por célula
  32×16 no formato do NEC PC-6001, endereçado em paralelo por A′0–A′8).
- **MC6847 alojado na placa** em interposer: soquete torneado DIP-40 na
  face de cima, deslocado +2,54 mm em x e +2,54 mm em y dos 40 pinos
  torneados da face de baixo que entram no soquete original. O
  deslocamento diagonal é o que separa os furos e permite interpor o
  multiplexador nos pinos de modo. Pino quadrado é proibido.
- **Substitui a plaquinha**: 28 pinos torneados no footprint DIP-28 largo
  do conector original (U18), numa extremidade; a placa sai em L — faixa
  leste–oeste ligando U18 ao soquete do MC6847 (centros a 50,8 mm, mesma
  linha, pela réplica) e braço norte sobre a faixa da plaquinha original,
  onde moram memórias e lógica. Contorno: faixa 108×30 mm + braço
  48×79 mm, caixa total 108×109 mm.
- **Lógica**: 2× GAL22V10 (controle combinacional + estado da sequência
  mágica), 2× 74HCT157 (mux de modo atributo × porta $80), 74HCT245
  (acesso da CPU ao plano como RAM comum), 74HCT14 (atrasos). Latch de
  atributo 74HCT574 + 74HCT86 como footprint DNP para teste A/B de
  glitch na fronteira da célula. Família HCT obrigatória (níveis 74LS).
- **Liga/desliga**: jumper JP1 (desligado / ligado / AUTO) + sequência
  mágica no AUTO (escrever $A5, $5A, $A5, comando em $9FFF; comando
  $40 liga página 0, $50 página 2, $00 desliga). Nasce desligado: ao
  ligar, a máquina é a original com 8 KiB de VRAM.
- A11/A12 do 6264 reconstruídos dos /Y decodificados na placa-mãe
  (o conector só traz A′0–A′10); /WE atrasado ~100 ns para a escrita só
  começar com seleção assentada.

## Cabe no gabinete?

**Cabe, condicional — folga estimada de ≈6,3 mm** na configuração
recomendada (face inferior da placa a 7,0 mm acima da placa-mãe via
pinos torneados mais longos, soquetes torneados comuns): topo do
MC6847 e dos chips do braço a 16,7 mm acima da placa-mãe, contra teto
estimado de ≈23 mm sob teclado/tampa (faixa honesta 18–30 mm; nenhuma
fonte publica a cota interna). A placa do Trucco no soquete já prova
pilha de ≈14,8–17,3 mm fechando na posição do MC6847. A condição é uma
medida no exemplar: altura livre sob a tampa com plastilina
(GABINETE.md, conferência nº 1). Se o teto medido for menor que
18,2 mm, a tabela de limiares do GABINETE.md diz a construção:
perfil baixo (topo 15,0 mm), plano mais baixo, receptáculos sem corpo.
Passivos limitados a ≤6 mm acima da placa (eletrolítico em pé passaria
do MC6847).

## Estado do layout

Placement completo, netlist conferida pino a pino (416 pinos, 0
divergências), nenhuma trilha fora do contorno. Roteamento **parcial**:
restam 21 itens não conectados (GND 14, +5V 3, AT1 2, AT4 1, AT6 1) e
8 violações de clearance na fileira R101–R108 — gargalos exatos e
correções já preparadas nos scripts em LAYOUT.md. Gerbers gerados do
estado atual, **não fabricar** antes de: fechar roteamento/DRC,
conferências mecânicas no exemplar (cotas da réplica, teto do
gabinete, obstáculos, gênero dos pinos) e aprovação expressa.

JEDEC das GALs ainda não gerado: equações completas nos `.pld`, falta
compilador (galette/galasm/CUPL) e conferir suporte a ATF22V10 no
gravador XGecu T48.

## Decisões de Marcelo registradas

1. 2 chips de memória (6264 + 6116) — variante enxuta.
2. MC6847 alojado na VRAM2 (interposer), substituindo a plaquinha.
3. Compatibilidade física com a placa principal e cabimento no gabinete
   como requisitos do projeto.

Fabricação e compra só com aprovação expressa, depois das conferências
mecânicas no exemplar.

## Atualização 26/12/2026 — fechamento de roteamento

Rodada executada conforme preparado (R101–R108 horizontais, +5V
0,40 mm): clearance, solder-mask, hole e copper-edge zerados; restam
24 unconnected_items (11 redes de sinal AT/ATB/Dp2/nY3 + 12 itens de
zona GND), netlist 416 pinos 0 divergências. Não fechou em 2 camadas
no posicionamento atual; gargalo, tentativas e menor mudança que
fecha (4 camadas ou alargar/reposicionar no braço norte, decisão de
Marcelo) em hardware/layout/LAYOUT.md. JEDEC das duas GAL22V10 gerado
e verificado (hardware/esquematico/VERIFICACAO-JEDEC.md). Nada
comprado ou fabricado; fabricação depende das conferências mecânicas
no exemplar e de aprovação expressa.
