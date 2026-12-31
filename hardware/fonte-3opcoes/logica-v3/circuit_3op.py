#!/usr/bin/env python3
"""Netlist da VRAM2 - TXH + mapa glifos/atributos no U12 + RH/CH/MCS, 2 chips (31/12/2026).

Especificacoes de Marcelo (28/12/2026): (1) TXH: no SG4 da COL32
(A/G=0,A/S=1,INT/EXT=0), CSS=1 ativa o modo hibrido -- pinos de modo
do MC6847 celula a celula da tabela de atributos, INV=bit0 do atributo
(bit7 do caractere sem efeito sobre o INV); CSS=0 no SG4 e demais
modos, comportamento anterior. (2) Mapa: glifos 128x12=1.536 B no
inicio do ultimo chip de 2 KiB ($9800-$9DFF) e atributos nos ultimos
512 B ($9E00-$9FFF), um plano so. (3) Autorizado 2 chips se facilitar
e simplificar -- adotado: U1 6264 fornece 6 KiB de tela ($8000-$97FF,
/Y0+/Y1+/Y2, A11/A12 da GAL A) e U12 6116 2 KiB glifos+atributos
($9800-$9FFF, /Y3, nao lido pelo MC6847). Saem U2 6116 e U21 245.
Codigo (U1) le em paralelo com a fase atributo do U12; atributo e
glifo estao no mesmo chip: fases como na dividida da v2 -- atributo
capturado no latch U8 a ~150 ns, mux de endereco do U12 (U13-U15)
troca para o glifo a ~240 ns (PHASE_EFF), byte de pontos em DDc a
~340-370 ns. Formato unico 128x12 (256x8 extinto, JP8 obsoleto),
modos JP5/JP6 e planos JP2/JP3 obsoletos (um plano so), bits PG/MAP
do comando magico ignorados. TXH ignora JP1/ATTR_EN e o bit de
atributo do comando magico; fonte por celula alfa-externa do
atributo se FONT_EN ligado. Reconstrucao 31/12/2026 (especificacao vigente de Marcelo):
TXH %010xxx1x; graficos normais %100xxxxx; MCS %101xxxxx (TABG
2 bits/byte lido, 1o bit do par CG6/RG6, 2o paleta); RHy %110xxxxx
(RH1/2/3/6, GM dos RG 001/011/101/111) e CHy %111xxxxx (CH1/2/3/6,
GM dos CG 000/010/100/110), os dois com TABG 1 bit/byte lido
selecionando a paleta (CSS) e GM vindo da COL32, sem forcar GM.
Sinal RHCH=AG80*AS80 cobre RH e CH. No MCS, GM forcado
GM2=GM1=1, GM0=bit alto do par (0=CG6 GM=110, 1=RG6 GM=111),
CSS=bit baixo; GM_FORCE so no MCS. TABG RH/CH em $9800-$9AFF
(768 B, 1 bit por byte de tela, byte da TABG = 8 bytes de tela,
bit = indice&7) e TABG MCS em $9800-$9DFF (1536 B, byte da TABG
= 4 bytes lidos), sobrescrevendo os glifos por desenho; atributos
$9E00-$9FFF intactos.
Ver ESQUEMATICO-3OPCOES.md.
"""
# ref: (value, footprint_lib, footprint_name, {pin: net}, dnp, desc)
COMPS = {}
def C(ref, value, lib, fp, pins, dnp=False, desc=""):
    COMPS[ref] = dict(ref=ref, value=value, lib=lib, fp=fp,
                      pins={str(k): v for k, v in pins.items()}, dnp=dnp, desc=desc)

DIP = "Package_DIP"
SO = "Package_SO"
SOIC14 = "SOIC-14_3.9x8.7mm_P1.27mm"
SOIC16 = "SOIC-16_3.9x9.9mm_P1.27mm"
SOIC20 = "SOIC-20_3.9x12.8mm_P1.27mm"

# ---- J1 conector plaquinha 28p (torneados, face baixo) ----
C("J1", "Pinos torneados 2x14 (mae U18)", DIP, "DIP-28_W15.24mm", {
 1:"nY0",2:"nY1",3:"Ap7",4:"Ap6",5:"Ap5",6:"Ap4",7:"Ap3",8:"Ap2",9:"Ap1",10:"Ap0",
 11:"Dp0",12:"Dp1",13:"Dp2",14:"GND",15:"Dp3",16:"Dp4",17:"Dp5",18:"Dp6",19:"Dp7",
 20:"GND",21:"Ap10",22:"GND",23:"nWE",24:"Ap9",25:"Ap8",26:"+5V",27:"nY3",28:"nY2"},
 desc="Conector da plaquinha, pinos torneados macho na face de baixo")

# ---- J2 pinos torneados MC6847 (lado mae) / J2S soquete (lado chip) ----
# DD separado: mae = DDm0-7 (dado da tela), chip = DDc0-7 (saida do mux DD).
# RP/nFS/nHS com tap para o contador de linha U11 (passagem mantida).
j2m = {1:"GND",2:"DDm6",3:"DDm0",4:"DDm1",5:"DDm2",6:"DDm3",7:"DDm4",8:"DDm5",9:"CHB",
 10:"PHIB",11:"PHIA",12:"nMS",13:"DA5",14:"DA6",15:"DA7",16:"DA8",17:"+5V",
 18:"DA9",19:"DA10",20:"DA11",21:"DA12",22:"DA0",23:"DA1",24:"DA2",25:"DA3",
 26:"DA4",27:"GM2_80",28:"Y",29:"GM1_80",30:"GM0_80",31:"IE80",32:"INV_MAE",
 33:"CLK",34:"AS80",35:"AG80",36:"RP",37:"nFS",38:"nHS",39:"CSS80",40:"DDm7"}
j2s = dict(j2m); j2s.update({2:"DDc6",3:"DDc0",4:"DDc1",5:"DDc2",6:"DDc3",7:"DDc4",
 8:"DDc5",40:"DDc7",27:"GM2_C",29:"GM1_C",30:"GM0_C",31:"IE_C",32:"INV_C",
 34:"AS_C",35:"AG_C",39:"CSS_C"})
C("J2", "Pinos torneados 2x20 (mae MC6847)", DIP, "DIP-40_W15.24mm", j2m,
  desc="Interposer lado mae, pinos torneados na face de baixo (pino quadrado proibido)")
C("J2S", "Soquete torneado DIP40 (MC6847)", DIP, "DIP-40_W15.24mm_Socket", j2s,
  desc="Soquete do MC6847 face cima, deslocado +2,54x +2,54y dos pinos torneados")

# ---- U1 6264 6KiB tela (2 chips: U1 tela + U12 glifos/atributos) ----
C("U1", "6264 SRAM 6KiB tela (soquete DIP28)", DIP, "DIP-28_W15.24mm_Socket", {
 1:None,2:"A12_64",3:"Ap7",4:"Ap6",5:"Ap5",6:"Ap4",7:"Ap3",8:"Ap2",9:"Ap1",10:"Ap0",
 11:"Dp0",12:"Dp1",13:"Dp2",14:"GND",15:"Dp3",16:"Dp4",17:"Dp5",18:"Dp6",19:"Dp7",
 20:"GND",21:"Ap10",22:"nWE",23:"A11_64",24:"Ap9",25:"Ap8",26:"CS2_64",27:"nWE64",28:"+5V"},
 desc="Fornece 6 KiB $8000-$97FF (/Y0+/Y1+/Y2); A11/A12 da GAL A (/Y1//Y2), CS2=/Y3 inativo; 2 KiB do 6264 inacessiveis")

# ---- U3 GAL controle A / U22 GAL controle B / U4 GAL estado ----
C("U3", "ATF22V10C GAL controle A (soquete DIP24 estreito)", DIP, "DIP-24_W7.62mm_Socket", {
 1:"nY1",2:"nY2",3:"nY3",4:"nWE",5:"nWE_D",6:"GND",7:"U12_EN",8:"GND",
 9:"GND",10:"GND",11:"GND",12:"GND",13:"GND",14:"A11_64",15:"A12_64",
 16:"CS2_64",17:"nWE64",18:None,19:None,20:None,21:"DIR245",22:"nCS_U12",
 23:"nWE_U12",24:"+5V"}, desc="gal-controle-a.pld/.jed 2 chips; A11/A12/CS2 do 6264 6KiB; entradas 6,8-11,13 reserva; saidas 18,19,20 reserva sempre 0")
C("U22", "ATF22V10C GAL controle B (soquete DIP24 estreito)", DIP, "DIP-24_W7.62mm_Socket", {
 1:"PHASE_EFF",2:"RHCH",3:"ATTR_EN",4:"FONT_EN",5:"FONT_SEL_RAW",6:"nY3",7:"nY2",
 8:"nMCS",9:"IE80",10:"Ap9",11:"Ap10",12:"GND",13:"TXH",14:"FONT_SEL",15:"FONT_ADDR_U12",
 16:"MCS",17:"U12_EN",18:"A9_NF",19:"A10_NF",20:None,21:"ATTR_EFF_RAW",22:"GM_FORCE",23:None,
 23:None,24:"+5V"}, desc="gal-controle-b.pld/.jed TXH+mapa+RH/CH/MCS; pino1 PHASE_EFF, pino2 RHCH, pino8 nMCS, pino13 TXH, pino16 MCS, pino22 GM_FORCE (so MCS); pino9 IE80 sem uso nas equacoes, rede mantida")
C("U4", "ATF22V10C GAL estado (soquete DIP24 estreito)", DIP, "DIP-24_W7.62mm_Socket", {
 1:"nWE",2:"REGION_IN",3:"Dp7",4:"Dp6",5:"Dp5",6:"Dp4",7:"Dp3",8:"Dp2",9:"Dp1",
 10:"Dp0",11:"GND",12:"GND",13:"GND",14:"S0",15:"S1",16:"ATTR_Q",17:"PG0_Q",
 18:"PG1_Q",19:"FONT_Q",20:"MAP_Q",21:"REGION",22:"P0",23:"EXEC",24:"+5V"},
 desc="gal-estado.pld/.jed; REGION_IN discreto (U28/U29), FONT_Q/MAP_Q pinos 19/20")

# ---- U5/U6 74HCT157 mux de modo (SOIC), selecao ATTR_EFF ----
C("U5", "74HCT157 mux modo SOIC", SO, SOIC16, {
 1:"ATTR_EFF",2:"AG80",3:"ATB7",4:"AG_C",5:"AS_SRC",6:"ATB6",7:"AS_C",8:"GND",
 9:"IE_C",10:"ATB5",11:"IE80",12:"GM0_MUX",13:"ATB4",14:"GM0_80",15:"GND",16:"+5V"})
C("U6", "74HCT157 mux modo SOIC", SO, SOIC16, {
 1:"ATTR_EFF",2:"GM1_80",3:"ATB3",4:"GM1_MUX",5:"GM2_80",6:"ATB2",7:"GM2_MUX",8:"GND",
 9:"CSS_MUX",10:"ATB1",11:"CSS80",12:"INV_C",13:"ATB0",14:"Dp7",15:"GND",16:"+5V"})
# INV_C = ATTR_EFF ? ATB0 : Dp7 (128 glifos: bit7 e o inverso sem atributo)

# ---- U7 74HCT245 (SOIC): glifos/atributo U12 <-> Dp, /G=/Y3 ----
u7 = {1:"DIR245",10:"GND",19:"nY3",20:"+5V"}
for i in range(8): u7[2+i] = f"Dp{i}"; u7[18-i] = f"AT{i}"
C("U7", "74HCT245 acesso CPU U12 glifos/atributo SOIC", SO, SOIC20, u7)

# ---- U8 74HCT574 latch atributo (SOIC, sempre populado, ATB=ATL direto) ----
u8 = {1:"GND",10:"GND",11:"CLK574",20:"+5V"}
for i in range(8): u8[2+i] = f"AT{i}"; u8[19-i] = f"ATB{i}"
C("U8", "74HCT574 latch atributo SOIC", SO, SOIC20, u8,
  desc="Sempre populado; Q=ATB direto, sem 0R direto/latch")

# ---- U9/U23 74HCT14 Schmitt atrasos (SOIC) ----
C("U9", "74HCT14 Schmitt atrasos nWE/DA0 SOIC", SO, SOIC14, {
 1:"nWE_RC",2:"nWE_D1",3:"nWE_D1",4:"nWE_D",5:"DA0_RC1",6:"DA0_N1",7:"GND",
 8:"DA0_D150",9:"DA0_N1",10:"DA0_N2",11:"DA0_RC2",12:"DA0_D240",13:"DA0_N2",14:"+5V"},
 desc="DA0_D150 ~150ns e DA0_D240 ~240ns apos a fronteira da celula")
C("U23", "74HCT14 Schmitt atrasos nMS/clock161 SOIC", SO, SOIC14, {
 1:"nMS_RC1",2:"nMS_N1",3:"nMS_N1",4:"nMS_D150",5:"nMS_RC2",6:"nMS_N2",7:"GND",
 8:"nMS_D240",9:"nMS_N2",10:"CLK161",11:"nHS",12:None,13:"GND",14:"+5V"},
 desc="CLK161 = NOT /HS (borda de subida no fim da linha ativa)")

# ---- U10/U28 74HCT86 XOR fase/captura (SOIC) ----
C("U10", "74HCT86 XOR captura/fase SOIC", SO, SOIC14, {
 1:"DA0_D150",2:"DA0_D240",3:"CLK_DA",4:"DA0",5:"DA0_D240",6:"ATTR_PHASE",
 7:"GND",8:"FONT_PHASE",9:"+5V",10:"ATTR_PHASE",11:"nATTR_EFF",12:"+5V",
 13:"ATTR_EFF",14:"+5V"},
 desc="CLK_DA captura; ATTR_PHASE=DA0 XOR DA0_D240, FONT_PHASE=NOT ATTR_PHASE (fases atributo/glifo no U12)")
C("U28", "74HCT86 XOR janela nMS SOIC", SO, SOIC14, {
 1:"nMS",2:"nMS_D240",3:"MS_WIN",4:"nMS_D150",5:"nMS_D240",6:"MS_PULSE",
 7:"GND",8:"nMS_WIN",9:"+5V",10:"MS_WIN",11:"Y3A",12:"+5V",13:"nY3",14:"+5V"},
 desc="MS_WIN janela pos-/MS mascara a fase; MS_PULSE recaptura; Y3A=NOT /Y3")

# ---- U11 74HCT161 contador de linha (SOIC) ----
C("U11", "74HCT161 contador linha SOIC", SO, SOIC16, {
 1:"nFS",2:"CLK161",3:"PRE0",4:"PRE1",5:"PRE2",6:"PRE3",7:"+5V",8:"GND",
 9:"RP",10:"+5V",11:"LIN3",12:"LIN2",13:"LIN1",14:"LIN0",15:None,16:"+5V"},
 desc="/CLR=/FS assincrono, /LOAD=RP sincrono, preset PRE3-0=0000 (R301-308)")

# ---- U12 6116 extensao atributo (DIP24 soquete, sempre populado) ----
C("U12", "6116 SRAM 2KiB glifos/atributos (soquete)", DIP, "DIP-24_W15.24mm_Socket", {
 1:"UA7_F",2:"UA6_F",3:"UA5_F",4:"UA4_F",5:"UA3_F",6:"UA2_F",7:"UA1_F",8:"UA0_F",9:"AT0",10:"AT1",
 11:"AT2",12:"GND",13:"AT3",14:"AT4",15:"AT5",16:"AT6",17:"AT7",18:"nCS_U12",
 19:"UA10_F",20:"nWE",21:"nWE_U12",22:"UA9_F",23:"UA8_F",24:"+5V"},
 desc="Ultimo chip $9800-$9FFF (/Y3), nao lido pelo MC6847; glifos 128x12 $9800-$9DFF + atributos $9E00-$9FFF; endereco UA via mux U13-U15 (atributo/CPU x glifo)")

# ---- U13-U15 mux endereco U12 (157 SOIC, S=FONT_ADDR_U12) ----
def mux157(ref, sel, chans, dnp=False, desc="", gen="GND"):
    # chans: lista de 4 (A, B, Y); gen = rede do /G (pino 15)
    p = {1:sel, 8:"GND", 15:gen, 16:"+5V"}
    pos = [(2,3,4),(5,6,7),(11,10,9),(14,13,12)]
    for (a,b,y),(pa,pb,py) in zip(chans,pos):
        p[pa]=a; p[pb]=b; p[py]=y
    C(ref, "74HCT157 mux SOIC", SO, SOIC16, p, dnp=dnp, desc=desc)

mux157("U13","FONT_ADDR_U12",[("Ap0","Dp0","UA0_M"),("Ap1","Dp1","UA1_M"),
       ("Ap2","Dp2","UA2_M"),("Ap3","Dp3","UA3_M")],desc="Endereco U12 A0-3: atributo/CPU Ap x glifo codigo7 (UA*_M, RH/CH sobrescreve)")
mux157("U14","FONT_ADDR_U12",[("Ap4","Dp4","UA4_M"),("Ap5","Dp5","UA5_M"),
       ("Ap6","Dp6","UA6_M"),("Ap7","LIN0","UA7_M")],desc="Endereco U12 A4-7 (B=Dp4-6,LIN0)")
mux157("U15","FONT_ADDR_U12",[("Ap8","LIN1","UA8_M"),("A9_NF","LIN2","UA9_M"),
       ("A10_NF","LIN3","UA10_M"),("GND","GND",None)],desc="Endereco U12 A8-10: A9/A10_NF (CPU Ap9/10, varredura 1/1 plano $9E00) x LIN1-3")

# ---- U16/U17 mux DD (157 SOIC, S=FONT_SEL): A=DDm, B=FONT, Y=DDc ----
mux157("U16","FONT_SEL",[(f"DDm{i}",f"FONT{i}",f"DDc{i}") for i in range(4)],
       desc="Mux DD bits 0-3; /G=GND (128x12 sem branco)")
mux157("U17","FONT_SEL",[(f"DDm{i}",f"FONT{i}",f"DDc{i}") for i in range(4,8)],
       desc="Mux DD bits 4-7; /G=GND")

# (v3: U18-U20 mux do U12 eliminados; U12 endereca direto)
# ---- U24 74HCT32 OR / U25 74HCT00 NAND / U26,U27,U29 74HCT08 AND (SOIC) ----
def gates14(ref, value, gs, desc=""):
    # gs: lista de 4 (in1, in2, out)
    p = {7:"GND", 14:"+5V"}
    pos = [(1,2,3),(4,5,6),(9,10,8),(12,13,11)]
    for (a,b,y),(pa,pb,py) in zip(gs,pos):
        p[pa]=a; p[pb]=b; p[py]=y
    C(ref, value, SO, SOIC14, p, desc=desc)

gates14("U24","74HCT32 OR SOIC",[("CLK_DA","MS_PULSE","CLK574"),
        ("ALPHA_A","ALPHA_B","ALPHA"),("nAG80","AS80","MCS_N1"),
        ("MCS_N1","nIE80","nMCS")],desc="CLK574, ALPHA; nMCS=NOT(AG80*/AS80*IE80) via NOR (MCS=%101xxxxx)")
gates14("U25","74HCT00 NAND inversoes SOIC",[("ATB7","ATB7","nATB7"),
        ("ATB6","ATB6","nATB6"),("AG80","AG80","nAG80"),
        ("AS_SRC","AS_SRC","nAS_SRC")],desc="Inversoes p/ selecao FONT_SEL")
gates14("U26","74HCT08 AND SOIC",[("ATB5","nATB7","ALPHA_ATTR1"),
        ("ALPHA_ATTR1","nATB6","ALPHA_ATTR"),("IE80","nAG80","ALPHA_80_1"),
        ("ALPHA_80_1","nAS_SRC","ALPHA_80")],desc="Celula alfanumerica externa")
gates14("U27","74HCT08 AND SOIC",[("ATTR_EFF","ALPHA_ATTR","ALPHA_A"),
        ("nATTR_EFF","ALPHA_80","ALPHA_B"),("ALPHA","FONT_EN","FONT_SEL1"),
        ("FONT_SEL1","+5V","FONT_SEL_RAW")],desc="FONT_SEL_RAW = FONT_EN AND ALPHA (sem modos, sem mascara /Y2: glifo no U12)")
gates14("U29","74HCT08 AND SOIC",[("Ap10","Ap9","REGION1"),
        ("REGION1","Y3A","REGION_IN"),("FONT_PHASE","nMS_WIN","PHASE_EFF"),
        ("ATTR_EFF1","nMCS","ATTR_EFF")],desc="REGION_IN; PHASE_EFF; ATTR_EFF suprimido RH/CH/MCS")

# ---- U30 mux RH/CH (157 SOIC, S=RHCH) / U31 AND / U32 NAND ----
# FA7-10 = LIN0-3 direto nos mux U14/U15. No RH/CH, U30
# sobrescreve UA8-10 com o endereco TABG alto e CSS_TA com o bit TABG.
mux157("U30","RHCH",[("UA8_M","A11_64","UA8"),("UA9_M","A12_64","UA9"),
       ("UA10_M","GND","UA10"),("CSS_MUX","TABG_BIT","CSS_TA")],
       desc="RH/CH: UA8=A11_64 UA9=A12_64 UA10=0 (TABG $9800-$9AFF), CSS_TA=TABG_BIT (paleta); GM da COL32, sem forcar")
gates14("U31","74HCT08 AND SOIC",[("nAG80","AS80","TXH1"),
        ("nIE80","CSS80","TXH2"),("TXH2","TXH1","TXH"),
        ("ATTR_EFF_RAW","nRHCH","ATTR_EFF1")],
        desc="TXH=/AG80*AS80*/IE80*CSS80 (%010xxx1x); ATTR_EFF suprimido no RH/CH (GM da COL32, CSS da TABG)")
gates14("U32","74HCT00 NAND SOIC",[("IE80","IE80","nIE80"),
        ("AG80","AS80","nRHCH_1"),("nRHCH_1","nRHCH_1","RHCH"),
        ("RHCH","RHCH","nRHCH")],
        desc="nIE80 p/ TXH; RHCH=AG80*AS80 (RH %110xxxxx e CH %111xxxxx, mesmo decode TABG/CSS), nRHCH")
# ---- RH/CH: U33 mux 8:1 bit TABG + U34/U35 mux endereco TABG ----
C("U33", "74HCT151 mux 8:1 bit TABG SOIC", SO, SOIC16, {
 1:"Ap1",2:"Ap2",3:"Ap0",4:"AT3",5:"AT2",6:"AT1",7:"AT0",8:"GND",
 9:None,10:None,11:"TABG_BIT",12:"AT7",13:"AT6",14:"AT5",15:"AT4",16:"+5V"},
 desc="TABG_BIT = AT[Ap0-2] (bit indice&7 do byte TABG); /G pino7=GND, saidas Y/W")
mux157("U34","RHCH",[("UA0_M","Ap3","UA0"),("UA1_M","Ap4","UA1"),
       ("UA2_M","Ap5","UA2"),("UA3_M","Ap6","UA3")],
       desc="RH/CH: UA0-3=Ap3-6 (TABG indice>>3)")
mux157("U35","RHCH",[("UA4_M","Ap7","UA4"),("UA5_M","Ap8","UA5"),
       ("UA6_M","Ap9","UA6"),("UA7_M","Ap10","UA7")],
       desc="RH/CH: UA4-7=Ap7-10 (TABG indice>>3)")
# ---- MCS: U36 153 pares TABG + U37-U41 mux endereco/modo ----
C("U36", "74HCT153 mux duplo 4:1 pares TABG SOIC", SO, SOIC16, {
 1:"GND",2:"GND",3:"MCS_CSS",4:"AT6",5:"AT4",6:"AT2",7:"AT0",8:"GND",
 9:"MCS_GM0",10:"AT7",11:"AT5",12:"AT3",13:"AT1",14:"Ap0",15:"Ap1",16:"+5V"},
 desc="MCS_CSS=AT[2*(indice&3)] (2o bit do par, paleta), MCS_GM0=AT[2*(indice&3)+1] (1o bit, 0=CG6 1=RG6); select Ap0/Ap1, /G=GND")
mux157("U37","MCS",[("UA0","Ap2","UA0_F"),("UA1","Ap3","UA1_F"),
       ("UA2","Ap4","UA2_F"),("UA3","Ap5","UA3_F")],
       desc="MCS: UA0-3=Ap2-5 (TABG indice>>2)")
mux157("U38","MCS",[("UA4","Ap6","UA4_F"),("UA5","Ap7","UA5_F"),
       ("UA6","Ap8","UA6_F"),("UA7","Ap9","UA7_F")],
       desc="MCS: UA4-7=Ap6-9")
mux157("U39","GM_FORCE",[("GM0_MUX","GM0_IN","GM0_C"),("GM1_MUX","+5V","GM1_C"),
       ("GM2_MUX","+5V","GM2_C"),("CSS_TA","CSS_IN","CSS_C")],
       desc="GM_FORCE so no MCS: GM0=GM0_IN (CG6 110/RG6 111), GM1=GM2=+5V, CSS=CSS_IN; fora, GM do mux U5/U6 e CSS_TA")
mux157("U41","MCS",[("TABG_BIT","MCS_CSS","CSS_IN"),("+5V","MCS_GM0","GM0_IN"),
       ("GND","GND",None),("GND","GND",None)],
       desc="S=MCS: CSS_IN=MCS_CSS, GM0_IN=MCS_GM0 do par TABG; lado A (TABG_BIT/+5V) sem uso, pois GM_FORCE so liga no MCS")
mux157("U40","MCS",[("UA8","Ap10","UA8_F"),("UA9","A11_64","UA9_F"),
       ("UA10","A12_64","UA10_F"),("GND","GND",None)],
       desc="MCS: UA8=Ap10 UA9=A11_64 UA10=A12_64 (TABG $9800-$9DFF)")

# ---- Jumpers ----
PH = "Connector_PinHeader_2.54mm"
PH3 = "PinHeader_1x03_P2.54mm_Vertical"
PH2 = "PinHeader_1x02_P2.54mm_Vertical"
C("JP1", "ATTR_EN 1-2 ON 2-3 AUTO", PH, PH3, {1:"+5V",2:"ATTR_EN",3:"ATTR_Q"})
C("JP2", "PG0 OBSOLETO (um plano so) nao usar", PH, PH3, {1:"+5V",2:"PG0",3:"PG0_Q"})
C("JP3", "PG1 OBSOLETO (um plano so) nao usar", PH, PH3, {1:"+5V",2:"PG1",3:"PG1_Q"})
C("JP4", "AS 1-2 porta80 2-3 Dp7", PH, PH3, {1:"AS80",2:"AS_SRC",3:"Dp7"})
C("JP5", "MODE0 OBSOLETO nao usar", PH, PH2, {1:"+5V",2:"MODE0"},
  desc="Modos 00/01/10/11 extintos no mapa glifos/atributos U12; header mantido, sem shunt")
C("JP6", "MODE1 OBSOLETO nao usar", PH, PH2, {1:"+5V",2:"MODE1"})
C("JP7", "FONT_EN 1-2 ON 2-3 AUTO", PH, PH3, {1:"+5V",2:"FONT_EN",3:"FONT_Q"},
  desc="Sem shunt = fonte desligada (pull-down R9)")
C("JP8", "FMT8 OBSOLETO (128x12 unico) nao usar", PH, PH2, {1:"+5V",2:"FMT8"},
  desc="256x8 extinto; header mantido, sem shunt")

# ---- Resistores 0805 ----
R = ("Resistor_SMD", "R_0805_2012Metric")
for ref, val, a, b in [("R1","10k","ATTR_EN","GND"),("R2","10k","PG0","GND"),
    ("R3","10k","PG1","GND"),("R4","10k","AS_SRC","GND"),("R5","1.5k","nWE","nWE_RC"),
    ("R6","2.2k","DA0","DA0_RC1"),("R7","1.3k","DA0_D150","DA0_RC2"),
    ("R8","1k","ATTR_EN","LED_A"),("R9","10k","FONT_EN","GND"),
    ("R10","10k","MODE0","GND"),("R11","10k","MODE1","GND"),
    ("R12","1k","FONT_EN","LED_A2"),("R13","2.2k","nMS","nMS_RC1"),
    ("R14","1.3k","nMS_D150","nMS_RC2"),("R15","10k","FMT8","GND")]:
    C(ref, val, R[0], R[1], {1:a, 2:b})
for i in range(8):
    C(f"R21{i+1}", "0R FONT de AT (U12 glifo)", R[0], R[1], {1:f"AT{i}", 2:f"FONT{i}"},
      desc="FONT=AT na fase glifo (byte do U12); na fase atributo AT e atributo, mux DD nao seleciona")
for i in range(8):  # pull-downs: FONT/AT nunca flutuam (SRAM deselecionada)
    C(f"R40{i+1}", "10k pull-down FONT", R[0], R[1], {1:f"FONT{i}", 2:"GND"})
    C(f"R41{i+1}", "10k pull-down AT", R[0], R[1], {1:f"AT{i}", 2:"GND"})
for i in range(4):
    C(f"R30{i+1}", "0R preset161=0", R[0], R[1], {1:f"PRE{i}", 2:"GND"},
      desc="Preset do contador de linha = 0000 (padrao)")
    C(f"R30{i+5}", "0R preset161=1 (DNP)", R[0], R[1], {1:f"PRE{i}", 2:"+5V"},
      dnp=True, desc="Alternativa de preset por populacao; nunca junto com R301-R304 do mesmo bit")

# ---- Capacitores ----
CS = ("Capacitor_SMD", "C_0805_2012Metric")
for i in range(1, 11):
    C(f"C{i}", "100nF desacoplamento", CS[0], CS[1], {1:"+5V", 2:"GND"})
C("C11", "10uF radial J1", "Capacitor_THT", "CP_Radial_D5.0mm_P2.50mm", {1:"+5V", 2:"GND"})
C("C12", "100nF soquete MC6847", CS[0], CS[1], {1:"+5V", 2:"GND"})
C("C13", "100pF", CS[0], CS[1], {1:"nWE_RC", 2:"GND"})
C("C14", "100pF", CS[0], CS[1], {1:"DA0_RC1", 2:"GND"})
C("C15", "100pF", CS[0], CS[1], {1:"DA0_RC2", 2:"GND"})
C("C16", "10uF radial MC6847", "Capacitor_THT", "CP_Radial_D5.0mm_P2.50mm", {1:"+5V", 2:"GND"})
C("C17", "100pF", CS[0], CS[1], {1:"nMS_RC1", 2:"GND"})
C("C18", "100pF", CS[0], CS[1], {1:"nMS_RC2", 2:"GND"})
for i in range(11, 30):  # C21-C39: desacoplamento de U11-U29
    if i in (18, 19, 20):
        continue  # v3: U18-U20 eliminados, sem C28-C30
    C(f"C{i+10}", "100nF desacoplamento", CS[0], CS[1], {1:"+5V", 2:"GND"},
      desc=f"Desacoplamento U{i}")
for i in (30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41):  # C40-C51 U30-U41
    C(f"C{i+10}", "100nF desacoplamento", CS[0], CS[1], {1:"+5V", 2:"GND"},
      desc=f"Desacoplamento U{i} (v2)")

# ---- LEDs 0805: pino1 catodo, pino2 anodo ----
C("D1", "LED ATTR_EN (1=K 2=A)", "LED_SMD", "LED_0805_2012Metric", {1:"GND", 2:"LED_A"})
C("D2", "LED FONT_EN (1=K 2=A)", "LED_SMD", "LED_0805_2012Metric", {1:"GND", 2:"LED_A2"})

# ---- Test points ----
TP = ("TestPoint", "TestPoint_THTPad_D1.5mm_Drill0.7mm")
for ref, net in [("TP1","DA0"),("TP2","nHS"),("TP3","AG_C"),("TP4","nWE"),("TP5","nWE64"),
    ("TP6","CLK574"),("TP7","ATTR_EN"),("TP8","nMS"),("TP9","AT7"),("TP10","nY0"),
    ("TP11","CLK"),("TP12","GND"),("TP13","nFS"),("TP14","INV_MAE"),("TP15","FONT_EN"),
    ("TP16","FONT_SEL"),("TP17","FONT_ADDR_U12"),("TP18","LIN0"),("TP19","RP"),
    ("TP20","U12_EN"),("TP21","DDc0"),("TP22","FONT0"),("TP23","CLK161"),
    ("TP24","MAP_Q"),("TP25","FONT_SEL_RAW"),("TP26","EXEC"),("TP27","REGION"),
    ("TP28","FONT_PHASE"),("TP29","PHASE_EFF"),("TP30","ATTR_PHASE")]:
    C(ref, net, TP[0], TP[1], {1:net})
for i in range(1, 5):
    C(f"H{i}", "Furo apoio M3 3.2mm", "MountingHole", "MountingHole_3.2mm_M3", {},
      desc="Apoio/espacador (mecanico)")

# ---- Populacao unica: 2 chips VRAM, sem modos; so preset alternativo DNP ----
POPULACAO = {ref: "B123" for ref in COMPS}
for i in range(5, 9):
    POPULACAO[f"R30{i}"] = ""  # alternativa de preset, DNP em todas no padrao
