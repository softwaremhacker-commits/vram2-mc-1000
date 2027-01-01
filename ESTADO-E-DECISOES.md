# Estado e decisões

Preparado por Marcelo Coelho Silva.

## Estado em 31/12/2026 — otimização da lógica: seleção só COL32 + TA + flip-flop (vigente)

Pacotes 1 e 2 auditados implementados na lógica
(`hardware/fonte-3opcoes/logica-v3/`), por determinação de Marcelo:
seleção só pela porta COL32 e pela TA, flip-flop se necessário.
Estado anterior preservado em
`historico/pre-otimizacao-logica-2026-12-31/`. Nada fabricado,
comprado ou publicado. **Reroteamento concluído em 31/12/2026**
(frente de layout, a pedido dele): placa de 4 camadas fechada com
DRC elétrico zero (netlist 734 pinos/0 divergências, unconnected 0,
dangling 0; 5.413 trilhas, 780 vias), Gerbers/BOM/pick-place/
renders/PDF regenerados em `hardware/fonte-3opcoes/layout-4camadas/`
(detalhe em `LAYOUT-V3-4CAMADAS.md`).

- **Nenhum jumper**: JP2/JP3/JP5/JP6/JP8 obsoletos removidos;
  JP1/JP7 substituídos pelos flip-flops `ATTR_Q`/`FONT_Q` da GAL de
  estado (`ATTR_EN`/`FONT_EN` diretos; TXH/RH/CH/MCS pela COL32
  independem deles; perde-se o forçado de bancada); JP4 substituído
  por AS80 direto (A/S por célula é da TA; perde-se A/S pelo bit 7
  sem atributo). Pull-downs de jumper removidos.
- **GALs**: decodes TXH/RHCH/MCS/ATTR_EFF e FONT_SEL (sem buffers)
  na GAL B direto da COL32+TA; A9/A10_NF e CLK574 na GAL A; REGION
  dentro da GAL de estado (bits PG/MAP extintos não são mais
  armazenados). Saem U31/U32 e, pelos gates que sobraram,
  U24/U25/U26/U27/U28/U29 (XOR restantes num único U10, PHASE_EFF
  interno à GAL B). U41 removido (MCS_CSS/MCS_GM0 do U36 direto no
  U39, S=MCS; rede GM_FORCE extinta). Resistores FONT/AT fundidos
  (FONT=AT mesma rede, um pull-down por bit).
- **Graus**: U12 6116 70 ns; GAL B ATF22V10C-7, GAL A/estado
  ATF22V10C-10; caminho crítico 74ACT TI (muxes, 151/153, latch,
  XOR), restante 74HCT TI declarado (245, 161, Schmitt dos RC).
- **Placar**: **121 componentes, 190 redes, 734 pinos** (720
  ligados; era 176/242/955 — delta −55/−52/−221), 117 populados,
  27 chips U; simulação **213.584 casos, 0 falhas** (era 199.835);
  JEDEC por enumeração A 1.024 + B 4.096 + estado 8.192 = 13.312,
  0 divergências; checksums **C9701 / C9D7C / C7321**. Temporização
  estimada no esquemático (DDc ~345 ns nominal, TABG→CSS/GM
  ~110 ns, FONT_SEL um nível de GAL −7); osciloscópio confirma.
- **Pendentes**: conferências no exemplar e osciloscópio das fases;
  fabricação, compra e publicação só com aprovação expressa.

## Estado em 31/12/2026 — reconstrução dos híbridos: TXH + MCS + RHy + CHy (histórico, lógica superada pela otimização acima)

Especificação vigente dos modos híbridos, aprimorada por Marcelo em
30–31/12/2026 sobre a revisão de 28/12/2026 (seção seguinte, histórico
datado). **GR8, HGR8 e MCS8 estão extintos** — os nomes só aparecem
como histórico datado. Codificação na COL32 (porta `$80`; bits
A/G, A/S, INT/EXT, GM2, GM1, GM0, CSS, /BANK):

| COL32 | Modo | Comportamento |
|---|---|---|
| `%010xxx1x` (66, ou 67 com /BANK=1) | **TXH** | SG4 com CSS=1: modo e INV célula a célula do atributo em `$9E00–$9FFF`; inalterado |
| `%100xxxxx` | gráficos normais | CG/RG originais, GM e CSS da COL32 |
| `%101xxxxx` | **MCS** | 2 bits da TABG por byte de tela (1.536 B em `$9800–$9DFF` na tela de 6 KiB): 1º bit CG6/RG6, 2º bit paleta 1/2 — `00` CG6 paleta 1, `01` CG6 paleta 2, `10` RG6 paleta 1, `11` RG6 paleta 2; GM forçado `110` (CG6) ou `111` (RG6), GM/CSS da COL32 ignorados |
| `%110xxxxx` | **RHy** (RH1/RH2/RH3/RH6) | GM da COL32 como nos RG (`001`/`011`/`101`/`111`); paleta (CSS) por 1 bit da TABG por byte de tela |
| `%111xxxxx` | **CHy** (CH1/CH2/CH3/CH6) | GM da COL32 como nos CG (`000`/`010`/`100`/`110`); paleta (CSS) por 1 bit da TABG por byte de tela |

CHy/RHy são numerados na mesma sequência dos CG/RG. A TABG (tabela de
atributos gráficos) mora no início da área de glifos `$9800–$9DFF` e a
sobrescreve por desenho — voltar ao texto externo/TXH exige recompor
os glifos; os atributos do TXH em `$9E00–$9FFF` ficam intactos. Tamanho
da TABG nos CHy/RHy = bytes de tela ÷ 8 (CH1/RH1 128 B, CH2 256 B,
RH2 192 B, CH3/RH3 384 B, CH6/RH6 768 B).

- **Delta de hardware**: mesma BOM e mesma população da revisão de
  28/12/2026 (2 chips de VRAM, U1 6264 + U12 6116); mudam só a
  programação da GAL e 2 redes, sem mudar a BOM.
- **Consequências registradas**: os checksums de GAL e o placar de
  simulação da seção de 28/12/2026 valem para aquela codificação, não
  para esta; a placa fechada em 29/12/2026 idem — o reroteamento das
  2 redes e os novos checksums/simulação são das frentes de
  lógica/layout, e nada se fabrica a partir dos Gerbers da codificação
  anterior para esta especificação. Nada fabricado, comprado ou
  publicado.
- **Software**: comandos híbridos só nas ROMs B e C, erro limpo em A e
  T; desenho da API em `API-HIBRIDOS-ROM-BC-DESENHO.md`, aguardando
  aprovação de Marcelo — nada remontado.
- **Referência de modos**: `manuais/modos-video-mc1000.png` já traz a
  codificação vigente (TXH/MCS/RHy/CHy); é só para os manuais, sem
  postar.

## Estado em 28/12/2026 — TXH + mapa glifos/atributos no U12 + GR8/HGR8/MCS8, 2 chips (histórico, superado em 31/12/2026)

Três especificações de Marcelo em 28/12/2026, implementadas localmente
sobre a revisão fechada de 26/12/2026 (preservada em
`historico/pre-txh-2026-12-28/`; estado intermediário TXH sem o mapa
novo em `historico/pre-mapa-2026-12-28/`). Nada fabricado, comprado ou
publicado. Detalhe em
`hardware/fonte-3opcoes/logica-v3/ESQUEMATICO-3OPCOES.md`.

- **TXH**: no SG4 da COL32 (A/G=0, A/S=1, INT/EXT=0), CSS=1 ativa o
  modo híbrido — pinos de modo do MC6847 célula a célula da tabela de
  atributos, INV pelo bit 0 do atributo, bit 7 do caractere sem efeito
  sobre o INV. CSS=0 no SG4 e demais modos: comportamento anterior.
  Decode `TXH=/AG80·AS80·/IE80·CSS80` só com portas reserva (U31/U32),
  TXH na GAL B pino 13; ignora JP1 e o bit de atributo do comando
  mágico; saída combinacional, sem estado residual. Programa antigo em
  SG4 deve limpar CSS para o SG4 comum.
- **Mapa novo**: glifos 128×12 = 1.536 B em `$9800–$9DFF` e atributos
  nos últimos 512 B `$9E00–$9FFF`, um plano só, os dois no último chip
  de 2 KiB (U12). Fonte sai do U2 (256×8 extinto, JP8 obsoleto), quatro
  planos viram um (JP2/JP3 obsoletos), modos JP5/JP6 extintos, bits
  PG/MAP do comando mágico ignorados. Atributo e glifo no mesmo chip
  leem em fases (latch U8 captura ~150 ns, PHASE_EFF troca o mux de
  endereço do U12 ~240 ns, DDc ~340–370 ns), reutilizando gates
  reserva; código no chip de tela em paralelo com a fase atributo.
  Tela gráfica de 6 KiB não sobrescreve mais a fonte; código em /Y2
  também usa fonte externa.
- **2 chips adotados** (autorização de 28/12/2026: facilitar): U1 6264 fornece 6 KiB de tela `$8000–$97FF` e U12 6116 os
  2 KiB de glifos/atributos; saem U2 6116 e o 245 U21, entram 9 SOIC dos modos
  gráficos e um soquete DIP-24.
- **GR8**: gráfico A/G=1 com bits A/S,INT/EXT=10 — CSS (paleta) por
  um bit da TABG `$9800–$9AFF` (768 B, 1 bit por byte de tela de
  6 KiB, bit = índice&7), sobrescrevendo os glifos por desenho
  (recarregar a fonte ao voltar ao texto externo/TXH); sobra
  `$9B00–$9DFF`, atributos `$9E00–$9FFF` intactos. GR8 mantém o GM
  da COL32 com paleta pela TABG; HGR8 (11) fixa RG6 (GM=`111`) e o
  bit da TABG seleciona entre as paletas do RG6.
  MCS8 (01): dois bits da TABG por byte lido (byte TABG = 4 bytes
  lidos, 1.536 B `$9800–$9DFF` na tela de 6 KiB), par
  00=CG6 paleta 1, 01=CG6 paleta 2, 10=RG6 paleta 1, 11=RG6
  paleta 2 (GM `011`/`111`, CSS 0/1); TABG sobrescreve os glifos,
  atributos intactos. Nove SOIC novos no total dos modos gráficos.
- **Placar da lógica**: 176 componentes, 242 redes, 955 pinos,
  população única (DNP só R305–R308); simulação **167.054 casos, 0
  falhas**; JEDEC verificado por enumeração A 4.096 + B 4.096 + estado
  65.536, 0 divergências; checksums **C76C7 / CA20C / C91F3**.
- **Placa**: **fechou em 29/12/2026** pela opção 3 de Marcelo
  (ajuste maior de posicionamento): annealing dos 31 SOIC, Freerouting
  24 passes, reparos A* e negotiated congestion da EXEC. DRC elétrico
  zero, netlist 955/0, 5.947 trilhas/776 vias, Gerbers/BOM/pick-place
  regenerados em `layout-4camadas/`, sem mudar a BOM. Detalhe no
  `LAYOUT-V3-4CAMADAS.md` e em `rodada-opcao3-a/fechar2/`. O relato
  abaixo é o estado anterior ao fechamento.
  O placement recebido dos SOIC novos era fisicamente inválido (coluna
  oeste com espaçamento de 7 mm sobrepunha corpos/pads SOIC-16 e U41
  saía do contorno); com a autorização de Marcelo de 28/12/2026
  20:33, U33–U41 e C43–C51 foram reposicionados em vagas reais
  (`common_3op.py`: U33 ex-U21, U34/U35/U38 no topo da área ex-U2,
  U36 oeste sob o U12, U37/U39 leste baixo, U40/U41 faixa norte).
  Netlist da placa **955 pinos, 0 divergências**. Melhor estado
  incremental (`layout-4camadas/inc-astar-seq.kicad_pcb`, também em
  `vram2-3op.kicad_pcb`): **205 conexões abertas** (GND 40, +5V 32,
  sinal 133) em 105 redes, DRC com clearance 8, copper-edge 1,
  sliver 2, unconnected 242 (restante silk/courtyard/lib). Sem
  Gerbers, BOM de placa ou pick-place novos — não fabricar.
  Freerouting 1.9 completo (60 e 40 passes) foi morto duas vezes por
  restart do ambiente antes de gerar o SES; 2.1 não terminou o
  pass 1 em >12 min. A* sequencial com checkpoint por conexão é a
  rota retomável (`astar_delta.py`, `inc_transform.py`,
  `rip_under_new.py`, `slot_search.py`); fusão paralela em três
  partes gerou 499 clearances e foi descartada
  (`inc-merge-conflitos.kicad_pcb`). Placa fechada anterior no
  histórico pré-TXH.
- **Decisões pendentes**: remover ou manter os headers obsoletos
  JP2/JP3/JP5/JP6/JP8 numa próxima revisão; conferências no exemplar e
  osciloscópio das fases no protótipo; fabricação/compra/publicação só
  com aprovação expressa.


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
[MANUAL-MONTAGEM-3OPCOES.md](MANUAL-MONTAGEM-3OPCOES.md).
Nada comprado ou fabricado.

Placar, sem maquiagem:

- **Lógica v3 fechada**: 160 componentes, 210 redes, 837 pinos
  (v2: 174/237/907 — delta −14/−27/−70); simulação **93.368 casos, 0
  falhas** (`logica-v3/SIMULACAO.txt`); 3 GAL22V10 com JEDEC verificado
  por enumeração exaustiva, **0 divergências**, checksums de fusíveis
  **C85D0 / C9E4E / C91F3**. Suporte a ATF22V10 no gravador XGecu T48
  não verificável localmente — conferir no Xgpro antes de gravar.
- **Partição 4+2+2, população única**: U1 fornece 4 KiB de tela
  ($8000–$8FFF, /Y0+/Y1; 6264 DIP-28 metade, A12=GND — 6232 raro,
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
  aparece como peça rara sem pinagem DIP-28 garantida; o chip de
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
   108×109 mm, mesma altura. O layout fechou (DRC elétrico zero,
   Gerbers/BOM/pick-and-place gerados). Fabricação continua só com
   aprovação expressa, após conferências no exemplar e conferência da
   via do R412-2 e do drill 0,15 mm/anel 0,075 mm com o fabricante.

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

## Premissa de montagem — 28/12/2026

Decisão de Marcelo, esclarecida no mesmo dia: montagem híbrida.
As placas serão montadas em casa, mas o que já puder vir montado
junto à confecção da placa será bem-vindo. Premissa vigente para
VRAM2, VRAM2-HDL, PEN1000 e PL48: serviço de montagem SMT do
fabricante da placa para o que ele montar bem — inclusive
encapsulamentos difíceis à mão, declarado caso a caso — e o restante
montado em casa, com encapsulamentos soldáveis e inspecionáveis à
mão, ferro e lupa. QFN continua desfavorecido para bancada, mas pode
entrar se vier montado de fábrica, com aprovação dele; BGA e peças
que exijam refluxo em casa ficam fora, salvo decisão expressa.
Opções de montagem declaradas nas BOMs devem refletir isso.
