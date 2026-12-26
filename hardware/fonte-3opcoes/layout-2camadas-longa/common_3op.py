#!/usr/bin/env python3
"""VRAM2 tres opcoes - placement final reconciliado com refs reais de
../logica/circuit_3op.py (163 refs). Coordenadas locais: origem J1 pino1,
x leste, y norte (mm); KiCad kx=x+15, ky=112-y.
PLACE: ref -> (x,y,rot_kicad,face T/B). DIP/pinheader/radial: (x,y)=pino1;
SOIC/0805/TP/H: (x,y)=centro.
Memorias/GAL oeste do braco empilhadas (U1/U2/U12/U3/U22), U4 coluna leste
norte; logica SOIC: 8 topo + 15 face de baixo (mux DD/contador na faixa).
SOIC-20 da logica = SOIC-20W_7.5x12.8 (74HCT245/574 nao existem em
SOIC-20 estreito 3,9mm; nome da logica nao existe na lib KiCad 7.0.11 -
mapeado em gen_3op.py, declarar na BOM)."""
import importlib.util, os, sys
ROOT=os.path.dirname(os.path.abspath(__file__))
LOGICA=os.path.join(ROOT,"..","logica-v3","circuit_3op.py")
PCB=os.path.join(ROOT,"vram2-3op.kicad_pcb")
PLACE={
 "J1":(0,0,90,"B"),"J2":(43.18,0.2,90,"B"),"J2S":(45.72,2.74,90,"T"),
 "U1":(-3.5,25,90,"T"),"U2":(-2,43,90,"T"),"U12":(-2,61,90,"T"),
 "U3":(-3.5,79,90,"T"),"U22":(-3.5,89.5,90,"T"),"U4":(37.08,68,180,"T"),
 # SOIC topo: coluna leste sul + sobre J1
 "U13":(35.2,27,0,"T"),"U14":(35.2,37.5,0,"T"),"U15":(35.2,48,0,"T"),
 "U27":(35.2,58.5,0,"T"),
 "U9":(8,7.6,90,"T"),"U10":(20,7.6,90,"T"),"U24":(31,7.6,90,"T"),
 # SOIC face de baixo: canais sob memorias (245/574/245 op3 + gates leste)
 "U7":(12,32.6,90,"B"),"U8":(12,50.6,90,"B"),"U21":(12,68.6,90,"B"),
 "U25":(25,32.6,0,"B"),"U26":(25,50.6,0,"B"),"U29":(25,68.6,0,"B"),
 # mux endereco U12 coluna leste baixo
 "U18":(35.2,51.5,0,"B"),"U19":(35.2,40.5,0,"B"),"U20":(35.2,29.5,0,"B"),
 # faixa baixo: mux DD + mux modo sob J2S, contador leste, atrasos sob J1
 "U16":(51,9.1,90,"B"),"U17":(62,9.1,90,"B"),"U5":(73,9.1,90,"B"),"U6":(84,9.1,90,"B"),
 "U11":(94,9.1,0,"B"),
 "U23":(8,7.6,90,"B"),"U28":(20,7.6,90,"B"),
 "JP1":(-3,-4.5,90,"T"),"JP2":(6,-4.5,90,"T"),"JP3":(15,-4.5,90,"T"),"JP4":(24,-4.5,90,"T"),
 "JP5":(48,-4.5,90,"T"),"JP6":(57,-4.5,90,"T"),"JP7":(66,-4.5,90,"T"),
 "R1":(1.27,-1.7,0,"T"),"R2":(8.89,-1.7,0,"T"),"R3":(16.51,-1.7,0,"T"),"R4":(26.67,-1.7,0,"T"),
 "R5":(-4.2,4,0,"T"),"R13":(-4.2,10.5,0,"T"),"R14":(-4.2,17,0,"T"),
 "R6":(29.2,20.8,0,"T"),"R7":(16.1,20.8,0,"T"),
 "R8":(31,-1.7,0,"T"),"D1":(37.5,-4.5,180,"T"),"R12":(41,-4.5,0,"T"),"D2":(73,-1.7,180,"T"),
 "R9":(69,-1.7,0,"T"),"R10":(51,-1.7,0,"T"),"R11":(60,-1.7,0,"T"),
 "C11":(38,12.5,90,"T"),"C16":(30,98,90,"T"),"C12":(98,14,0,"T"), # C11 -5mm sul vs rodada1 (pad GND sobre U13-9)
 "C13":(-4.2,7.3,0,"T"),"C17":(-4.2,13.8,0,"T"),
 "C14":(22.4,20.8,0,"T"),"C15":(25.6,20.8,0,"T"),"C18":(19.2,20.8,0,"T"),
 "H1":(-5,100,0,"T"),"H2":(38,100,0,"T"),"H3":(98,-4,0,"T"),"H4":(-4.5,20,0,"T"),
}
# 0R FONT: AT topo / FIO baixo, pares opostos fileira norte da faixa
for i in range(8):
    PLACE[f"R20{i+1}"]=(46+3.2*i,21.2,0,"T")
    PLACE[f"R21{i+1}"]=(46+3.2*i,21.2,0,"B")
    PLACE[f"R40{i+1}"]=(73.6+3.0*i,-4.5,0,"B")   # pull-down FONT (baixo, sul)
# pull-down AT: coluna leste baixo, salto no pad leste do U1 (y40,24)
for i,y in enumerate([26,29.2,32.4,35.6,44,47.2,50.4,53.6]):
    PLACE[f"R41{i+1}"]=(29.8,y,90,"B")
# preset contador: sul baixo leste
for i in range(8):
    PLACE[f"R30{i+1}"]=(73.6+3.0*i,-1.8,0,"B")
# TP: coluna oeste do braco (19) + fileira norte da faixa (8)
for i in range(19):
    PLACE[f"TP{i+1}"]=(-5.5,27+3.6*i,0,"T")
for i in range(8):
    PLACE[f"TP{20+i}"]=(71.5+3.4*i,21.2,0,"T")
# Desacoplamento C1-C10,C21-C39 (29x 100nF +5V/GND): fileiras livres
_caps=[]
for i in range(12): _caps.append((-1+3.2*i,20.8,0,"B"))      # norte faixa/braco baixo (x-1..34,2)
for i in range(8): _caps.append((46+3.2*i,-1.8,0,"B"))      # sul faixa baixo sob J2S (x46..74,8) - JP oposto y-4,5
for y in (32.6,50.6,68.6): _caps.append((0,y,0,"B"))        # canais sob memorias oeste
for i in range(6): _caps.append((27.5,54+3.2*i,90,"T"))      # coluna leste topo
_caps=_caps[:29]
for ref,pos in zip([f"C{i}" for i in range(1,11)]+[f"C{i}" for i in range(21,40)],_caps):
    PLACE[ref]=pos
# v2 codigo8: U30/U31 coluna gates baixo norte, U32 canal baixo sob GALs
PLACE["C35"]=(28.3,57.2,90,"T")
PLACE.update({"U30":(35.2,61.8,0,"B"),"U31":(37.2,75,0,"B"),"U32":(37.2,86,0,"B"),
 "JP8":(31,-4.5,90,"T"),"R15":(32.3,-1.7,0,"B"),
 "C40":(29.8,61.8,90,"B"),"C41":(34,94.67,0,"B"),"C42":(97,2,90,"T"),
 "TP28":(-5.5,95.4,0,"T"),"TP29":(98.7,17.2,0,"T"),"TP30":(98.7,21.2,0,"T")})
OUTLINE=[(-7,-7),(101,-7),(101,23),(41,23),(41,102),(-7,102)]
def load_module():
    spec=importlib.util.spec_from_file_location("circuit_3op",LOGICA)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
def load_comps(): return load_module().COMPS
def require_comps(): return load_comps()
def check_interface():
    comps=load_comps()
    print(f"COMPS {len(comps)} PLACE {len(PLACE)} faltam {sorted(set(comps)-set(PLACE))} extras {sorted(set(PLACE)-set(comps))}")
    return comps
