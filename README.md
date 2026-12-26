# VRAM2 — placa de VRAM com atributos e fonte externa para o CCE MC-1000

Preparado por Marcelo Coelho Silva.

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
(checksums C85D0/C9E4E/C91F3). **Layout v3 em roteamento longo em
2 camadas** (decisão de Marcelo de insistir em 2 camadas; trilha
0,15 mm, clearance 0,127 mm, via 0,45×0,20 mm) — resultado ainda não
conhecido: não fechou em 2 camadas: melhor estado com 170 unconnected, DRC elétrico zero nos demais itens, netlist 837 pinos/0 divergências, sem Gerbers/BOM finais (detalhe em hardware/fonte-3opcoes/layout-2camadas-longa/LAYOUT-V3-2CAMADAS.md). Nada comprado ou fabricado;
fabricação só com aprovação expressa, depois do resultado do layout,
das conferências no exemplar e de osciloscópio no protótipo. Placar
completo em [ESTADO-E-DECISOES.md](ESTADO-E-DECISOES.md).

## Documentos

- [Projeto da placa](PROJETO.md) — arquitetura, conformidade, placar
  da lógica/layout, gabinete e custo.
- [Manual de montagem e uso](MANUAL-MONTAGEM-3OPCOES.md) — população
  única, jumpers JP1–JP8, onde carregar fonte/atributo, comandos e
  formatos de fonte.
- [Estado e decisões](ESTADO-E-DECISOES.md)
- [Conceito](CONCEITO.md) · [Circuito original](CIRCUITO-ORIGINAL.md) ·
  [Atributos e precedente PC-6001](ATRIBUTOS-PC6001.md) ·
  [Interposer](INTERPOSER.md) ·
  [Estudo da fonte externa](ESTUDO-FONTE-EXTERNA.md) ·
  [Modos do MC6847](MODOS-MC6847-128.md)
- `hardware/fonte-3opcoes/logica-v3/` — esquemático/netlist, simulação,
  BOM lógica, GALs `.pld`/`.jed` e verificação JEDEC (lógica vigente;
  `logica-v2/` e `logica/` são revisões anteriores).
- Layout v3 em roteamento: não fechou em 2 camadas: melhor estado com 170 unconnected, DRC elétrico zero nos demais itens, netlist 837 pinos/0 divergências, sem Gerbers/BOM finais (detalhe em hardware/fonte-3opcoes/layout-2camadas-longa/LAYOUT-V3-2CAMADAS.md).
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
