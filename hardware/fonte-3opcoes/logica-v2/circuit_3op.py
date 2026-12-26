#!/usr/bin/env python3
"""Netlist da VRAM2 tres opcoes de fonte externa (placa unica) - v2 codigo 8 bits.

v2 (25/12/2026, premissa de Marcelo): codigo de caractere de 8 bits com a
fonte externa ativa (bit7 da celula = bit7 do codigo; inverso pelo INV do
atributo). JP8/FMT8 seleciona formato: shunt=256 caracteres (opcoes 1/3:
256x8 linhas, chip inteiro; opcao 2 dividida: 256x6, fonte 1536B),
sem shunt=128x12 (formato da v1, bit7=inverso sem atributo). FA7-FA10
saem do mux U30 (S=FMT8); FA0-FA6 = Dp0-Dp6. Linhas fora do glifo
(8-11 em 256x8, 6-11 em 256x6) em branco pelo /G do mux DD (nG_DD,
DDc=0), nunca mascarando FONT_SEL (DDc cairia no byte de codigo).
INV_NF = Dp7 AND NOT(FONT_SEL AND FMT8): celula de fonte 256 sem
atributo tem INV=0; demais celulas/modos preservam Dp7. GALs inalteradas.

Mesmo formato de ../base/circuit_vram2.py. Nomes ASCII: Ap=A', Dp=D',
nX=/X, PHIA/PHIB=phiA/phiB, DDm=DD lado mae, DDc=DD lado chip (MC6847).
J2 = pinos torneados (lado mae, face baixo); J2S = soquete DIP40 (lado chip).
Populacao padrao gravada em dnp = base/opcoes 1/2. Opcao 3: popular
U12/U18/U19/U20/U21/R211-R218 e NAO popular R201-R208 (ver POPULACAO).
Logica nova em SOIC; GALs em soquete DIP24 estreito como na base;
SRAM em soquete DIP. Ver ESQUEMATICO-3OPCOES.md.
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

# ---- U1 6264 dados / U2 6116 atributo+fonte (opcoes 1/2) ----
C("U1", "6264 SRAM 8KiB (soquete)", DIP, "DIP-28_W15.24mm_Socket", {
 1:None,2:"A12_64",3:"Ap7",4:"Ap6",5:"Ap5",6:"Ap4",7:"Ap3",8:"Ap2",9:"Ap1",10:"Ap0",
 11:"Dp0",12:"Dp1",13:"Dp2",14:"GND",15:"Dp3",16:"Dp4",17:"Dp5",18:"Dp6",19:"Dp7",
 20:"GND",21:"Ap10",22:"nWE",23:"A11_64",24:"Ap9",25:"Ap8",26:"CS2_64",27:"nWE64",28:"+5V"})
C("U2", "6116 SRAM 2KiB atributo/fonte (soquete)", DIP, "DIP-24_W15.24mm_Socket", {
 1:"UA7",2:"UA6",3:"UA5",4:"UA4",5:"UA3",6:"UA2",7:"UA1",8:"UA0",9:"AT0",10:"AT1",
 11:"AT2",12:"GND",13:"AT3",14:"AT4",15:"AT5",16:"AT6",17:"AT7",18:"nCS16",
 19:"UA10",20:"nWE",21:"nWE16",22:"UA9",23:"UA8",24:"+5V"},
 desc="Endereco UA0-10 via mux U13-U15; I/O AT0-7; /OE=/WE (sem briga na janela /WE_D)")

# ---- U3 GAL controle A / U22 GAL controle B / U4 GAL estado ----
C("U3", "ATF22V10C GAL controle A (soquete DIP24 estreito)", DIP, "DIP-24_W7.62mm_Socket", {
 1:"nY1",2:"nY2",3:"nY3",4:"nWE",5:"nWE_D",6:"U2_EN",7:"U2_CPU",8:"TOP_EN",
 9:"U12_EN",10:"U12_CPU",11:"MODE1",12:"GND",13:"MODE0",14:"A11_64",15:"A12_64",
 16:"CS2_64",17:"nWE64",18:"nCS16",19:"nWE16",20:"nG245",21:"DIR245",22:"nCS12",
 23:"nWE12",24:"+5V"}, desc="gal-controle-a.pld/.jed; pino 12=GND fixo da GAL22V10")
C("U22", "ATF22V10C GAL controle B (soquete DIP24 estreito)", DIP, "DIP-24_W7.62mm_Socket", {
 1:"MODE0",2:"MODE1",3:"ATTR_EN",4:"FONT_EN",5:"MAP_Q",6:"nY3",7:"PHASE_EFF",
 8:"PG0",9:"PG1",10:"Ap9",11:"Ap10",12:"GND",13:"GND",14:"TOP_EN",15:"U2_EN",
 16:"U2_CPU",17:"U12_EN",18:"A9_NF",19:"A10_NF",20:"FONT_ADDR_U2",21:"ATTR_EFF",
 22:"U12_CPU",23:"nG245B",24:"+5V"}, desc="gal-controle-b.pld/.jed (GAL adicional, ver justificativa)")
C("U4", "ATF22V10C GAL estado (soquete DIP24 estreito)", DIP, "DIP-24_W7.62mm_Socket", {
 1:"nWE",2:"REGION_IN",3:"Dp7",4:"Dp6",5:"Dp5",6:"Dp4",7:"Dp3",8:"Dp2",9:"Dp1",
 10:"Dp0",11:"GND",12:"GND",13:"GND",14:"S0",15:"S1",16:"ATTR_Q",17:"PG0_Q",
 18:"PG1_Q",19:"FONT_Q",20:"MAP_Q",21:"REGION",22:"P0",23:"EXEC",24:"+5V"},
 desc="gal-estado.pld/.jed; REGION_IN discreto (U28/U29), FONT_Q/MAP_Q pinos 19/20")

# ---- U5/U6 74HCT157 mux de modo (SOIC), selecao ATTR_EFF ----
C("U5", "74HCT157 mux modo SOIC", SO, SOIC16, {
 1:"ATTR_EFF",2:"AG80",3:"ATB7",4:"AG_C",5:"AS_SRC",6:"ATB6",7:"AS_C",8:"GND",
 9:"IE_C",10:"ATB5",11:"IE80",12:"GM0_C",13:"ATB4",14:"GM0_80",15:"GND",16:"+5V"})
C("U6", "74HCT157 mux modo SOIC", SO, SOIC16, {
 1:"ATTR_EFF",2:"GM1_80",3:"ATB3",4:"GM1_C",5:"GM2_80",6:"ATB2",7:"GM2_C",8:"GND",
 9:"CSS_C",10:"ATB1",11:"CSS80",12:"INV_C",13:"ATB0",14:"INV_NF",15:"GND",16:"+5V"})
# INV_C = ATTR_EFF ? ATB0 : INV_NF (v2: INV_NF mascara Dp7 so na celula de fonte 256)

# ---- U7/U21 74HCT245 acesso CPU (SOIC); U21 so opcao 3 ----
u7 = {1:"DIR245",10:"GND",19:"nG245",20:"+5V"}
for i in range(8): u7[2+i] = f"Dp{i}"; u7[18-i] = f"AT{i}"
C("U7", "74HCT245 acesso CPU U2 SOIC", SO, SOIC20, u7)
u21 = {1:"DIR245",10:"GND",19:"nG245B",20:"+5V"}
for i in range(8): u21[2+i] = f"Dp{i}"; u21[18-i] = f"FIO{i}"
C("U21", "74HCT245 acesso CPU U12 SOIC (opcao 3)", SO, SOIC20, u21, dnp=True,
  desc="Popular so na opcao 3")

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
C("U10", "74HCT86 XOR fase SOIC", SO, SOIC14, {
 1:"DA0_D150",2:"DA0_D240",3:"CLK_DA",4:"DA0",5:"DA0_D240",6:"ATTR_PHASE",
 7:"GND",8:"FONT_PHASE",9:"+5V",10:"ATTR_PHASE",11:"nATTR_EFF",12:"+5V",
 13:"ATTR_EFF",14:"+5V"},
 desc="CLK_DA pulso captura; FONT_PHASE=NOT(DA0 XOR DA0_D240)")
C("U28", "74HCT86 XOR janela nMS SOIC", SO, SOIC14, {
 1:"nMS",2:"nMS_D240",3:"MS_WIN",4:"nMS_D150",5:"nMS_D240",6:"MS_PULSE",
 7:"GND",8:"nMS_WIN",9:"+5V",10:"MS_WIN",11:"Y3A",12:"+5V",13:"nY3",14:"+5V"},
 desc="MS_WIN/MS_PULSE captura pos-concessao; Y3A=NOT /Y3")

# ---- U11 74HCT161 contador de linha (SOIC) ----
C("U11", "74HCT161 contador linha SOIC", SO, SOIC16, {
 1:"nFS",2:"CLK161",3:"PRE0",4:"PRE1",5:"PRE2",6:"PRE3",7:"+5V",8:"GND",
 9:"RP",10:"+5V",11:"LIN3",12:"LIN2",13:"LIN1",14:"LIN0",15:None,16:"+5V"},
 desc="/CLR=/FS assincrono, /LOAD=RP sincrono, preset PRE3-0=0000 (R301-308)")

# ---- U12 terceiro 6116 fonte (DIP24 soquete, so opcao 3) ----
C("U12", "6116 SRAM 2KiB fonte (soquete, opcao 3)", DIP, "DIP-24_W15.24mm_Socket", {
 1:"VA7",2:"VA6",3:"VA5",4:"VA4",5:"VA3",6:"VA2",7:"VA1",8:"VA0",9:"FIO0",10:"FIO1",
 11:"FIO2",12:"GND",13:"FIO3",14:"FIO4",15:"FIO5",16:"FIO6",17:"FIO7",18:"nCS12",
 19:"VA10",20:"nWE",21:"nWE12",22:"VA9",23:"VA8",24:"+5V"}, dnp=True,
 desc="Popular so na opcao 3; endereco VA0-10 via mux U18-U20, I/O FIO0-7")

# ---- U13-U15 mux endereco U2 (157 SOIC, S=FONT_ADDR_U2) ----
def mux157(ref, sel, chans, dnp=False, desc="", gen="GND"):
    # chans: lista de 4 (A, B, Y); gen = rede do /G (pino 15)
    p = {1:sel, 8:"GND", 15:gen, 16:"+5V"}
    pos = [(2,3,4),(5,6,7),(11,10,9),(14,13,12)]
    for (a,b,y),(pa,pb,py) in zip(chans,pos):
        p[pa]=a; p[pb]=b; p[py]=y
    C(ref, "74HCT157 mux SOIC", SO, SOIC16, p, dnp=dnp, desc=desc)

mux157("U13","FONT_ADDR_U2",[("Ap0","Dp0","UA0"),("Ap1","Dp1","UA1"),
       ("Ap2","Dp2","UA2"),("Ap3","Dp3","UA3")],desc="Endereco U2 A0-3: Ap x codigo")
mux157("U14","FONT_ADDR_U2",[("Ap4","Dp4","UA4"),("Ap5","Dp5","UA5"),
       ("Ap6","Dp6","UA6"),("Ap7","FA7","UA7")],desc="Endereco U2 A4-7 (B=FA4-7)")
mux157("U15","FONT_ADDR_U2",[("Ap8","FA8","UA8"),("A9_NF","FA9","UA9"),
       ("A10_NF","FA10","UA10"),("GND","GND",None)],desc="Endereco U2 A8-10 (B=FA8-10) + reserva")

# ---- U16/U17 mux DD (157 SOIC, S=FONT_SEL): A=DDm, B=FONT, Y=DDc ----
mux157("U16","FONT_SEL",[(f"DDm{i}",f"FONT{i}",f"DDc{i}") for i in range(4)],
       desc="Mux DD bits 0-3; /G=nG_DD (branco linhas fora do glifo 256)", gen="nG_DD")
mux157("U17","FONT_SEL",[(f"DDm{i}",f"FONT{i}",f"DDc{i}") for i in range(4,8)],
       desc="Mux DD bits 4-7; /G=nG_DD", gen="nG_DD")

# ---- U18-U20 mux endereco U12 (157 SOIC, S=U12_CPU, so opcao 3) ----
mux157("U18","U12_CPU",[("Dp0","Ap0","VA0"),("Dp1","Ap1","VA1"),
       ("Dp2","Ap2","VA2"),("Dp3","Ap3","VA3")],dnp=True,desc="Endereco U12 A0-3: FA x CPU (opcao 3)")
mux157("U19","U12_CPU",[("Dp4","Ap4","VA4"),("Dp5","Ap5","VA5"),
       ("Dp6","Ap6","VA6"),("FA7","Ap7","VA7")],dnp=True,desc="Endereco U12 A4-7: FA x CPU (opcao 3)")
mux157("U20","U12_CPU",[("FA8","Ap8","VA8"),("FA9","Ap9","VA9"),
       ("FA10","Ap10","VA10"),("GND","GND",None)],dnp=True,desc="Endereco U12 A8-10: FA x CPU + reserva (opcao 3)")

# ---- U24 74HCT32 OR / U25 74HCT00 NAND / U26,U27,U29 74HCT08 AND (SOIC) ----
def gates14(ref, value, gs, desc=""):
    # gs: lista de 4 (in1, in2, out)
    p = {7:"GND", 14:"+5V"}
    pos = [(1,2,3),(4,5,6),(9,10,8),(12,13,11)]
    for (a,b,y),(pa,pb,py) in zip(gs,pos):
        p[pa]=a; p[pb]=b; p[py]=y
    C(ref, value, SO, SOIC14, p, desc=desc)

gates14("U24","74HCT32 OR SOIC",[("CLK_DA","MS_PULSE","CLK574"),
        ("ALPHA_A","ALPHA_B","ALPHA"),("MODE0","MODE1","MODE_OR"),
        ("LIN3","T6","BLANK_RAW")],desc="CLK574, ALPHA, MODE_OR, BLANK_RAW (v2)")
gates14("U25","74HCT00 NAND inversoes SOIC",[("ATB7","ATB7","nATB7"),
        ("ATB6","ATB6","nATB6"),("AG80","AG80","nAG80"),
        ("AS_SRC","AS_SRC","nAS_SRC")],desc="Inversoes p/ selecao FONT_SEL")
gates14("U26","74HCT08 AND SOIC",[("ATB5","nATB7","ALPHA_ATTR1"),
        ("ALPHA_ATTR1","nATB6","ALPHA_ATTR"),("IE80","nAG80","ALPHA_80_1"),
        ("ALPHA_80_1","nAS_SRC","ALPHA_80")],desc="Celula alfanumerica externa")
gates14("U27","74HCT08 AND SOIC",[("ATTR_EFF","ALPHA_ATTR","ALPHA_A"),
        ("nATTR_EFF","ALPHA_80","ALPHA_B"),("ALPHA","FONT_EN","FONT_SEL1"),
        ("FONT_SEL1","MODE_OR","FONT_SEL")],desc="FONT_SEL = FONT_EFF AND ALPHA")
gates14("U29","74HCT08 AND SOIC",[("Ap10","Ap9","REGION1"),
        ("REGION1","Y3A","REGION_IN"),("FONT_PHASE","nMS_WIN","PHASE_EFF"),
        ("FMT8","BLANK_RAW","BLANK")],desc="REGION_IN; PHASE_EFF; BLANK v2")

# ---- v2: U30 mux FA7-10 (S=FMT8) / U31 AND / U32 NAND (SOIC) ----
# FMT8=0 (128x12): FA7-10 = LIN0-3 (endereco v1 linha*128+codigo7)
# FMT8=1 (256):    FA7-10 = Dp7,LIN0,LIN1,LIN2 (linha*256+codigo8)
mux157("U30","FMT8",[("LIN0","Dp7","FA7"),("LIN1","LIN0","FA8"),
       ("LIN2","LIN1","FA9"),("LIN3","LIN2","FA10")],
       desc="v2: FA7-10 formato fonte (JP8); FA0-6=Dp0-6 direto")
gates14("U31","74HCT08 AND SOIC (v2)",[("MODE1","nMODE0","M10"),
        ("LIN2","LIN1","LIN21"),("M10","LIN21","T6"),
        ("Dp7","nFONT_FMT8","INV_NF")],
        desc="v2: M10=modo10, T6=limiar linha6 dividida, INV_NF")
gates14("U32","74HCT00 NAND SOIC (v2)",[("MODE0","MODE0","nMODE0"),
        ("FONT_SEL","BLANK","nG_DD"),("FONT_SEL","FMT8","nFONT_FMT8"),
        ("GND","GND",None)],
        desc="v2: nG_DD=/G mux DD (branco), mascara INV, + reserva")

# ---- Jumpers ----
PH = "Connector_PinHeader_2.54mm"
PH3 = "PinHeader_1x03_P2.54mm_Vertical"
PH2 = "PinHeader_1x02_P2.54mm_Vertical"
C("JP1", "ATTR_EN 1-2 ON 2-3 AUTO", PH, PH3, {1:"+5V",2:"ATTR_EN",3:"ATTR_Q"})
C("JP2", "PG0 1-2 =1 2-3 AUTO", PH, PH3, {1:"+5V",2:"PG0",3:"PG0_Q"})
C("JP3", "PG1 1-2 =1 2-3 AUTO", PH, PH3, {1:"+5V",2:"PG1",3:"PG1_Q"})
C("JP4", "AS 1-2 porta80 2-3 Dp7", PH, PH3, {1:"AS80",2:"AS_SRC",3:"Dp7"})
C("JP5", "MODE0 shunt=1 sem=0", PH, PH2, {1:"+5V",2:"MODE0"},
  desc="Modo: JP6/JP5 00 base, 01 um-ou-outro, 10 dividida, 11 terceiro")
C("JP6", "MODE1 shunt=1 sem=0", PH, PH2, {1:"+5V",2:"MODE1"})
C("JP7", "FONT_EN 1-2 ON 2-3 AUTO", PH, PH3, {1:"+5V",2:"FONT_EN",3:"FONT_Q"},
  desc="Sem shunt = fonte desligada (pull-down R9)")
C("JP8", "FMT8 shunt=256 sem=128x12", PH, PH2, {1:"+5V",2:"FMT8"},
  desc="v2 formato fonte: shunt=256 car. (1/3:256x8, 2:256x6); sem=128x12 (pull-down R15)")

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
    C(f"R20{i+1}", "0R FONT de AT (base/1/2)", R[0], R[1], {1:f"AT{i}", 2:f"FONT{i}"},
      desc="FONT=AT nas opcoes 1/2; nunca junto com R211-R218")
    C(f"R21{i+1}", "0R FONT de FIO (opcao 3, DNP)", R[0], R[1], {1:f"FIO{i}", 2:f"FONT{i}"},
      dnp=True, desc="FONT=FIO na opcao 3; nunca junto com R201-R208")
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
for i in range(11, 30):  # C21-C39: desacoplamento de U11-U29 (sempre populado)
    C(f"C{i+10}", "100nF desacoplamento", CS[0], CS[1], {1:"+5V", 2:"GND"},
      desc=f"Desacoplamento U{i} (populado mesmo com U{i} DNP)")
for i in (30, 31, 32):  # v2: C40-C42 desacoplamento U30-U32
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
    ("TP16","FONT_SEL"),("TP17","FONT_PHASE"),("TP18","LIN0"),("TP19","RP"),
    ("TP20","TOP_EN"),("TP21","DDc0"),("TP22","FONT0"),("TP23","CLK161"),
    ("TP24","MAP_Q"),("TP25","PHASE_EFF"),("TP26","EXEC"),("TP27","REGION"),
    ("TP28","FMT8"),("TP29","BLANK"),("TP30","INV_NF")]:
    C(ref, net, TP[0], TP[1], {1:net})
for i in range(1, 5):
    C(f"H{i}", "Furo apoio M3 3.2mm", "MountingHole", "MountingHole_3.2mm_M3", {},
      desc="Apoio/espacador (mecanico)")

# ---- Populacao por opcao: B=base(modo00) 1=um-ou-outro 2=dividida 3=terceiro ----
POPULACAO = {ref: "B123" for ref in COMPS}
for ref in ["U12","U18","U19","U20","U21"] + [f"R21{i+1}" for i in range(8)]:
    POPULACAO[ref] = "3"
for i in range(8):
    POPULACAO[f"R20{i+1}"] = "B12"
for i in range(5, 9):
    POPULACAO[f"R30{i}"] = ""  # alternativa de preset, DNP em todas no padrao
