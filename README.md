# VRAM2 — placa de VRAM com atributos e fonte externa para o CCE MC-1000

Preparado por Marcelo Coelho Silva.

A **VRAM2** substitui a plaquinha suspensa de VRAM do CCE MC-1000 e
aloja fisicamente a RAM de vídeo (6264 + 6116) e o MC6847, ligada à
placa-mãe só pelos conectores originais da plaquinha e do MC6847, sem
fio nem corte de trilha. Os 2 KiB acima dos 6 KiB lidos pelo MC6847
(janela $9800–$9FFF) implementam fonte de caracteres externa e tabela
de atributos que alterna, célula a célula, os modos que o MC6847 já
tem: texto/semigráfico, bloco-4/bloco-6, paleta, inverso e
interno/externo. O latch da porta $80 da placa-mãe é só sinalização de
entrada — o tratamento é todo na VRAM2, por multiplexadores de modo e
de DD; com atributo e fonte desligados, a máquina é a original.

## Estado (26/12/2026)

Placa única com **três opções de montagem** da fonte externa, por
população e jumpers, mais o modo base só atributos:

1. **Um-ou-outro** — o 6116 é atributo ou fonte, nunca os dois.
2. **Dividida** — atributo 512 B + fonte 1.536 B no mesmo 6116
   (leitura literal da especificação), mistura interno/externo por célula.
3. **Terceiro chip** — segundo 6116 só para a fonte, 4 planos de atributo.

Código de caractere de **8 bits/256** com a fonte ativa, formato por
JP8: opções 1/3 fonte 256×8 exatos ou 128×12; opção 2 dividida 256×6
ou 128×12 (limite declarado da opção); 256×12 não cabe em 6116.

**Lógica v2 fechada**: 174 componentes, 237 redes, simulação de
86.499 casos com 0 falhas, 3 GAL22V10 com JEDEC verificado
(checksums CA672/C11D7/C91F3). **Layout não fechou em 2 camadas**
(237 unconnected; sem Gerbers/BOM finais) — decisão pendente de
Marcelo: 4 camadas no mesmo contorno (recomendada) ou rodada longa
incerta em 2 camadas. Nada comprado ou fabricado; fabricação só com
aprovação expressa, depois das conferências no exemplar e de
osciloscópio no protótipo. Placar completo em
[ESTADO-E-DECISOES.md](ESTADO-E-DECISOES.md) e
`hardware/fonte-3opcoes/INTEGRACAO.md`.

## Documentos

- [Projeto da placa](PROJETO.md) — arquitetura, conformidade, placar
  da lógica/layout, gabinete e custo.
- [Manual de montagem e uso](MANUAL-MONTAGEM-3OPCOES.md) — população
  base/1/2/3, jumpers JP1–JP8, comandos e formatos de fonte.
- [Estado e decisões](ESTADO-E-DECISOES.md)
- [Conceito](CONCEITO.md) · [Circuito original](CIRCUITO-ORIGINAL.md) ·
  [Atributos e precedente PC-6001](ATRIBUTOS-PC6001.md) ·
  [Interposer](INTERPOSER.md) ·
  [Estudo da fonte externa](ESTUDO-FONTE-EXTERNA.md) ·
  [Modos do MC6847](MODOS-MC6847-128.md)
- `hardware/fonte-3opcoes/logica-v2/` — esquemático/netlist, simulação,
  BOM lógica, GALs `.pld`/`.jed` e verificação JEDEC.
- `hardware/fonte-3opcoes/layout-final/` — layout KiCad em L, DRC e
  scripts (melhor estado, não fabricável).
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
