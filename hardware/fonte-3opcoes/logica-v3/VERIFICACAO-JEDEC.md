# VRAM2 - verificação dos JEDEC das GAL22V10 — v3 partição 4+2+2

> Nota v3 (26/12/2026): GALs de controle A (U3) e B (U22) **regeneradas**
> para a partição 4+2+2 e a alocação (b) fonte no U2/atributo na extensão
> (compilação com `../../esquematico/ferramentas/gal22v10.py`, sem
> alteração); GAL de estado (U4) **inalterada** (`.pld`/`.jed` idênticos
> aos da v2, md5 conferidos; MAP_Q segue gerado e é ignorado na v3).
> Verificação por enumeração exaustiva nesta pasta
> (`verificar_jedec_3op.py`): U3 4.096 + U22 4.096 + U4 65.536 casos,
> **0 divergências**, checksums de fusíveis **C85D0 / C9E4E / C91F3**.
> Saídas reserva das GALs de controle programadas sempre 0, sem ligação.

Preparado por Marcelo Coelho Silva.

Relatório gerado por `ferramentas/verificar_jedec.py`, que decodifica os fusíveis dos arquivos .jed de volta para termos de produto e compara, por enumeração exaustiva, com as equações dos arquivos .pld. A decodificação usa o mapa de fusíveis da GAL22V10 do datasheet da Lattice (matriz 132x44, AR na linha 0, blocos dos pinos 23 a 14 com OE primeiro, SP na linha 131, S0/S1 em 5808-5827, assinatura em 5828-5891), compatível com a ATF22V10. A prova cobre a codificação das equações nesse mapa; não substitui a conferência do suporte a ATF22V10/GAL22V10 no software do gravador nem o teste em hardware.

### gal-controle-a.jed

- Fonte: `gal-controle-a.pld` (VRAM2-3OP v3 U3 GAL controle A combinacional (particao 4+2+2, CS/WE))
- JEDEC: 1742 bytes, QP24, QF5892, F0, G0, checksum de fusíveis C85D0, checksum de transmissão 68B6, SHA-256 `ffdeef8eb1af9a93918e1f7ab588fac14c8c1d21565be03c23c7c1dbead85d3c`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | A11_64 | combinacional | 1/1 | 1 | `/Y1N + /Y3N` (2 de 8 termos; 6 restantes sempre falsos) |
| 15 | NC15 | combinacional | 1/1 | 1 | `0` (0 de 10 termos; 10 restantes sempre falsos) |
| 16 | CS2_64 | combinacional | 1/1 | 1 | `Y2N*Y3N` (1 de 12 termos; 11 restantes sempre falsos) |
| 17 | WE64N | combinacional | 1/1 | 1 | `WEDN + /Y2N + /Y3N` (3 de 14 termos; 11 restantes sempre falsos) |
| 18 | CS_U2N | combinacional | 1/1 | 1 | `Y2N*/FONTADDR` (1 de 16 termos; 15 restantes sempre falsos) |
| 19 | WE_U2N | combinacional | 1/1 | 1 | `WEDN + Y2N` (2 de 16 termos; 14 restantes sempre falsos) |
| 20 | NC20 | combinacional | 1/1 | 1 | `0` (0 de 14 termos; 14 restantes sempre falsos) |
| 21 | DIR245 | combinacional | 1/1 | 1 | `/WEN` (1 de 12 termos; 11 restantes sempre falsos) |
| 22 | CS_U12N | combinacional | 1/1 | 1 | `/U12EN` (1 de 10 termos; 9 restantes sempre falsos) |
| 23 | WE_U12N | combinacional | 1/1 | 1 | `WEDN + Y3N` (2 de 8 termos; 6 restantes sempre falsos) |

- Enumeração exaustiva: 12 entradas (Y1N, Y2N, Y3N, WEN, WEDN, FONTADDR, U12EN, NC8, NC9, NC10, NC11, NC13) x 1 estado(s) (sem registradores) = **4096 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

### gal-controle-b.jed

- Fonte: `gal-controle-b.pld` (VRAM2-3OP v3 U22 GAL controle B combinacional (modo/enables/fonte paralela))
- JEDEC: 2009 bytes, QP24, QF5892, F0, G0, checksum de fusíveis C9E4E, checksum de transmissão 9EC0, SHA-256 `4b5fa2cbb7bd76133115005ff52d0ee7e15ae132cee1138019d2f7f6991b63df`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | FONTSEL | combinacional | 1/1 | 1 | `FONTRAW*Y2N` (1 de 8 termos; 7 restantes sempre falsos) |
| 15 | FONTADDR | combinacional | 1/1 | 1 | `MODE0*FONTEN*Y3N*Y2N + MODE1*FONTEN*Y3N*Y2N` (2 de 10 termos; 8 restantes sempre falsos) |
| 16 | NC16 | combinacional | 1/1 | 1 | `0` (0 de 12 termos; 12 restantes sempre falsos) |
| 17 | U12EN | combinacional | 1/1 | 1 | `/Y3N + ATTREN*/FONTEN + /MODE0*ATTREN + MODE1*ATTREN` (4 de 14 termos; 10 restantes sempre falsos) |
| 18 | A9NF | combinacional | 1/1 | 1 | `/Y3N*AP9 + MODE0*Y3N*PG0 + /MODE1*Y3N*PG0 + /MODE0*MODE1*ATTREN*Y3N` (4 de 16 termos; 12 restantes sempre falsos) |
| 19 | A10NF | combinacional | 1/1 | 1 | `/Y3N*AP10 + MODE0*Y3N*PG1 + /MODE1*Y3N*PG1 + /MODE0*MODE1*ATTREN*Y3N` (4 de 16 termos; 12 restantes sempre falsos) |
| 20 | NC20 | combinacional | 1/1 | 1 | `0` (0 de 14 termos; 14 restantes sempre falsos) |
| 21 | ATTREFF | combinacional | 1/1 | 1 | `ATTREN*/FONTEN + /MODE0*ATTREN + MODE1*ATTREN` (3 de 12 termos; 9 restantes sempre falsos) |
| 22 | NC22 | combinacional | 1/1 | 1 | `0` (0 de 10 termos; 10 restantes sempre falsos) |
| 23 | NC23 | combinacional | 1/1 | 1 | `0` (0 de 8 termos; 8 restantes sempre falsos) |

- Enumeração exaustiva: 12 entradas (MODE0, MODE1, ATTREN, FONTEN, FONTRAW, Y3N, Y2N, PG0, PG1, AP9, AP10, NC13) x 1 estado(s) (sem registradores) = **4096 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

### gal-estado.jed

- Fonte: `gal-estado.pld` (VRAM2-3OP U4 GAL estado registrada (sequencia magica + FONT_Q/MAP_Q))
- JEDEC: 1863 bytes, QP24, QF5892, F0, G0, checksum de fusíveis C91F3, checksum de transmissão 7E58, SHA-256 `9de5353c5b41f060b7b2fb12c7466e4b26da7875e7744c138a5aa33d50411476`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | S0 | registrada | 1/0 | 1 | `D7*D5*D2*D0*REGION` (1 de 8 termos; 7 restantes sempre falsos) |
| 15 | S1 | registrada | 1/0 | 1 | `S0*/S1*REGION*P0 + D7*D5*D2*D0*/S0*S1*REGION` (2 de 10 termos; 8 restantes sempre falsos) |
| 16 | ATTR_Q | registrada | 1/0 | 1 | `ATTR_Q*/EXEC + D6*EXEC` (2 de 12 termos; 10 restantes sempre falsos) |
| 17 | PG0_Q | registrada | 1/0 | 1 | `D3*EXEC + PG0_Q*/EXEC` (2 de 14 termos; 12 restantes sempre falsos) |
| 18 | PG1_Q | registrada | 1/0 | 1 | `D4*EXEC + PG1_Q*/EXEC` (2 de 16 termos; 14 restantes sempre falsos) |
| 19 | FONT_Q | registrada | 1/0 | 1 | `D1*EXEC + FONT_Q*/EXEC` (2 de 16 termos; 14 restantes sempre falsos) |
| 20 | MAP_Q | registrada | 1/0 | 1 | `D2*EXEC + MAP_Q*/EXEC` (2 de 14 termos; 12 restantes sempre falsos) |
| 21 | REGION | combinacional | 1/1 | 1 | `REGIN` (1 de 12 termos; 11 restantes sempre falsos) |
| 22 | P0 | combinacional | 1/1 | 1 | `/D7*/D5*/D0` (1 de 10 termos; 9 restantes sempre falsos) |
| 23 | EXEC | combinacional | 1/1 | 1 | `S0*S1*REGION*P0` (1 de 8 termos; 7 restantes sempre falsos) |

- Enumeração exaustiva: 9 entradas (REGIN, D7, D6, D5, D4, D3, D2, D1, D0) x 128 estado(s) (S0, S1, ATTR_Q, PG0_Q, PG1_Q, FONT_Q, MAP_Q) = **65536 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

Simulação da sequência mágica (escritas em $9FFF, clock na borda de subida do /WE):

- escrita $A5 -> {'S0': 1, 'S1': 0, 'ATTR_Q': 0, 'PG0_Q': 0, 'PG1_Q': 0, 'FONT_Q': 0, 'MAP_Q': 0}
- escrita $5A -> {'S0': 0, 'S1': 1, 'ATTR_Q': 0, 'PG0_Q': 0, 'PG1_Q': 0, 'FONT_Q': 0, 'MAP_Q': 0}
- escrita $A5 -> {'S0': 1, 'S1': 1, 'ATTR_Q': 0, 'PG0_Q': 0, 'PG1_Q': 0, 'FONT_Q': 0, 'MAP_Q': 0}
- escrita $50 -> {'S0': 0, 'S1': 0, 'ATTR_Q': 1, 'PG0_Q': 0, 'PG1_Q': 1, 'FONT_Q': 0, 'MAP_Q': 0}
- escrita $A5 -> {'S0': 1, 'S1': 0, 'ATTR_Q': 1, 'PG0_Q': 0, 'PG1_Q': 1, 'FONT_Q': 0, 'MAP_Q': 0}
- escrita $5A -> {'S0': 0, 'S1': 1, 'ATTR_Q': 1, 'PG0_Q': 0, 'PG1_Q': 1, 'FONT_Q': 0, 'MAP_Q': 0}
- escrita $A5 -> {'S0': 1, 'S1': 1, 'ATTR_Q': 1, 'PG0_Q': 0, 'PG1_Q': 1, 'FONT_Q': 0, 'MAP_Q': 0}
- escrita $00 -> {'S0': 0, 'S1': 0, 'ATTR_Q': 0, 'PG0_Q': 0, 'PG1_Q': 0, 'FONT_Q': 0, 'MAP_Q': 0}
- escrita fora da região ($9E00-$9FFF) após o primeiro $A5 reinicia o estado para 00, como mandam as equações.

## Gravador

Pendente de conferência no Xgpro: não há, nos arquivos locais do projeto nem na memória registrada, lista de dispositivos do XGecu T48 que confirme ATF22V10/GAL22V10. Os arquivos .jed estão no formato JEDEC padrão da GAL22V10 (QP24, QF5892); antes de gravar, confirmar no software do gravador que o dispositivo escolhido é ATF22V10/GAL22V10 DIP-24 e conferir o reset de power-up dos registradores no datasheet do fabricante do chip comprado.

