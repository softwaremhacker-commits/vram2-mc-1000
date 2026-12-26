# VRAM2 - verificação dos JEDEC das GAL22V10

Preparado por Marcelo Coelho Silva.

Relatório gerado por `ferramentas/verificar_jedec.py`, que decodifica os fusíveis dos arquivos .jed de volta para termos de produto e compara, por enumeração exaustiva, com as equações dos arquivos .pld. A decodificação usa o mapa de fusíveis da GAL22V10 do datasheet da Lattice (matriz 132x44, AR na linha 0, blocos dos pinos 23 a 14 com OE primeiro, SP na linha 131, S0/S1 em 5808-5827, assinatura em 5828-5891), compatível com a ATF22V10. A prova cobre a codificação das equações nesse mapa; não substitui a conferência do suporte a ATF22V10/GAL22V10 no software do gravador nem o teste em hardware.

### gal-controle.jed

- Fonte: `gal-controle.pld` (VRAM2-CONTROLE U3 combinacional)
- JEDEC: 2005 bytes, QP24, QF5892, F0, G0, checksum de fusíveis CA608, checksum de transmissão 9536, SHA-256 `ba04a82b88b30f597fdbb45fafd1fb9eef45ea3af6b4fa014d26ee8bd9a0ac13`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | A11_64 | combinacional | 1/1 | 1 | `/Y1N + /Y3N` (2 de 8 termos; 6 restantes sempre falsos) |
| 15 | A12_64 | combinacional | 1/1 | 1 | `/Y2N + /Y3N` (2 de 10 termos; 8 restantes sempre falsos) |
| 16 | CS2_64 | combinacional | 1/1 | 1 | `/ATTREN + Y3N` (2 de 12 termos; 10 restantes sempre falsos) |
| 17 | WE64N | combinacional | 1/1 | 1 | `WEDN + /Y3N*ATTREN` (2 de 14 termos; 12 restantes sempre falsos) |
| 18 | CS16N | combinacional | 1/1 | 1 | `/ATTREN` (1 de 16 termos; 15 restantes sempre falsos) |
| 19 | WE16N | combinacional | 1/1 | 1 | `/ATTREN + WEDN + Y3N` (3 de 16 termos; 13 restantes sempre falsos) |
| 20 | G245N | combinacional | 1/1 | 1 | `/ATTREN + Y3N` (2 de 14 termos; 12 restantes sempre falsos) |
| 21 | DIR245 | combinacional | 1/1 | 1 | `/WEN` (1 de 12 termos; 11 restantes sempre falsos) |
| 22 | A9_16 | combinacional | 1/1 | 1 | `/Y3N*A9 + Y3N*PG0` (2 de 10 termos; 8 restantes sempre falsos) |
| 23 | A10_16 | combinacional | 1/1 | 1 | `/Y3N*A10 + Y3N*PG1` (2 de 8 termos; 6 restantes sempre falsos) |

- Enumeração exaustiva: 10 entradas (Y1N, Y2N, Y3N, WEN, WEDN, A9, A10, ATTREN, PG0, PG1) x 1 estado(s) (sem registradores) = **1024 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

### gal-estado.jed

- Fonte: `gal-estado.pld` (VRAM2-ESTADO U4 registrada)
- JEDEC: 1711 bytes, QP24, QF5892, F0, G0, checksum de fusíveis C8932, checksum de transmissão 5AFF, SHA-256 `0d739ac027bec473346444fa6e33941fe0eb8621b7f11a0025dfd2235e29f5a7`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | S0 | registrada | 1/0 | 1 | `REGION*P1` (1 de 8 termos; 7 restantes sempre falsos) |
| 15 | S1 | registrada | 1/0 | 1 | `S0*/S1*REGION*P0 + /S0*S1*REGION*P1` (2 de 10 termos; 8 restantes sempre falsos) |
| 16 | ATTR_Q | registrada | 1/0 | 1 | `ATTR_Q*/EXEC + D6*EXEC` (2 de 12 termos; 10 restantes sempre falsos) |
| 17 | PG0_Q | registrada | 1/0 | 1 | `D3*EXEC + PG0_Q*/EXEC` (2 de 14 termos; 12 restantes sempre falsos) |
| 18 | PG1_Q | registrada | 1/0 | 1 | `D4*EXEC + PG1_Q*/EXEC` (2 de 16 termos; 14 restantes sempre falsos) |
| 19 | REGION | combinacional | 1/1 | 1 | `/Y3N*A10*A9` (1 de 16 termos; 15 restantes sempre falsos) |
| 20 | P1 | combinacional | 1/1 | 1 | `D7*D5*D2*D0` (1 de 14 termos; 13 restantes sempre falsos) |
| 21 | P0 | combinacional | 1/1 | 1 | `/D7*/D5*/D2*/D0` (1 de 12 termos; 11 restantes sempre falsos) |
| 22 | EXEC | combinacional | 1/1 | 1 | `S0*S1*REGION*P0` (1 de 10 termos; 9 restantes sempre falsos) |
| 23 | ATTRN | combinacional | 1/1 | 1 | `/ATTR_Q` (1 de 8 termos; 7 restantes sempre falsos) |

- Enumeração exaustiva: 10 entradas (Y3N, A10, A9, D7, D6, D5, D4, D3, D2, D0) x 32 estado(s) (S0, S1, ATTR_Q, PG0_Q, PG1_Q) = **32768 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

Simulação da sequência mágica (escritas em $9FFF, clock na borda de subida do /WE):

- escrita $A5 -> {'S0': 1, 'S1': 0, 'ATTR_Q': 0, 'PG0_Q': 0, 'PG1_Q': 0}
- escrita $5A -> {'S0': 0, 'S1': 1, 'ATTR_Q': 0, 'PG0_Q': 0, 'PG1_Q': 0}
- escrita $A5 -> {'S0': 1, 'S1': 1, 'ATTR_Q': 0, 'PG0_Q': 0, 'PG1_Q': 0}
- escrita $50 -> {'S0': 0, 'S1': 0, 'ATTR_Q': 1, 'PG0_Q': 0, 'PG1_Q': 1}
- escrita $A5 -> {'S0': 1, 'S1': 0, 'ATTR_Q': 1, 'PG0_Q': 0, 'PG1_Q': 1}
- escrita $5A -> {'S0': 0, 'S1': 1, 'ATTR_Q': 1, 'PG0_Q': 0, 'PG1_Q': 1}
- escrita $A5 -> {'S0': 1, 'S1': 1, 'ATTR_Q': 1, 'PG0_Q': 0, 'PG1_Q': 1}
- escrita $00 -> {'S0': 0, 'S1': 0, 'ATTR_Q': 0, 'PG0_Q': 0, 'PG1_Q': 0}
- escrita fora da região ($9E00-$9FFF) após o primeiro $A5 reinicia o estado para 00, como mandam as equações.

## Gravador

Pendente de conferência no Xgpro: não há, nos arquivos locais do projeto nem na memória registrada, lista de dispositivos do XGecu T48 que confirme ATF22V10/GAL22V10. Os arquivos .jed estão no formato JEDEC padrão da GAL22V10 (QP24, QF5892); antes de gravar, confirmar no software do gravador que o dispositivo escolhido é ATF22V10/GAL22V10 DIP-24 e conferir o reset de power-up dos registradores no datasheet do fabricante do chip comprado.

