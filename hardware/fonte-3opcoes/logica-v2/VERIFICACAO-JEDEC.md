# VRAM2 - verificação dos JEDEC das GAL22V10

> Nota v2 (código 8 bits, 25/12/2026): as três GALs **não mudaram** —
> equações, `.pld` e `.jed` idênticos aos da v1 (`logica/`, md5 conferidos);
> todo o delta v2 (FA7–FA10, branco, INV_NF) é discreto (U30–U32 + gates
> reserva de U24/U29). Verificação refeita nesta pasta com
> `verificar_jedec_3op.py` sobre os três pares: 4.096 + 2.048 + 65.536
> casos, 0 divergências, checksums de fusíveis CA672 / C11D7 / C91F3.
>
> Nota da frente 3 opções: relatório gerado com `verificar_jedec_3op.py`,
> cópia local de `../../esquematico/ferramentas/verificar_jedec.py` com uma
> única adaptação (9 linhas): o teste embutido da sequência mágica aceita a
> entrada REGION_IN discreta da GAL de estado nova no lugar de Y3N/A10/A9.
> Compilação com a ferramenta original, sem alteração:
> `gal22v10.py gal-controle-a.pld gal-controle-a.jed` (idem B e estado).

Preparado por Marcelo Coelho Silva.

Relatório gerado por `ferramentas/verificar_jedec.py`, que decodifica os fusíveis dos arquivos .jed de volta para termos de produto e compara, por enumeração exaustiva, com as equações dos arquivos .pld. A decodificação usa o mapa de fusíveis da GAL22V10 do datasheet da Lattice (matriz 132x44, AR na linha 0, blocos dos pinos 23 a 14 com OE primeiro, SP na linha 131, S0/S1 em 5808-5827, assinatura em 5828-5891), compatível com a ATF22V10. A prova cobre a codificação das equações nesse mapa; não substitui a conferência do suporte a ATF22V10/GAL22V10 no software do gravador nem o teste em hardware.

### gal-controle-a.jed

- Fonte: `gal-controle-a.pld` (VRAM2-3OP U3 GAL controle A combinacional (6264 + CS/WE/245 de U2/U12))
- JEDEC: 2057 bytes, QP24, QF5892, F0, G0, checksum de fusíveis CA672, checksum de transmissão A2C5, SHA-256 `3c7c4ca667292c22a2a92e4a5bf7b71729f04824352e78258fb2d77a1b42a90e`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | A11_64 | combinacional | 1/1 | 1 | `/Y1N + /Y3N` (2 de 8 termos; 6 restantes sempre falsos) |
| 15 | A12_64 | combinacional | 1/1 | 1 | `/Y2N + /Y3N` (2 de 10 termos; 8 restantes sempre falsos) |
| 16 | CS2_64 | combinacional | 1/1 | 1 | `/TOPEN + Y3N` (2 de 12 termos; 10 restantes sempre falsos) |
| 17 | WE64N | combinacional | 1/1 | 1 | `WEDN + /Y3N*TOPEN` (2 de 14 termos; 12 restantes sempre falsos) |
| 18 | CS16N | combinacional | 1/1 | 1 | `/U2EN` (1 de 16 termos; 15 restantes sempre falsos) |
| 19 | WE16N | combinacional | 1/1 | 1 | `/U2CPU + WEDN + Y3N` (3 de 16 termos; 13 restantes sempre falsos) |
| 20 | G245N | combinacional | 1/1 | 1 | `/U2CPU + Y3N` (2 de 14 termos; 12 restantes sempre falsos) |
| 21 | DIR245 | combinacional | 1/1 | 1 | `/WEN` (1 de 12 termos; 11 restantes sempre falsos) |
| 22 | CS12N | combinacional | 1/1 | 1 | `/U12EN` (1 de 10 termos; 9 restantes sempre falsos) |
| 23 | WE12N | combinacional | 1/1 | 1 | `/U12CPU + WEDN + Y3N` (3 de 8 termos; 5 restantes sempre falsos) |

- Enumeração exaustiva: 12 entradas (Y1N, Y2N, Y3N, WEN, WEDN, U2EN, U2CPU, TOPEN, U12EN, U12CPU, MODE1, MODE0) x 1 estado(s) (sem registradores) = **4096 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

### gal-controle-b.jed

- Fonte: `gal-controle-b.pld` (VRAM2-3OP U22 GAL controle B combinacional (modo/enables/endereco U2))
- JEDEC: 3200 bytes, QP24, QF5892, F0, G0, checksum de fusíveis C11D7, checksum de transmissão 7F5D, SHA-256 `408d553a1cdb5733b7835fa2e02685f0c5e0c00a9f7edd7bd74071447f565e10`
- AR (linha 0) e SP (linha 131): linhas zeradas (todos os literais ligados), termos sempre falsos - sem reset/preset assíncrono programado.
- Assinatura (fusíveis 5828-5891): apagada (todos em 1)

| Pino | Nome | Modo | S0/S1 | OE | Termos decodificados |
|---:|---|---|---|---|---|
| 14 | TOPEN | combinacional | 1/1 | 1 | `ATTREN*/FONTEN + /MODE0*ATTREN + MODE1*ATTREN + MODE0*FONTEN + MODE1*FONTEN + MODE0*MODE1*MAPQ` (6 de 8 termos; 2 restantes sempre falsos) |
| 15 | U2EN | combinacional | 1/1 | 1 | `ATTREN*/FONTEN + /MODE0*ATTREN + MODE1*ATTREN + /MODE0*MODE1*FONTEN + MODE0*/MODE1*FONTEN + MODE0*MODE1*FONTEN*/MAPQ*/Y3N` (6 de 10 termos; 4 restantes sempre falsos) |
| 16 | U2CPU | combinacional | 1/1 | 1 | `/MODE0*ATTREN*/Y3N + ATTREN*/FONTEN*/MAPQ*/Y3N + /MODE1*ATTREN*/FONTEN*/Y3N + MODE1*ATTREN*/MAPQ*/Y3N + MODE0*FONTEN*/MAPQ*/Y3N + MODE1*FONTEN*/MAPQ*/Y3N + /MODE0*MODE1*FONTEN*/Y3N + MODE0*/MODE1*FONTEN*/Y3N` (8 de 12 termos; 4 restantes sempre falsos) |
| 17 | U12EN | combinacional | 1/1 | 1 | `MODE0*MODE1*FONTEN + MODE0*MODE1*MAPQ*/Y3N` (2 de 14 termos; 12 restantes sempre falsos) |
| 18 | A9NF | combinacional | 1/1 | 1 | `/Y3N*AP9 + MODE0*Y3N*PG0 + /MODE1*Y3N*PG0 + /MODE0*MODE1*ATTREN*Y3N` (4 de 16 termos; 12 restantes sempre falsos) |
| 19 | A10NF | combinacional | 1/1 | 1 | `/Y3N*AP10 + MODE0*Y3N*PG1 + /MODE1*Y3N*PG1 + /MODE0*MODE1*ATTREN*Y3N` (4 de 16 termos; 12 restantes sempre falsos) |
| 20 | FONTADDR | combinacional | 1/1 | 1 | `MODE0*/MODE1*FONTEN*Y3N + /MODE0*MODE1*/ATTREN*FONTEN*Y3N + /MODE0*MODE1*FONTEN*Y3N*PHASE` (3 de 14 termos; 11 restantes sempre falsos) |
| 21 | ATTREFF | combinacional | 1/1 | 1 | `ATTREN*/FONTEN + /MODE0*ATTREN + MODE1*ATTREN` (3 de 12 termos; 9 restantes sempre falsos) |
| 22 | U12CPU | combinacional | 1/1 | 1 | `MODE0*MODE1*MAPQ*/Y3N` (1 de 10 termos; 9 restantes sempre falsos) |
| 23 | G245BN | combinacional | 1/1 | 1 | `/MAPQ + /MODE0 + /MODE1 + Y3N` (4 de 8 termos; 4 restantes sempre falsos) |

- Enumeração exaustiva: 11 entradas (MODE0, MODE1, ATTREN, FONTEN, MAPQ, Y3N, PHASE, PG0, PG1, AP9, AP10) x 1 estado(s) (sem registradores) = **2048 casos, 0 divergências** nas saídas combinacionais, no próximo estado e no OE.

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

