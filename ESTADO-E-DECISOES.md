# Estado e decisões

Preparado por Marcelo Coelho Silva.

## Estado em 26/12/2026 — placa única, três opções, lógica v2

Conceito nomeado e especificado em 25/12/2026 e projetado no mesmo dia;
ainda em 25/12/2026, estudo da fonte externa e ordem de Marcelo de
incorporar as três opções numa placa só, por população/jumpers, com a
revisão v2 de código de 8 bits/256 (23h54). Integração e publicação em
26/12/2026 (`hardware/fonte-3opcoes/INTEGRACAO.md`). Ver
[PROJETO.md](PROJETO.md), [MANUAL-MONTAGEM-3OPCOES.md](MANUAL-MONTAGEM-3OPCOES.md). Nada comprado ou fabricado.

Placar, sem maquiagem:

- **Lógica v2 fechada**: 174 componentes, 237 redes, 907 pinos;
  simulação **86.499 casos, 0 falhas** (`logica-v2/SIMULACAO.txt`);
  3 GAL22V10 com JEDEC verificado por enumeração exaustiva,
  **0 divergências**, checksums de fusíveis **CA672 / C11D7 / C91F3**.
  Suporte a ATF22V10 no gravador XGecu T48 não verificável localmente —
  conferir no Xgpro antes de gravar.
- **Código 8 bits/256 por JP8/FMT8**: opções 1/3 fonte 256×8 = 2.048 B
  exatos ou 128×12; opção 2 dividida 256×6 ou 128×12 (limite declarado
  da opção); 256×12 = 3.072 B não cabe em 6116. Inverso pelo atributo
  (`INV_NF`); fonte/atributo desligados, comportamento original.
- **Conformidade**: VRAM física 6264 + 6116 (U1/U2, U12 só na opção 3) e
  MC6847 soqueteado (J2S) na placa; ligação com a mãe só por J1
  (plaquinha suspensa) e J2 (interposer no soquete do MC6847); 2 KiB
  $9800–$9FFF para fonte + atributos (opção 2 é a leitura literal);
  latch 74374 da porta $80 só sinalização, tratamento na VRAM2 por mux
  de modo/DD, nenhum tap direto com atributo/fonte ativos.
- **Layout NÃO fechou em 2 camadas**: netlist 907 pinos/0 divergências;
  clearance/solder-mask/copper-edge/hole/dangling zero; **unconnected
  237** (GND 33 + sinal 204 em ~120 redes); silk_overlap 184,
  silk_over_copper 56, courtyards_overlap 104, lib_footprint_issues 174.
  Sem Gerbers nem BOM finais. Gargalo: densidade geral
  (174 comps/237 redes/907 pinos em 7.032 mm²).

Fatos estabelecidos pelas fontes:

- Plaquinha de VRAM suspensa com 3× 6116 e espaço/trilhas para o quarto
  chip; alternativa de fábrica com 6264 único nos jumpers da placa-mãe.
- Conector da plaquinha é footprint compacto tipo DIP-28 numa
  extremidade, com /Y3 do quarto chip já decodificado no pino 27;
  escrita da CPU no plano de atributos/fonte pela janela $9800–$9FFF sob
  a concessão /MS existente.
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

## Decisões de Marcelo (25–26/12/2026)

1. **VRAM e MC6847 físicos na VRAM2**, substituindo a plaquinha suspensa,
   ligados à mãe só pelos conectores originais dos dois; 2 KiB extras
   para fonte externa e tabela de atributos com modos alternados célula
   a célula.
2. **Três opções numa placa só**, por população/jumpers, como opções de
   montagem: 1 um-ou-outro, 2 dividida (leitura literal da
   especificação), 3 terceiro 6116; mais o modo base só atributos.
   Base/1/2 mesma população (27 chips); opção 3 com 32 chips.
3. **Código de 8 bits/256** com a fonte externa ativa, formato por
   JP8/FMT8, inverso pelo atributo, desligado compatível com o original.
4. **Compatibilidade física e cabimento no gabinete** como requisitos —
   cabe, condicional, folga estimada de ≈6,3 mm (`hardware/gabinete/`).

Decisões de desenho do projeto (reversíveis por jumper/DNP): liga/desliga
por JP1 (atributos) e JP7 (fonte) + sequência mágica no AUTO, nasce
desligado; modo por JP5 MODE0/JP6 MODE1; formato por JP8 FMT8; seleção
da fonte por 0 Ω R201–R208 × R211–R218, nunca os dois conjuntos; latch
de atributo U8 sempre populado; preset do contador de linha 0000 por
R301–R304 (R305–R308 DNP).

## Pendências

- **Decisão de Marcelo — camadas do layout**: (a) 4 camadas, mesmo
  contorno/altura — recomendada; ou (b) 2 camadas com rodada longa incerta
  e/ou via menor. Sem essa decisão não há Gerbers/BOM finais.
- Conferências no exemplar antes de fabricar: cotas J1×J2 e centros
  U18×U19, teto sob a tampa (plastilina), obstáculos sob faixa/braço
  (18 SOIC na face de baixo), caixa do RF, gênero/passo dos pinos
  torneados, altura dos shunts.
- Osciloscópio no protótipo: amostragem de DD pelo MC6847, fase do
  contador de linha (RP × /HS), primeira célula pós-/MS, glitch de
  modo/fonte na fronteira da célula, atrasos RC reais.
- Conferir suporte a ATF22V10/GAL22V10 no Xgpro do XGecu T48 e o reset
  de power-up dos registradores das GALs.
- Fabricação e compra só com aprovação expressa.

Preparado por Marcelo Coelho Silva.
