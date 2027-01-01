# VRAM2 - verificação dos JEDEC das GAL22V10

Preparado por Marcelo Coelho Silva.

Relatório gerado por `ferramentas/verificar_jedec.py`, que decodifica os fusíveis dos arquivos .jed de volta para termos de produto e compara, por enumeração exaustiva, com as equações dos arquivos .pld. A decodificação usa o mapa de fusíveis da GAL22V10 do datasheet da Lattice (matriz 132x44, AR na linha 0, blocos dos pinos 23 a 14 com OE primeiro, SP na linha 131, S0/S1 em 5808-5827, assinatura em 5828-5891), compatível com a ATF22V10. A prova cobre a codificação das equações nesse mapa; não substitui a conferência do suporte a ATF22V10/GAL22V10 no software do gravador nem o teste em hardware.

### gal-controle-a.jed

- Fonte: `gal-controle-a.pld` (VRAM2 U3 GAL controle A combinacional (2 chips, A9/A10_NF e CLK574))
- JEDEC: 1897 bytes, QP24, QF5892, F0, G0, checksum de fusíveis C9701, checksum de transmissão 8556, SHA-256 `a57f2fb5cfb3bd213b51bf746a8dd329e99041a78ed3ffd8d7549cd957e25a16`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | A11_64 | combinacional | 1/1 | 1 | `/Y1N + /Y3N` (2 de 8 termos; 6 restantes sempre falsos) |
| 15 | A12_64 | combinacional | 1/1 | 1 | `/Y2N` (1 de 10 termos; 9 restantes sempre falsos) |
| 16 | CS2_64 | combinacional | 1/1 | 1 | `Y3N` (1 de 12 termos; 11 restantes sempre falsos) |
| 17 | WE64N | combinacional | 1/1 | 1 | `WEDN + /Y3N` (2 de 14 termos; 12 restantes sempre falsos) |
| 18 | A9NF | combinacional | 1/1 | 1 | `AP9 + Y3N` (2 de 16 termos; 14 restantes sempre falsos) |
| 19 | A10NF | combinacional | 1/1 | 1 | `AP10 + Y3N` (2 de 16 termos; 14 restantes sempre falsos) |
| 20 | CLK574 | combinacional | 1/1 | 1 | `CLKDA + MSPULSE` (2 de 14 termos; 12 restantes sempre falsos) |
| 21 | DIR245 | combinacional | 1/1 | 1 | `/WEN` (1 de 12 termos; 11 restantes sempre falsos) |
| 22 | CS_U12N | combinacional | 1/1 | 1 | `/U12EN` (1 de 10 termos; 9 restantes sempre falsos) |
| 23 | WE_U12N | combinacional | 1/1 | 1 | `WEDN + Y3N` (2 de 8 termos; 6 restantes sempre falsos) |

- Enumeração exaustiva: 10 entradas (Y1N, Y2N, Y3N, WEN, WEDN, AP9, U12EN, AP10, CLKDA, MSPULSE) x 1 estado(s) (sem registradores) = **1024 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

### gal-controle-b.jed

- Fonte: `gal-controle-b.pld` (VRAM2 U22 GAL controle B combinacional (decodes COL32 TXH/RHCH/MCS))
- JEDEC: 2002 bytes, QP24, QF5892, F0, G0, checksum de fusíveis C9D7C, checksum de transmissão 9AF0, SHA-256 `0eacb0d985c909e6841c77aec976980e4fc850d2a97f446be0aa07eecf327de1`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | RHCH | combinacional | 1/1 | 1 | `AG80*AS80` (1 de 8 termos; 7 restantes sempre falsos) |
| 15 | FONTADDR | combinacional | 1/1 | 1 | `AG80*/ATTREN*FONTEN*Y3N + /ATTREN*FONTEN*Y3N*/AS80 + /ATTREN*FONTEN*/CSS80*Y3N + /ATTREN*FONTEN*Y3N*IE80 + /ATTRPH*FONTEN*Y3N*/MSWIN` (5 de 10 termos; 5 restantes sempre falsos) |
| 16 | MCS | combinacional | 1/1 | 1 | `AG80*/AS80*IE80` (1 de 12 termos; 11 restantes sempre falsos) |
| 17 | U12EN | combinacional | 1/1 | 1 | `ATTREN + FONTEN + /Y3N + AG80*AS80 + AG80*/AS80*IE80 + /AG80*CSS80*AS80*/IE80` (6 de 14 termos; 8 restantes sempre falsos) |
| 18 | FONTSEL | combinacional | 1/1 | 1 | `/AG80*FONTEN*/AS80*IE80*/ATTREFF + FONTEN*/ATB7*/ATB6*ATB5*ATTREFF` (2 de 16 termos; 14 restantes sempre falsos) |
| 19 | NC19 | combinacional | 1/1 | 1 | `0` (0 de 16 termos; 16 restantes sempre falsos) |
| 20 | NC20 | combinacional | 1/1 | 1 | `0` (0 de 14 termos; 14 restantes sempre falsos) |
| 21 | ATTREFF | combinacional | 1/1 | 1 | `/AG80*ATTREN + ATTREN*/AS80*/IE80 + /AG80*CSS80*AS80*/IE80` (3 de 12 termos; 9 restantes sempre falsos) |
| 22 | NC22 | combinacional | 1/1 | 1 | `0` (0 de 10 termos; 10 restantes sempre falsos) |
| 23 | NC23 | combinacional | 1/1 | 1 | `0` (0 de 8 termos; 8 restantes sempre falsos) |

- Enumeração exaustiva: 12 entradas (ATTRPH, AG80, ATTREN, FONTEN, CSS80, Y3N, AS80, IE80, ATB7, ATB6, ATB5, MSWIN) x 1 estado(s) (sem registradores) = **4096 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

### gal-estado.jed

- Fonte: `gal-estado.pld` (VRAM2 U4 GAL estado registrada (sequencia magica + REGION interno))
- JEDEC: 1545 bytes, QP24, QF5892, F0, G0, checksum de fusíveis C7321, checksum de transmissão 4153, SHA-256 `12da8b2b795477370ef8de747b01a48f18b47a8266dc65b0527fca5432d8c263`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | S0 | registrada | 1/0 | 1 | `D7*D5*D2*D0*REGION` (1 de 8 termos; 7 restantes sempre falsos) |
| 15 | S1 | registrada | 1/0 | 1 | `S0*/S1*REGION*P0 + D7*D5*D2*D0*/S0*S1*REGION` (2 de 10 termos; 8 restantes sempre falsos) |
| 16 | ATTR_Q | registrada | 1/0 | 1 | `ATTR_Q*/EXEC + D6*EXEC` (2 de 12 termos; 10 restantes sempre falsos) |
| 17 | NC17 | combinacional | 1/1 | 1 | `0` (0 de 14 termos; 14 restantes sempre falsos) |
| 18 | NC18 | combinacional | 1/1 | 1 | `0` (0 de 16 termos; 16 restantes sempre falsos) |
| 19 | FONT_Q | registrada | 1/0 | 1 | `D1*EXEC + FONT_Q*/EXEC` (2 de 16 termos; 14 restantes sempre falsos) |
| 20 | NC20 | combinacional | 1/1 | 1 | `0` (0 de 14 termos; 14 restantes sempre falsos) |
| 21 | REGION | combinacional | 1/1 | 1 | `/Y3N*A10*A9` (1 de 12 termos; 11 restantes sempre falsos) |
| 22 | P0 | combinacional | 1/1 | 1 | `/D7*/D5*/D0` (1 de 10 termos; 9 restantes sempre falsos) |
| 23 | EXEC | combinacional | 1/1 | 1 | `S0*S1*REGION*P0` (1 de 8 termos; 7 restantes sempre falsos) |

- Enumeração exaustiva: 9 entradas (Y3N, D7, D6, D5, A10, A9, D2, D1, D0) x 16 estado(s) (S0, S1, ATTR_Q, FONT_Q) = **8192 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

Simulação da sequência mágica (escritas em $9FFF, clock na borda de subida do /WE):

- escrita $A5 -> {'S0': 1, 'S1': 0, 'ATTR_Q': 0, 'FONT_Q': 0}
- escrita $5A -> {'S0': 0, 'S1': 1, 'ATTR_Q': 0, 'FONT_Q': 0}
- escrita $A5 -> {'S0': 1, 'S1': 1, 'ATTR_Q': 0, 'FONT_Q': 0}
- escrita $42 -> {'S0': 0, 'S1': 0, 'ATTR_Q': 1, 'FONT_Q': 1}
- escrita $A5 -> {'S0': 1, 'S1': 0, 'ATTR_Q': 1, 'FONT_Q': 1}
- escrita $5A -> {'S0': 0, 'S1': 1, 'ATTR_Q': 1, 'FONT_Q': 1}
- escrita $A5 -> {'S0': 1, 'S1': 1, 'ATTR_Q': 1, 'FONT_Q': 1}
- escrita $00 -> {'S0': 0, 'S1': 0, 'ATTR_Q': 0, 'FONT_Q': 0}
- escrita fora da região ($9E00-$9FFF) após o primeiro $A5 reinicia o estado para 00, como mandam as equações.

## Gravador

Pendente de conferência no Xgpro: não há, nos arquivos locais do projeto nem na memória registrada, lista de dispositivos do XGecu T48 que confirme ATF22V10/GAL22V10. Os arquivos .jed estão no formato JEDEC padrão da GAL22V10 (QP24, QF5892); antes de gravar, confirmar no software do gravador que o dispositivo escolhido é ATF22V10/GAL22V10 DIP-24 e conferir o reset de power-up dos registradores no datasheet do fabricante do chip comprado.

