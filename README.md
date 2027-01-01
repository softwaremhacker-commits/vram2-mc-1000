# VRAM2 — placa de VRAM com atributos e fonte externa para o CCE MC-1000

Preparado por Marcelo Coelho Silva.

**Vigente em 31/12/2026 — lógica otimizada, sem jumpers:** híbridos
TXH (`%010xxx1x`, 66/67), MCS (`%101xxxxx`), RHy (`%110xxxxx`,
RH1/2/3/6) e CHy (`%111xxxxx`, CH1/2/3/6), gráficos normais em
`%100xxxxx`; GR8, HGR8 e MCS8 estão extintos (só como histórico
datado). Seleção só pela porta COL32 e pela TA, com flip-flops
`ATTR_Q`/`FONT_Q` na GAL de estado — nenhum jumper (JP1–JP8 fora).
Mapa: tela de 6 KiB `$8000–$97FF` num 6264 (U1) e glifos 128×12
`$9800–$9DFF` + atributos `$9E00–$9FFF` num 6116 de 70 ns (U12) —
2 chips de VRAM. Placar: 121 componentes, 190 redes, 734 pinos,
27 chips; simulação de 213.584 casos, 0 falhas; placa de 4 camadas
fechada com DRC elétrico zero. Estado completo em
[ESTADO-E-DECISOES.md](ESTADO-E-DECISOES.md); onde o texto abaixo
(revisão de 26/12/2026) conflitar, vale esta nota.

A **VRAM2** substitui a plaquinha suspensa de VRAM do CCE MC-1000 e
aloja fisicamente a RAM de vídeo e o MC6847, ligada à placa-mãe só
pelos conectores originais da plaquinha e do MC6847, sem fio nem corte
de trilha. A VRAM tem **três chips, partição 4+2+2**: U1 fornece 4 KiB
de tela ($8000–$8FFF; 6264 DIP-28 usando metade, A12=GND), U2 2 KiB de
tela ($9000–$97FF) guardando a fonte de caracteres externa em modo
texto, e U12 2 KiB de extensão ($9800–$9FFF), não lido pelo MC6847,
com a tabela de atributos que alterna, célula a célula, os modos que
o MC6847 já tem: texto/semigráfico, bloco-4/bloco-6, paleta, inverso e
interno/externo. O latch da porta $80 da placa-mãe é só sinalização de
entrada — o tratamento é todo na VRAM2, por multiplexadores de modo e
de DD; com atributo e fonte desligados, a máquina é a original.

## Estado (26/12/2026)

Placa única com **população única** e três opções de fonte externa por
jumpers JP5/JP6, mais o modo base só atributos:

1. **Um-ou-outro (01)** — atributo de 4 planos ou fonte, nunca os dois.
2. **Plano único (10)** — atributo de 1 plano ($9E00–$9FFF) + fonte
   cheia, mistura interno/externo por célula.
3. **Completo (11)** — 4 planos de atributo + fonte, mistura por
   célula; é a arquitetura base.

Código de caractere de **8 bits/256** com a fonte ativa, formato por
JP8 em todos os modos: shunt = 256×8 exatos, sem shunt = 128×12;
256×12 não cabe em 6116. Fonte carregada em $9000–$97FF, atributo em
$9800–$9FFF, sem mapa; tela gráfica além de 4 KiB sobrescreve a fonte
(recarregar ao voltar ao texto).

**Lógica v3 fechada**: 160 componentes, 210 redes, 837 pinos,
simulação de 93.368 casos com 0 falhas, 3 GAL22V10 com JEDEC verificado
(checksums C85D0/C9E4E/C91F3). O layout em 2 camadas não fechou
(170 unconnected; histórico em
`hardware/fonte-3opcoes/layout-2camadas-longa/LAYOUT-V3-2CAMADAS.md`)
e o PCB passou a **4 camadas** por decisão de Marcelo (26/12/2026,
07:07), mesmo contorno em L 108×109 mm e mesma altura (topo estimado
16,7 mm, folga ≈6,3 mm): layout v3 em **4 camadas fechado: DRC elétrico zero item a item** (clearance, hole_clearance, unconnected, solder_mask_bridge, copper_edge_clearance, track_dangling, via_dangling, via_diameter, annular_width, hole_near_hole e shorting_items — todos 0), netlist 837 pinos/0 divergências, 5.326 trilhas (F.Cu 1.444/In2.Cu 1.899/B.Cu 1.983) e 716 vias (228 GND); não elétricos declarados: silk_overlap 175, silk_over_copper 55, courtyards_overlap 95, lib_footprint_issues 160. Empilhamento: F.Cu sinal / In1.Cu plano GND / In2.Cu sinal / B.Cu sinal, pours GND em F.Cu/B.Cu; sinal 0,15 mm, clearance 0,127 mm, +5V 0,30 mm, copper-edge 0,30 mm; via padrão 0,45×0,20 mm, mínimo real 0,30×0,15 mm com anel 0,075 mm (3 vias). Gerbers de 4 camadas gerados (`gerbers/`: F_Cu, In1_Cu, In2_Cu, B_Cu, máscaras, serigrafias, Edge_Cuts, furação e job), BOM (`bom-3op.csv`, 79 linhas, qty 160, mais `bom-base/opcao1/opcao2/opcao3.csv`) e pick-and-place (`pick-place-3op.csv` 160; topo 87, baixo 73), com renders SVG/PNG e `vram2-3op.pdf`, em `hardware/fonte-3opcoes/layout-4camadas/`. Ressalva pré-fabricação: a última ilha GND (R412-2) foi ligada por via 0,30×0,15 mm ao plano In1.Cu após rip-up/re-rota do Ap5, e essa via encosta na borda do pad (sobreposição ≈0,10 mm) — conferir tenting/máscara e a capacidade do fabricante para drill 0,15 mm/anel 0,075 mm antes de fabricar. Nada comprado ou fabricado; fabricação
só com aprovação expressa, depois das conferências no exemplar e de
osciloscópio no protótipo. Placar
completo em [ESTADO-E-DECISOES.md](ESTADO-E-DECISOES.md).

## Documentos

- [Projeto da placa](PROJETO.md) — arquitetura, conformidade, placar
  da lógica/layout, gabinete e custo.
- [Manual de montagem e uso](MANUAL-MONTAGEM-3OPCOES.md) — população
  única, sem jumpers (seleção COL32+TA), onde carregar
  fonte/atributo, comandos e formatos de fonte.
- [Estado e decisões](ESTADO-E-DECISOES.md)
- [Conceito](CONCEITO.md) · [Circuito original](CIRCUITO-ORIGINAL.md) ·
  [Atributos e precedente PC-6001](ATRIBUTOS-PC6001.md) ·
  [Interposer](INTERPOSER.md) ·
  [Estudo da fonte externa](ESTUDO-FONTE-EXTERNA.md) ·
  [Modos do MC6847](MODOS-MC6847-128.md)
- `hardware/fonte-3opcoes/logica-v3/` — esquemático/netlist, simulação,
  BOM lógica, GALs `.pld`/`.jed` e verificação JEDEC (lógica vigente;
  `logica-v2/` e `logica/` são revisões anteriores).
- Layout v3 em 4 camadas (`hardware/fonte-3opcoes/layout-4camadas/`):
  fechado, DRC elétrico zero, com Gerbers/BOM/pick-and-place finais
  (placar em `LAYOUT-V3-4CAMADAS.md`). Os layouts em 2 camadas
  (`layout-2camadas-longa/`, 170 unconnected; `layout-final/` da v2,
  237) são histórico não fechado — não fabricar a partir deles.
- `hardware/esquematico/`, `hardware/geometria/`, `hardware/gabinete/`,
  `hardware/layout/` — base anterior só-atributos e referência mecânica.

## Fontes

- Esquemático do MC-1000 em *Esquemas Elétricos — Linha Completa de
  Informática*, DECAT/CCE, editora Eltec (folhas n35–n38), digitalização
  de Alexandre "Tabajara" Souza no Internet Archive.
- Site dos usuários do MC-1000: https://sites.google.com/site/ccemc1000
- Mod de blocos coloridos de Victor Trucco, no soquete do VDP.
- NEC PC-6001 e seu controlador de vídeo Mitsubishi M5C6847P-1, clone do
  MC6847.

Preparado por Marcelo Coelho Silva.
