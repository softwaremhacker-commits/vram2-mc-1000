#!/usr/bin/env python3
"""Netlist da VRAM2 transcrita da secao 10 de ../esquematico/ESQUEMATICO.md.
Nomes ASCII: Ap=A', Dp=D', nX=/X, PHIA/PHIB=phiA/phiB.
J2 = pinos torneados (lado mae, face baixo); J2S = soquete DIP40 (lado chip, face cima).
"""
# ref: (value, footprint_lib, footprint_name, {pin: net}, dnp, desc)
COMPS = {}
def C(ref, value, lib, fp, pins, dnp=False, desc=""):
    COMPS[ref] = dict(ref=ref, value=value, lib=lib, fp=fp,
                      pins={str(k): v for k, v in pins.items()}, dnp=dnp, desc=desc)

DIP = "Package_DIP"
# ---- J1 conector plaquinha 28p (torneados, face baixo) ----
C("J1", "Pinos torneados 2x14 (mae U18)", DIP, "DIP-28_W15.24mm", {
 1:"nY0",2:"nY1",3:"Ap7",4:"Ap6",5:"Ap5",6:"Ap4",7:"Ap3",8:"Ap2",9:"Ap1",10:"Ap0",
 11:"Dp0",12:"Dp1",13:"Dp2",14:"GND",15:"Dp3",16:"Dp4",17:"Dp5",18:"Dp6",19:"Dp7",
 20:"GND",21:"Ap10",22:"GND",23:"nWE",24:"Ap9",25:"Ap8",26:"+5V",27:"nY3",28:"nY2"},
 desc="Conector da plaquinha, pinos torneados macho na face de baixo")
# ---- J2 pinos torneados MC6847 (lado mae) / J2S soquete (lado chip) ----
j2m = {1:"GND",2:"DD6",3:"DD0",4:"DD1",5:"DD2",6:"DD3",7:"DD4",8:"DD5",9:"CHB",
 10:"PHIB",11:"PHIA",12:"nMS",13:"DA5",14:"DA6",15:"DA7",16:"DA8",17:"+5V",
 18:"DA9",19:"DA10",20:"DA11",21:"DA12",22:"DA0",23:"DA1",24:"DA2",25:"DA3",
 26:"DA4",27:"GM2_80",28:"Y",29:"GM1_80",30:"GM0_80",31:"IE80",32:"INV_MAE",
 33:"CLK",34:"AS80",35:"AG80",36:"RP",37:"nFS",38:"nHS",39:"CSS80",40:"DD7"}
j2s = dict(j2m); j2s.update({27:"GM2_C",29:"GM1_C",30:"GM0_C",31:"IE_C",32:"INV_C",
 34:"AS_C",35:"AG_C",39:"CSS_C"})
C("J2", "Pinos torneados 2x20 (mae MC6847)", DIP, "DIP-40_W15.24mm", j2m,
  desc="Interposer lado mae, pinos torneados na face de baixo (pino quadrado proibido)")
C("J2S", "Soquete torneado DIP40 (MC6847)", DIP, "DIP-40_W15.24mm_Socket", j2s,
  desc="Soquete do MC6847 face cima, deslocado +2,54x +2,54y dos pinos torneados")
# ---- U1 6264 / U2 6116 ----
C("U1", "6264 SRAM 8KiB (soquete)", DIP, "DIP-28_W15.24mm_Socket", {
 1:None,2:"A12_64",3:"Ap7",4:"Ap6",5:"Ap5",6:"Ap4",7:"Ap3",8:"Ap2",9:"Ap1",10:"Ap0",
 11:"Dp0",12:"Dp1",13:"Dp2",14:"GND",15:"Dp3",16:"Dp4",17:"Dp5",18:"Dp6",19:"Dp7",
 20:"GND",21:"Ap10",22:"GND",23:"A11_64",24:"Ap9",25:"Ap8",26:"CS2_64",27:"nWE64",28:"+5V"})
C("U2", "6116 SRAM 2KiB (soquete)", DIP, "DIP-24_W15.24mm_Socket", {
 1:"Ap7",2:"Ap6",3:"Ap5",4:"Ap4",5:"Ap3",6:"Ap2",7:"Ap1",8:"Ap0",9:"AT0",10:"AT1",
 11:"AT2",12:"GND",13:"AT3",14:"AT4",15:"AT5",16:"AT6",17:"AT7",18:"nCS16",
 19:"A10_16",20:"GND",21:"nWE16",22:"A9_16",23:"Ap8",24:"+5V"})
# ---- U3/U4 GAL ATF22V10C: DIP24 e estreito 300mil; layout v2 usa SOIC24W
# (mudanca de BOM declarada p/ fechar roteamento; conferir encapsulamento) ----
C("U3", "ATF22V10C GAL controle (soquete DIP24 estreito)", DIP, "DIP-24_W7.62mm_Socket", {
 1:"nY1",2:"nY2",3:"nY3",4:"nWE",5:"nWE_D",6:"Ap9",7:"Ap10",8:"ATTR_EN",9:"PG0",
 10:"PG1",11:"GND",12:"GND",13:"GND",14:"A11_64",15:"A12_64",16:"CS2_64",17:"nWE64",
 18:"nCS16",19:"nWE16",20:"nG245",21:"DIR245",22:"A9_16",23:"A10_16",24:"+5V"})
C("U4", "ATF22V10C GAL estado (soquete DIP24 estreito)", DIP, "DIP-24_W7.62mm_Socket", {
 1:"nWE",2:"nY3",3:"Ap10",4:"Ap9",5:"Dp7",6:"Dp6",7:"Dp5",8:"Dp4",9:"Dp3",10:"Dp2",
 11:"GND",12:"GND",13:"Dp0",14:"S0",15:"S1",16:"ATTR_Q",17:"PG0_Q",18:"PG1_Q",
 19:"REGION",20:"P1",21:"P0",22:"EXEC",23:"nATTR_Q",24:"+5V"})
# ---- U5/U6 74HCT157 ----
C("U5", "74HCT157 mux modo", DIP, "DIP-16_W7.62mm", {
 1:"ATTR_EN",2:"AG80",3:"ATB7",4:"AG_C",5:"AS_SRC",6:"ATB6",7:"AS_C",8:"GND",
 9:"IE_C",10:"ATB5",11:"IE80",12:"GM0_C",13:"ATB4",14:"GM0_80",15:"GND",16:"+5V"})
C("U6", "74HCT157 mux modo", DIP, "DIP-16_W7.62mm", {
 1:"ATTR_EN",2:"GM1_80",3:"ATB3",4:"GM1_C",5:"GM2_80",6:"ATB2",7:"GM2_C",8:"GND",
 9:"CSS_C",10:"ATB1",11:"CSS80",12:"INV_C",13:"ATB0",14:"Dp7",15:"GND",16:"+5V"})
# ---- U7 74HCT245 / U8 74HCT574 DNP ----
u7 = {1:"DIR245",10:"GND",19:"nG245",20:"+5V"}
for i in range(8): u7[2+i] = f"Dp{i}"; u7[18-i] = f"AT{i}"
C("U7", "74HCT245 acesso plano", DIP, "DIP-20_W7.62mm", u7)
u8 = {1:"GND",10:"GND",11:"CLK574",20:"+5V"}
for i in range(8): u8[2+i] = f"AT{i}"; u8[19-i] = f"ATL{i}"
C("U8", "74HCT574 latch atributo (DNP)", DIP, "DIP-20_W7.62mm", u8, dnp=True)
# ---- U9 74HCT14 / U10 74HCT86 DNP ----
C("U9", "74HCT14 Schmitt atrasos", DIP, "DIP-14_W7.62mm", {
 1:"nWE_RC",2:"nWE_D1",3:"nWE_D1",4:"nWE_D",5:"DA0_RC1",6:"DA0_D1",7:"GND",
 8:"DA0_D2",9:"DA0_RC2",10:None,11:"GND",12:None,13:"GND",14:"+5V"})
C("U10", "74HCT86 XOR clock latch (DNP)", DIP, "DIP-14_W7.62mm", {
 1:"DA0_D1",2:"DA0_D2",3:"CLK574",4:"GND",5:"GND",6:None,7:"GND",8:None,
 9:"GND",10:"GND",11:None,12:"GND",13:"GND",14:"+5V"}, dnp=True)
# ---- Jumpers ----
PH = "Connector_PinHeader_2.54mm"; PHFP = "PinHeader_1x03_P2.54mm_Vertical"
C("JP1", "ATTR_EN 1-2 ON 2-3 AUTO", PH, PHFP, {1:"+5V",2:"ATTR_EN",3:"ATTR_Q"})
C("JP2", "PG0 1-2 =1 2-3 AUTO", PH, PHFP, {1:"+5V",2:"PG0",3:"PG0_Q"})
C("JP3", "PG1 1-2 =1 2-3 AUTO", PH, PHFP, {1:"+5V",2:"PG1",3:"PG1_Q"})
C("JP4", "AS 1-2 porta80 2-3 Dp7", PH, PHFP, {1:"AS80",2:"AS_SRC",3:"Dp7"})
# ---- Resistores 0805 ----
R = ("Resistor_SMD", "R_0805_2012Metric")
for ref, val, a, b in [("R1","10k","ATTR_EN","GND"),("R2","10k","PG0","GND"),
    ("R3","10k","PG1","GND"),("R4","10k","AS_SRC","GND"),("R5","1.5k","nWE","nWE_RC"),
    ("R6","2.2k","DA0_RC1","DA0"),("R7","2.2k","DA0_D1","DA0_RC2"),
    ("R8","1k","ATTR_EN","LED_A")]:
    C(ref, val, R[0], R[1], {1:a, 2:b})
for i in range(8):
    C(f"R10{i+1}", "0R direto", R[0], R[1], {1:f"ATB{i}", 2:f"AT{i}"},
      desc="Selecao direto (populado no padrao)")
    C(f"R11{i+1}", "0R latch (DNP)", R[0], R[1], {1:f"ATL{i}", 2:f"ATB{i}"}, dnp=True,
      desc="Selecao latch (DNP; nunca popular junto com R101-R108)")
# ---- Capacitores ----
CS = ("Capacitor_SMD", "C_0805_2012Metric")
for i in range(1, 11):
    C(f"C{i}", "100nF desacoplamento", CS[0], CS[1], {1:"+5V", 2:"GND"},
      dnp=(i in (8, 10)))
C("C11", "10uF radial J1", "Capacitor_THT", "CP_Radial_D5.0mm_P2.50mm", {1:"+5V", 2:"GND"})
C("C12", "100nF soquete MC6847", CS[0], CS[1], {1:"+5V", 2:"GND"})
C("C13", "100pF", CS[0], CS[1], {1:"nWE_RC", 2:"GND"})
C("C14", "100pF", CS[0], CS[1], {1:"DA0_RC1", 2:"GND"})
C("C15", "100pF", CS[0], CS[1], {1:"DA0_RC2", 2:"GND"})
C("C16", "10uF radial MC6847", "Capacitor_THT", "CP_Radial_D5.0mm_P2.50mm", {1:"+5V", 2:"GND"})
# ---- LED 0805: pino1 catodo, pino2 anodo ----
C("D1", "LED ATTR_EN (1=K 2=A)", "LED_SMD", "LED_0805_2012Metric", {1:"GND", 2:"LED_A"})
# ---- Test points (TP14 acrescimo: INV lado mae, secao 10.2 'so TP') ----
TP = ("TestPoint", "TestPoint_THTPad_D1.5mm_Drill0.7mm")
for ref, net in [("TP1","DA0"),("TP2","nHS"),("TP3","AG_C"),("TP4","nWE"),("TP5","nWE64"),
    ("TP6","CLK574"),("TP7","ATTR_EN"),("TP8","nMS"),("TP9","AT7"),("TP10","nY0"),
    ("TP11","CLK"),("TP12","GND"),("TP13","nFS"),("TP14","INV_MAE")]:
    C(ref, net, TP[0], TP[1], {1:net})
for i in range(1, 5):
    C(f"H{i}", "Furo apoio M3 3.2mm", "MountingHole", "MountingHole_3.2mm_M3", {},
      desc="Apoio/espacador (mecanico)")
