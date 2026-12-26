# VRAM2 três opções — integração final e publicação (26/12/2026)

Preparado por Marcelo Coelho Silva.

Integração das frentes lógica v2, layout e documentos, com publicação
no GitHub `vram2-mc-1000` e sincronização no Dropbox
`Doc/MC-1000/VRAM2/`. Nada comprado ou fabricado.

## Placar

- **Lógica v2 fechada** (`logica-v2/`): 174 componentes, 237 redes,
  907 pinos; simulação **86.499 casos, 0 falhas**; 3 GAL JEDEC
  verificados por enumeração exaustiva, **0 divergências**, checksums
  de fusíveis **CA672 / C11D7 / C91F3**. Suporte a ATF22V10 no XGecu
  T48 não verificável localmente — conferir no Xgpro antes de gravar.
- **Código 8 bits/256 por JP8/FMT8**: opções 1/3 fonte 256×8 = 2.048 B
  exatos ou 128×12; opção 2 dividida 256×6 ou 128×12, limite declarado
  da opção; 256×12 não cabe em 6116. Inverso pelo atributo (`INV_NF`);
  desligado compatível com o original.
- **Conformidade**: VRAM física 6264 + 6116 e MC6847 soqueteado na
  placa; só J1 (plaquinha suspensa) + J2 (interposer no soquete do
  MC6847) ligam à mãe; 2 KiB $9800–$9FFF para fonte + atributos, opção 2
  é a leitura literal; latch 74374 da porta $80 só sinalização,
  tratamento na VRAM2 via mux de modo/DD, nenhum tap direto com
  atributo/fonte ativos.
- **Layout NÃO fechou em 2 camadas** (`layout-final/`): netlist
  907 pinos/0 divergências; clearance/solder-mask/copper-edge/hole/
  dangling zero; **unconnected 237** (GND 33 + sinal 204 em ~120
  redes); silk_overlap 184, silk_over_copper 56, courtyards_overlap
  104, lib_footprint_issues 174. Sem Gerbers nem BOM finais. Gargalo:
  densidade geral, 174 comps/237 redes/907 pinos em 7.032 mm².

## Documentos atualizados/criados na raiz do projeto

- `PROJETO.md`, `ESTADO-E-DECISOES.md`, `README.md` — atualizados para
  a placa única três opções lógica v2, sem placeholders.
- `MANUAL-MONTAGEM-3OPCOES.md` — novo na raiz, a partir do rascunho de
  `docs-prep/` corrigido com as referências reais: JP5 MODE0, JP6
  MODE1, JP7 FONT_EN, JP8 FMT8, R201–R208 × R211–R218, população
  base/1/2 com 27 chips e opção 3 com 32, comandos e formatos de fonte
  (256×8, 256×6, 128×12). Correção sobre o rascunho: MAP só existe na
  opção 3; na opção 1 a janela mostra o U2 inteiro.

Crédito em tudo, só: "Preparado por Marcelo Coelho Silva."

## O que entra na publicação

GitHub `softwaremhacker-commits/vram2-mc-1000` (snapshot UTF-8) e
Dropbox `Doc/MC-1000/VRAM2/` (ZIPs + documentos soltos), com o mesmo
conteúdo:

- Raiz: todos os `.md` do projeto (README, PROJETO, ESTADO-E-DECISOES,
  MANUAL-MONTAGEM-3OPCOES, CONCEITO, CIRCUITO-ORIGINAL,
  ATRIBUTOS-PC6001, INTERPOSER,
  ESTUDO-FONTE-EXTERNA, MODOS-MC6847-128).
- `hardware/fonte-3opcoes/INTEGRACAO.md` (este relatório).
- `hardware/fonte-3opcoes/logica-v2/`: ESQUEMATICO-3OPCOES.md,
  VERIFICACAO-JEDEC.md, SIMULACAO.txt, BOM-LOGICA.csv, circuit_3op.py,
  sim_3op.py, gerar_bom.py, verificar_jedec_3op.py, gal-controle-a/b e
  gal-estado `.pld`/`.jed`.
- `hardware/fonte-3opcoes/layout-final/`: LAYOUT-3OPCOES.md,
  drc-report-3op.txt, netlist-check-3op.txt, scripts `.py`,
  melhor-estado-v2.kicad_pcb (idêntico a vram2-3op.kicad_pcb, md5
  449a1f8c9a3fcbdd5966fa8e37678754), vram2-3op.kicad_pro/.kicad_prl,
  vram2-3op.dsn.

Fora da publicação, declaradamente: `logica/` (v1 superada pela v2),
`layout-prep/`, `docs-prep/` (rascunhos promovidos), `base/` (cópia da
base), logs de rodada, `__pycache__`, e os KiCad intermediários de
layout (placement/routed de rodada — regeneráveis pelos scripts; o
melhor estado entra). A base anterior (`hardware/esquematico/`,
`geometria/`, `gabinete/`, `layout/`) já estava publicada e não foi
republicada nesta integração.

## Publicação e leitura de volta

Registro da publicação (commit, arquivos, tamanhos e hashes conferidos
na leitura de volta do GitHub e do Dropbox) na seção abaixo, preenchida
após a conferência. Publicação só é declarada com leitura de volta
batendo com o local.

- **GitHub publicado**: commit
  `69bc88fec6963e999be59cf4c7176865b20823d9` em `main`
  (https://github.com/softwaremhacker-commits/vram2-mc-1000/commit/69bc88fec6963e999be59cf4c7176865b20823d9),
  41 arquivos, 3.079.106 bytes. Leitura de volta: head conferido e
  tamanhos dos 41 arquivos batendo com o local, 0 divergências;
  conteúdo do manual lido de volta com crédito e estado corretos.
  Este relatório, atualizado com o registro, foi republicado em commit
  seguinte na mesma integração.
- **Dropbox sincronizado** em `Doc/MC-1000/VRAM2/`: `VRAM2.zip`
  (41 arquivos), `vram2-documentos.zip` (13), `vram2-hardware.zip`
  (29) e soltos `MANUAL-MONTAGEM-3OPCOES.md`, `README.md`, `PROJETO.md`
  (os dois últimos substituindo as versões anteriores). Leitura de
  volta por download com SHA-256 idêntico ao local em todos os
  arquivos; ZIPs remontados com este relatório final e relidos na
  mesma integração (hashes finais no relatório da integração).

## Decisão pendente de Marcelo

**Camadas do layout**: (a) **4 camadas**, mesmo contorno e mesma
altura — recomendada, fecha o gargalo de densidade com folga; ou
(b) manter 2 camadas com rodada fresca longa e incerta (horas de CPU,
sem garantia) e/ou via menor 0,5/0,25 mm + trilha 0,15 mm (regras a
conferir no fabricante). Sem essa decisão não há Gerbers/BOM finais.

Fabricação e compra só com aprovação expressa, depois da decisão de
camadas, das conferências no exemplar (cotas J1×J2, teto sob a tampa,
obstáculos sob braço/faixa, gênero/passo dos pinos) e das conferências
de osciloscópio no protótipo (amostragem de DD, fase do contador de
linha, glitch na fronteira da célula).

## Atualização 26/12/2026 — 4 camadas fechadas e publicação

A decisão pendente acima foi tomada: Marcelo insistiu em 2 camadas
(26/12/2026, 03:11), a rodada longa da v3 em 2 camadas não fechou
(170 unconnected) e em 26/12/2026, 07:07 ele decidiu **4 camadas**,
mesmo contorno em L 108×109 mm e mesma altura. O layout em
4 camadas **fechou**: layout v3 em **4 camadas fechado: DRC elétrico zero item a item** (clearance, hole_clearance, unconnected, solder_mask_bridge, copper_edge_clearance, track_dangling, via_dangling, via_diameter, annular_width, hole_near_hole e shorting_items — todos 0), netlist 837 pinos/0 divergências, 5.326 trilhas (F.Cu 1.444/In2.Cu 1.899/B.Cu 1.983) e 716 vias (228 GND); não elétricos declarados: silk_overlap 175, silk_over_copper 55, courtyards_overlap 95, lib_footprint_issues 160. Empilhamento: F.Cu sinal / In1.Cu plano GND / In2.Cu sinal / B.Cu sinal, pours GND em F.Cu/B.Cu; sinal 0,15 mm, clearance 0,127 mm, +5V 0,30 mm, copper-edge 0,30 mm; via padrão 0,45×0,20 mm, mínimo real 0,30×0,15 mm com anel 0,075 mm (3 vias). Placa final
`layout-4camadas/melhor-estado-4camadas.kicad_pcb`
(= `vram2-3op.kicad_pcb`, md5 `2a1d3cf36971e50908abebe7656ca782`).
Gerbers de 4 camadas gerados (`gerbers/`: F_Cu, In1_Cu, In2_Cu, B_Cu, máscaras, serigrafias, Edge_Cuts, furação e job), BOM (`bom-3op.csv`, 79 linhas, qty 160, mais `bom-base/opcao1/opcao2/opcao3.csv`) e pick-and-place (`pick-place-3op.csv` 160; topo 87, baixo 73), com renders SVG/PNG e `vram2-3op.pdf`, em `hardware/fonte-3opcoes/layout-4camadas/`. Ressalva pré-fabricação: a última ilha GND (R412-2) foi ligada por via 0,30×0,15 mm ao plano In1.Cu após rip-up/re-rota do Ap5, e essa via encosta na borda do pad (sobreposição ≈0,10 mm) — conferir tenting/máscara e a capacidade do fabricante para drill 0,15 mm/anel 0,075 mm antes de fabricar. As pastas
`layout-2camadas-longa/` e `layout-final/` ficam como histórico não
fechado. Nada comprado ou fabricado; fabricação só com aprovação
expressa, após conferências no exemplar.

Publicação desta atualização, em 26/12/2026:

- **GitHub** `softwaremhacker-commits/vram2-mc-1000`: commit
  `74a1741b21b98b926018624d27e7ebbb22bc8c52` em `main`
  (https://github.com/softwaremhacker-commits/vram2-mc-1000/commit/74a1741b21b98b926018624d27e7ebbb22bc8c52),
  62 arquivos (16.026.077 B): 5 documentos atualizados (README, PROJETO, ESTADO-E-DECISOES, MANUAL-MONTAGEM-3OPCOES e este INTEGRACAO) e 56 novos em `layout-4camadas/` (placa final,
  relatório, 19 scripts, DRC/netlist, 3 logs essenciais, Gerbers,
  BOMs, pick-and-place e renders). Fora, declaradamente:
  `__pycache__`, logs de rodada, intermediários KiCad e o duplicado
  `vram2-3op.kicad_pcb` (idêntico ao `melhor-estado-4camadas.kicad_pcb`,
  md5 `2a1d3cf36971e50908abebe7656ca782`); rascunhos de integração e
  inventário de publicação foram removidos após a integração, sem
  subir. Leitura de volta: árvore com 173 arquivos (117 + 56 novos),
  tamanhos e SHA dos 62 conferidos contra o local, 0 divergências.
  Este registro foi acrescentado em commit seguinte.
- **Dropbox** `Doc/MC-1000/VRAM2/`: `VRAM2.zip` substituído (83
  arquivos: 12 `.md` da raiz, INTEGRACAO, `logica-v3/` e
  `layout-4camadas/` publicado) e soltos `README.md`, `PROJETO.md` e
  `MANUAL-MONTAGEM-3OPCOES.md` substituídos, tamanhos conferidos na
  resposta do envio. Leitura de volta por download (SHA-256) e
  remoção dos dois ZIPs antigos da v2 (`vram2-documentos.zip`,
  `vram2-hardware.zip`) ficaram pendentes de aprovação no conector —
  executar na próxima aprovação; até lá os ZIPs antigos seguem na
  pasta e não devem ser usados (são da v2, superada).

Preparado por Marcelo Coelho Silva.
