# VRAM2 — placa de VRAM com atributos para o CCE MC-1000

Preparado por Marcelo Coelho Silva.

A **VRAM2** é o conceito de uma plaquinha substituta da placa filha de VRAM do CCE MC-1000, com seleção texto/semigráfico célula a célula e plano de atributos. O nome e a especificação foram definidos em 25/12/2026.

## Estado

Projeto executado em 25/12/2026 por ordem de Marcelo: 2 chips de memória
(6264 de dados + 6116 de atributos), MC6847 alojado na placa em interposer,
fisicamente compatível com a placa principal e cabimento no gabinete
verificado — **cabe, condicional, folga estimada de ≈6,3 mm**, pendente a
medida do teto interno no exemplar. Esquemático, geometria, gabinete e
layout KiCad em [PROJETO.md](PROJETO.md) e `hardware/`. Nada comprado ou
fabricado; fabricação só com aprovação expressa e depois das conferências
mecânicas no exemplar.

## O que a VRAM2 propõe

- Substituir a plaquinha suspensa original de VRAM (três SRAM 6116 de 2 KiB, com espaço e trilhas para um quarto chip) por uma placa com lógica própria.
- Misturar texto e blocos semigráficos na mesma tela, célula a célula, chaveando o pino A/S do MC6847 em sincronismo com a varredura — evolução do mod de blocos coloridos do grupo de usuários.
- Usar o quarto chip 6116 como **plano de atributos** de 512 bytes, um atributo por célula da tela de texto de 32×16, no formato do NEC PC-6001, comandando os pinos de modo do MC6847 por célula: texto/semigráfico, bloco-4/bloco-6, paleta e inverso.
- Opcionalmente, carregar o próprio MC6847 num interposer encaixado no soquete original de 40 pinos, sem fio voando nem corte de trilha, reversível ao retirar a placa.

## Documentos

- [Conceito](CONCEITO.md) — a ideia, o que ela ganha sobre o original e sobre o mod clássico.
- [Circuito original da VRAM](CIRCUITO-ORIGINAL.md) — como a seleção da VRAM funciona no MC-1000, pelo esquemático da CCE/Eltec.
- [Plano de atributos e o precedente PC-6001](ATRIBUTOS-PC6001.md) — formato do atributo, endereçamento em paralelo, sincronização e riscos.
- [Interposer do MC6847](INTERPOSER.md) — a placa carregando o chip de vídeo no soquete original.
- [Estado e decisões](ESTADO-E-DECISOES.md) — o que está decidido, o que falta decidir e o que conferir no exemplar.
- [Projeto da placa](PROJETO.md) — arquitetura final, cabimento no gabinete, custo e estado do layout.
- `hardware/esquematico/` — circuito completo, netlist pino a pino e equações das GALs.
- `hardware/geometria/` — cotas em planta e conferências no exemplar.
- `hardware/gabinete/` — pilha de alturas e veredito de cabimento.
- `hardware/layout/` — placa KiCad, DRC, Gerbers, BOM, pick-place e renders.

## Fontes

- Esquemático do MC-1000 em *Esquemas Elétricos — Linha Completa de Informática*, DECAT/CCE, editora Eltec (folhas n35–n38), digitalização de Alexandre "Tabajara" Souza no Internet Archive.
- Site dos usuários do MC-1000: https://sites.google.com/site/ccemc1000
- Mod de blocos coloridos de Victor Trucco, no soquete do VDP.
- NEC PC-6001 e seu controlador de vídeo Mitsubishi M5C6847P-1, clone do MC6847.
