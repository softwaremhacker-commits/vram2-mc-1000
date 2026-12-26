# Estado e decisões

Preparado por Marcelo Coelho Silva.

## Estado em 26/12/2026 — placa única, três opções, lógica v3 (partição 4+2+2)

Conceito nomeado e especificado em 25/12/2026 e projetado no mesmo dia;
ainda em 25/12/2026, estudo da fonte externa e ordem de Marcelo de
incorporar as três opções numa placa só, com a revisão v2 de código de
8 bits/256 (23h54). Em 26/12/2026, decisão de insistir em 2 camadas
(03:11) e partição 4+2+2 (03:13), incorporada na **lógica v3** com a
alocação (b) — atributo na extensão, fonte no segundo chip em modo
texto. A rodada longa do layout v3 em 2 camadas não fechou (170
unconnected) e em 26/12/2026, 07:07 Marcelo decidiu passar o PCB
para **4 camadas**, mesmo contorno e mesma altura; o layout em
4 camadas fechou com DRC elétrico zero e Gerbers/BOM/pick-and-place
gerados. Ver [PROJETO.md](PROJETO.md),
[MANUAL-MONTAGEM-3OPCOES.md](MANUAL-MONTAGEM-3OPCOES.md). Nada comprado ou fabricado.

Placar, sem maquiagem:

- **Lógica v3 fechada**: 160 componentes, 210 redes, 837 pinos
  (v2: 174/237/907 — delta −14/−27/−70); simulação **93.368 casos, 0
  falhas** (`logica-v3/SIMULACAO.txt`); 3 GAL22V10 com JEDEC verificado
  por enumeração exaustiva, **0 divergências**, checksums de fusíveis
  **C85D0 / C9E4E / C91F3**. Suporte a ATF22V10 no gravador XGecu T48
  não verificável localmente — conferir no Xgpro antes de gravar.
- **Partição 4+2+2, população única**: U1 fornece 4 KiB de tela
  ($8000–$8FFF, /Y0+/Y1; 6264 DIP-28 metade, A12=GND — 6232 raro/caro,
  sem DIP-28 padrão); U2 6116 2 KiB de tela ($9000–$97FF, /Y2) guardando
  a fonte externa em modo texto; U12 6116 2 KiB de extensão
  ($9800–$9FFF, /Y3), não lido pelo MC6847, com a tabela de atributos
  em 4 planos de 512 B. Os três chips e toda a lógica sempre populados
  (29 chips U, 156 componentes populados; único DNP: preset alternativo
  R305–R308). Opção 3 = arquitetura base; opções 1/2 por JP5/JP6
  (00 base, 01 um-ou-outro, 10 plano único, 11 completo); dividida
  física e MAP extintos (bit 2 do comando aceito e ignorado).
- **Alocação (b)**: código (U1) + atributo (U12) + linha da fonte (U2)
  lidos em paralelo, sem fases, DDc a ~200–230 ns; atributo também em
  modo gráfico com tela de 6 KiB. Declarado: tela gráfica além de
  4 KiB sobrescreve a fonte (recarregar ao voltar ao texto); célula
  alfa-externa com código em /Y2 ($9000–$97FF) sem fonte externa, cai
  para o byte de código.
- **Código 8 bits/256 por JP8/FMT8 em todos os modos**: shunt = 256×8
  = 2.048 B exatos, sem shunt = 128×12; 256×6 extinto; 256×12 =
  3.072 B não cabe em 6116. Inverso pelo atributo; fonte/atributo
  desligados, comportamento original.
- **Conformidade**: VRAM física (U1+U2+U12) e MC6847 soqueteado (J2S)
  na placa; ligação com a mãe só por J1 (plaquinha suspensa) e J2
  (interposer no soquete do MC6847); latch 74374 da porta $80 só
  sinalização, tratamento na VRAM2 por mux de modo/DD, nenhum tap
  direto com atributo/fonte ativos; altura estimada 16,7 mm com folga
  estimada de ≈6,3 mm, condicional às conferências no exemplar.
- **Layout v3 em 4 camadas fechado** (decisão de Marcelo,
  26/12/2026, 07:07, depois de insistir em 2 camadas às 03:11 e de a
  rodada longa não fechar: 170 unconnected, DRC elétrico zero nos
  demais itens, netlist 837 pinos/0 divergências, sem Gerbers/BOM
  finais — `hardware/fonte-3opcoes/layout-2camadas-longa/LAYOUT-V3-2CAMADAS.md`).
  Mesmo contorno em L 108×109 mm (7.032 mm²), mesma altura (topo
  estimado 16,7 mm, folga ≈6,3 mm), componentes nas duas faces.
  Empilhamento: F.Cu sinal / In1.Cu plano GND / In2.Cu sinal / B.Cu sinal, pours GND em F.Cu/B.Cu; sinal 0,15 mm, clearance 0,127 mm, +5V 0,30 mm, copper-edge 0,30 mm; via padrão 0,45×0,20 mm, mínimo real 0,30×0,15 mm com anel 0,075 mm (3 vias). Placar: layout v3 em **4 camadas fechado: DRC elétrico zero item a item** (clearance, hole_clearance, unconnected, solder_mask_bridge, copper_edge_clearance, track_dangling, via_dangling, via_diameter, annular_width, hole_near_hole e shorting_items — todos 0), netlist 837 pinos/0 divergências, 5.326 trilhas (F.Cu 1.444/In2.Cu 1.899/B.Cu 1.983) e 716 vias (228 GND); não elétricos declarados: silk_overlap 175, silk_over_copper 55, courtyards_overlap 95, lib_footprint_issues 160. Placa final
  `melhor-estado-4camadas.kicad_pcb` (= `vram2-3op.kicad_pcb`, md5
  `2a1d3cf36971e50908abebe7656ca782`). Gerbers de 4 camadas gerados (`gerbers/`: F_Cu, In1_Cu, In2_Cu, B_Cu, máscaras, serigrafias, Edge_Cuts, furação e job), BOM (`bom-3op.csv`, 79 linhas, qty 160, mais `bom-base/opcao1/opcao2/opcao3.csv`) e pick-and-place (`pick-place-3op.csv` 160; topo 87, baixo 73), com renders SVG/PNG e `vram2-3op.pdf`, em `hardware/fonte-3opcoes/layout-4camadas/`. Ressalva pré-fabricação: a última ilha GND (R412-2) foi ligada por via 0,30×0,15 mm ao plano In1.Cu após rip-up/re-rota do Ap5, e essa via encosta na borda do pad (sobreposição ≈0,10 mm) — conferir tenting/máscara e a capacidade do fabricante para drill 0,15 mm/anel 0,075 mm antes de fabricar. Histórico: o
  layout da v2 não fechou em 2 camadas (237 unconnected); o da v3 em
  2 camadas também não (170) — os dois são registro, não placa
  fabricável.

Fatos estabelecidos pelas fontes:

- Plaquinha de VRAM suspensa com 3× 6116 e espaço/trilhas para o quarto
  chip; alternativa de fábrica com 6264 único nos jumpers da placa-mãe.
- Conector da plaquinha é footprint compacto tipo DIP-28 numa
  extremidade, com /Y3 do quarto chip já decodificado no pino 27;
  escrita da CPU pela janela $8000–$9FFF sob a concessão /MS existente
  (fonte em $9000–$97FF, atributo em $9800–$9FFF).
- MC6847 soqueteado, com precedente de placa no soquete sem fio nem pino
  levantado. Centros U18 × U19 a 50,8 mm na mesma linha (boardview da
  réplica, não validado — hipótese a conferir no exemplar).
- Precedente PC-6001 de atributos por célula comandando os pinos de
  modo, inclusive INT/EXT. Nas ROMs novas, `COLOR2` já muda a paleta do
  texto globalmente; atributos refinam por célula.
- O flip-flop da placa-mãe só sinaliza valores à VRAM2, que os trata
  antes do MC6847 — o limite de 7 bits/128 caracteres da ligação
  original não é limite do chip nem da VRAM2 (correção de Marcelo,
  26/12/2026).
- Precedente Lowerkit (remake do Zippster para CoCo 2/Dragon,
  thezippsterzone.com/2018/05/09/mc6847-external-character-rom-1):
  fonte externa de 2.048 B/128 caracteres (stride 16) em EPROM, contador
  de linha dedicado em CPLD e placa no soquete do MC6847, funcionando em
  hardware real. Lições para a VRAM2: (1) compatibilidade "all-caps"
  (programa antigo esperando maiúscula invertida da fonte interna) aqui
  é por software — fonte em RAM programável com mapa compatível carregado
  e inverso pelo atributo, sem hardware novo; (2) banco de fonte por DIP
  não se adota — a fonte inteira mora no U2 (256×8/128×12) e troca é
  recarga por software, com 4 planos de atributo; (3) contador de linha
  como bloco dedicado confirmado em hardware — a VRAM2 já tem o U11
  74HCT161, fase segue para o osciloscópio. Não se aplica: EPROM fixa ×
  RAM programável, Lowerkit sem atributos, 128 × 256 caracteres.
- Não há SRAM 4K×8 DIP-28 padrão na família 6116/6264/62256: o 6232
  aparece como peça rara/cara sem pinagem DIP-28 garantida; o chip de
  4 KiB concreto é o 6264 usando metade (busca de 26/12/2026 registrada
  em `logica-v3/ESQUEMATICO-3OPCOES.md` §3).

## Decisões de Marcelo (25–26/12/2026)

1. **VRAM e MC6847 físicos na VRAM2**, substituindo a plaquinha suspensa,
   ligados à mãe só pelos conectores originais dos dois; 2 KiB extras
   para fonte externa e tabela de atributos com modos alternados célula
   a célula.
2. **Três opções numa placa só**, como opções de montagem: 1
   um-ou-outro, 2 dividida (v2), 3 terceiro 6116; mais o modo base só
   atributos. Na v3 a opção 3 é a arquitetura base e as opções 1/2 são
   configuração por JP5/JP6, com população única.
3. **Código de 8 bits/256** com a fonte externa ativa, formato por
   JP8/FMT8, inverso pelo atributo, desligado compatível com o original.
4. **Compatibilidade física e cabimento no gabinete** como requisitos —
   cabe, condicional, folga estimada de ≈6,3 mm (`hardware/gabinete/`).
5. **Insistir em 2 camadas** (26/12/2026, 03:11) — recusou 4
   camadas; decisão superada pelo item 7.
6. **Partição 4+2+2** (26/12/2026, 03:13): três chips de VRAM, um
   fornecendo 4 KiB, o segundo 2 KiB e o terceiro 2 KiB de extensão
   não lido pelo MC6847. Alocação adotada na lógica v3 (análise em
   `logica-v3/ESQUEMATICO-3OPCOES.md` §2): atributo na extensão, fonte
   no segundo chip em modo texto.
7. **4 camadas** (26/12/2026, 07:07), depois de o layout v3 não
   fechar em 2 camadas (170 unconnected): mesmo contorno em L
   108×109 mm, mesma altura. O layout fechou (DRC elétrico zero, Gerbers/
   BOM/pick-and-place gerados). Fabricação continua só com aprovação
   expressa, após conferências no exemplar, conferência da via do
   R412-2 e do drill 0,15 mm/anel 0,075 mm com o fabricante.

Decisões de desenho do projeto (reversíveis por jumper): liga/desliga
por JP1 (atributos) e JP7 (fonte) + sequência mágica no AUTO, nasce
desligado; modo por JP5 MODE0/JP6 MODE1; formato por JP8 FMT8; FONT =
FIO sempre por R211–R218 (R201–R208 da v2 eliminados); latch de
atributo U8 sempre populado; preset do contador de linha 0000 por
R301–R304 (R305–R308 DNP, único DNP da placa).

## Pendências

- Layout em 4 camadas fechado (DRC elétrico zero, Gerbers/BOM/
  pick-and-place gerados em `hardware/fonte-3opcoes/layout-4camadas/`);
  os layouts em 2 camadas (v2: 237 unconnected; v3: 170) são
  histórico superado. Ressalva pré-fabricação: a última ilha GND (R412-2) foi ligada por via 0,30×0,15 mm ao plano In1.Cu após rip-up/re-rota do Ap5, e essa via encosta na borda do pad (sobreposição ≈0,10 mm) — conferir tenting/máscara e a capacidade do fabricante para drill 0,15 mm/anel 0,075 mm antes de fabricar.
- Conferências no exemplar antes de fabricar: geometria
  conector×soquete (cotas J1×J2 e centros U18×U19, gênero/passo
  dos pinos torneados, pino quadrado proibido no interposer),
  altura sob o teclado/tampa (plastilina; topo estimado 16,7 mm,
  folga estimada ≈6,3 mm), obstáculos na face de baixo sob
  faixa/braço na altura dos SOIC, caixa do RF, marcação/orientação
  do MC6847 contra a serigrafia do soquete J2S, altura dos shunts
  JP5–JP8 contra MC6847/teclado.
- Osciloscópio no protótipo: amostragem de DD pelo MC6847, fase do
  contador de linha (RP × /HS), primeira célula pós-/MS, glitch de
  modo/fonte na fronteira da célula (inclusive /Y1→/Y2 em tela mista),
  atrasos RC reais.
- Conferir suporte a ATF22V10/GAL22V10 no Xgpro do XGecu T48 e o reset
  de power-up dos registradores das GALs.
- Publicação 4 camadas em 26/12/2026: GitHub commit
  `74a1741b21b98b926018624d27e7ebbb22bc8c52` (62 arquivos, leitura de
  volta 0 divergências; registro em
  `hardware/fonte-3opcoes/INTEGRACAO.md`) e Dropbox
  `Doc/MC-1000/VRAM2/` com `VRAM2.zip` novo (83 arquivos) e
  README/PROJETO/MANUAL soltos atualizados. Pendentes de aprovação
  no conector: leitura de volta do Dropbox por download (SHA-256) e
  remoção dos ZIPs antigos da v2 (`vram2-documentos.zip`,
  `vram2-hardware.zip`) — não usar os antigos.
- Fabricação e compra só com aprovação expressa.

Preparado por Marcelo Coelho Silva.
