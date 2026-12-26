# VRAM2 — projeto da placa (três opções de fonte externa, lógica v2)

Preparado por Marcelo Coelho Silva.

Data: 25–26/12/2026. Ordem de Marcelo (25/12/2026): projetar a VRAM2
fisicamente compatível com a placa principal do MC-1000, substituindo a
plaquinha suspensa de VRAM, alojando fisicamente a RAM de vídeo e o
MC6847, ligada à placa-mãe só pelos conectores originais do MC6847 e da
plaquinha, aproveitando os 2 KiB acima dos 6 KiB lidos pelo MC6847
(janela $9800–$9FFF) para fonte de caracteres externa e tabela de
atributos com "novos" modos alternando os existentes no MC6847. As três
opções de fonte do `ESTUDO-FONTE-EXTERNA.md` moram numa placa só, por
população e jumpers. A revisão v2 (25/12/2026, 23h54) incorpora código
de caractere de 8 bits/256 com a fonte externa ativa.

**Estado sem maquiagem: lógica fechada e simulada; layout NÃO fechou em
2 camadas; nada comprado ou fabricado.** Fabricação e compra só com
aprovação expressa de Marcelo, depois da decisão de camadas,
conferências no exemplar e conferências de osciloscópio no protótipo.

## Documentos

- [MANUAL-MONTAGEM-3OPCOES.md](MANUAL-MONTAGEM-3OPCOES.md) — população
  base/1/2/3, jumpers JP1–JP8, 0 Ω, comandos, formatos de fonte, cuidados.
- [ESTADO-E-DECISOES.md](ESTADO-E-DECISOES.md) — placar e decisões.
- `hardware/fonte-3opcoes/logica-v2/` — lógica vigente:
  `ESQUEMATICO-3OPCOES.md`, `circuit_3op.py` (netlist executável),
  `sim_3op.py`/`SIMULACAO.txt`, `BOM-LOGICA.csv`, GALs
  `gal-controle-a/b.pld/.jed` + `gal-estado.pld/.jed`,
  `VERIFICACAO-JEDEC.md`.
- `hardware/fonte-3opcoes/layout-final/` — layout em L:
  `LAYOUT-3OPCOES.md`, melhor estado KiCad, DRC, scripts.
- `hardware/fonte-3opcoes/INTEGRACAO.md` — relatório de integração e
  publicação de 26/12/2026.
- Base anterior (só atributos): `hardware/esquematico/`,
  `hardware/geometria/`, `hardware/gabinete/`, `hardware/layout/` —
  geometria e gabinete seguem valendo como referência mecânica; o layout
  da base foi superado pelo da placa única.

## Conformidade com a especificação

1. **VRAM física na placa**: U1 6264 SRAM 8 KiB soqueteado (dados da
   tela) + U2 6116 2 KiB soqueteado (atributo/fonte); U12, segundo 6116
   soqueteado, só na opção 3 (DNP nas demais).
2. **MC6847 físico na placa**: soquete torneado DIP-40 J2S na face de
   cima, deslocado +2,54 mm em x e +2,54 mm em y dos pinos torneados J2
   da face de baixo (interposer). Pino quadrado é proibido.
3. **Só dois conectores com a mãe, sem fio nem corte**: J1 pinos
   torneados 2×14 no conector da plaquinha suspensa; J2 pinos torneados
   2×20 no soquete original do MC6847. JP1–JP8 são jumpers de
   configuração e TP1–TP30 pontos de teste, não ligação com a mãe.
4. **2 KiB extras ($9800–$9FFF) para fonte + atributos**: é a leitura
   literal da especificação e corresponde à **opção 2 (dividida)** —
   atributo 512 B + fonte 1.536 B no mesmo 6116. As opções 1
   (um-ou-outro) e 3 (terceiro 6116) são variantes de montagem da mesma
   placa.
5. **Latch 74374 da mãe (porta $80) é só sinalização**: os valores da
   porta chegam pelo soquete original e não têm caminho direto ao
   MC6847. O tratamento é na VRAM2: mux de modo U5/U6 (74HCT157) entre
   porta $80 e atributo latched (U8 74HCT574), mux DD U16/U17 entre DD
   da mãe e byte da fonte. Com atributo/fonte inativos, o mux passa os
   valores da porta $80 e DD originais — comportamento original. Nenhum
   tap direto latch→MC6847 existe com atributo/fonte ativos.

## As três opções e o código de 8 bits

Modo por JP6 (MODE1) / JP5 (MODE0), shunt = 1, sem shunt = 0:

| JP6 JP5 | Modo | Atributo | Fonte |
|---|---|---|---|
| 0 0 | base | 4 planos de 512 B (U2) | — (FONT_EN ignorado) |
| 0 1 | 1 um-ou-outro | 4 planos, desligado se a fonte ligar | em U2 |
| 1 0 | 2 dividida | 1 plano de 512 B ($9E00–$9FFF) | em U2 ($9800–$9DFF), mistura por célula |
| 1 1 | 3 terceiro chip | 4 planos (U2) | em U12, mistura por célula |

Formato da fonte por JP8 (FMT8): shunt = 256 caracteres (código de
8 bits, o bit 7 da célula é código e o inverso vem do atributo via
`INV_NF`); sem shunt = 128×12 (altura cheia, bit 7 livre para inverso
sem atributo).

| JP8 | Opções 1/3 (fonte 2.048 B) | Opção 2 (fonte 1.536 B + atributo 512 B) |
|---|---|---|
| shunt (256) | 256×8 = 2.048 B exatos | 256×6 = 1.536 B exatos (limite declarado da opção) |
| sem shunt | 128×12 = 1.536 B, sobram 512 B | 128×12 = 1.536 B |

256×12 = 3.072 B não cabe em nenhum 6116 desta placa — o limite é o
tamanho da SRAM, não o código de 8 bits. Nas linhas fora do glifo do
formato 256, DDc é forçado a 0 (branco) pelo /G do mux DD. Fonte e
atributo desligados: máquina original, inverso = bit 7 como sempre.

População: base/1/2 têm a mesma população (27 chips, R201–R208
soldados); opção 3 popula U12/U18–U21 e R211–R218 no lugar de
R201–R208 (32 chips). Nunca os dois conjuntos de 0 Ω. Detalhe no manual.

## Lógica v2 — placar

- Netlist: **174 componentes, 237 redes, 907 pinos declarados**.
- Simulação (`SIMULACAO.txt`): **86.499 casos, 0 falhas** — GALs contra
  especificação, sistema nas duas populações, FA exaustivo
  formato×linha×código8 (coberturas 256×8 = 2.048, 256×6 = 1.536 e
  128×12 = 1.536 endereços exatos), FONT_SEL/branco/INV, sequência
  mágica, contador de linha, netlist.
- **3 GAL22V10** (U3 controle A, U22 controle B, U4 estado): JEDEC
  gerado e verificado por enumeração exaustiva, **0 divergências**,
  checksums de fusíveis **CA672 / C11D7 / C91F3**. Suporte a ATF22V10 no
  gravador XGecu T48 **não verificável localmente** — conferir no Xgpro
  antes de gravar.
- Lógica discreta SOIC família HCT obrigatória (níveis 74LS); latch de
  atributo U8 sempre populado; contador de linha U11 74HCT161
  (clock NOT /HS, preset /RP, clear /FS).

Fora do modelo, só o osciloscópio confirma no protótipo: instante de
amostragem de DD pelo MC6847, fase real RP/HS do contador de linha,
primeira célula pós-concessão /MS, glitch de modo/fonte na fronteira da
célula e atrasos RC reais.

## Layout — não fechou em 2 camadas

Placa única em L, contorno 108×109 mm (7.032 mm²), 2 camadas, sinal
0,20 mm/clearance 0,15 mm, via 0,6/0,3 mm. Melhor estado
(`melhor-estado-v2.kicad_pcb`):

- Netlist conferida: **907 pinos, 0 divergências**.
- Clearance, solder-mask, copper-edge, hole e dangling: **zero**.
- **Unconnected: 237** (GND 33 + sinal 204 em ~120 redes).
- Não elétricos: silk_overlap 184, silk_over_copper 56,
  courtyards_overlap 104, lib_footprint_issues 174.
- **Sem Gerbers nem BOM finais** — só com DRC elétrico zero.

Gargalo: densidade geral (174 comps/237 redes/907 pinos em 7.032 mm²),
não um corredor único. **Decisão pendente de Marcelo**: (a) **4 camadas**,
mesmo contorno e mesma altura — recomendada, fecha com folga; ou
(b) manter 2 camadas com rodada fresca longa e incerta e/ou via menor
(0,5/0,25 mm, trilha 0,15 mm, regras a conferir no fabricante).

## Gabinete

Cabe, condicional — folga estimada de ≈6,3 mm (topo do MC6847 e dos
chips soqueteados a 16,7 mm acima da placa-mãe contra teto estimado de
≈23 mm; SOIC no topo e na face de baixo não alteram o topo, mas os
18 SOIC de baixo pedem conferência de obstáculos sob braço e faixa no
exemplar). Condições e limiares em `hardware/gabinete/GABINETE.md`.

## Decisões de Marcelo registradas

1. VRAM e MC6847 físicos na VRAM2, ligação só pelos conectores originais
   da plaquinha suspensa e do MC6847; 2 KiB extras para fonte externa e
   tabela de atributos alternando modos existentes.
2. Três opções de fonte externa numa placa só, por população e jumpers
   (1 um-ou-outro, 2 dividida, 3 terceiro 6116), mais o modo base.
3. Código de caractere de 8 bits/256 com a fonte externa ativa (o limite
   de 7 bits da ligação original não é limite do chip nem da VRAM2);
   inverso pelo atributo; desligado compatível com o original.
4. Compatibilidade física com a placa principal e cabimento no gabinete
   como requisitos.

Fabricação e compra só com aprovação expressa, depois da decisão de
camadas, das conferências no exemplar (cotas J1×J2, teto sob a tampa,
obstáculos, gênero/passo dos pinos) e das conferências de osciloscópio
no protótipo.

Preparado por Marcelo Coelho Silva.
