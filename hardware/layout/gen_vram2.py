#!/usr/bin/env python3
"""Gera vram2.kicad_pcb (placement + contorno + plano GND + passagens J2
pre-roteadas) pronto para DSN/Freerouting (route_vram2.py).
Coordenadas locais: origem = U18/J1 pino1 (0,0), x leste, y norte (mm).
KiCad: kx = x+15, ky = 112-y.
Rotacao KiCad dos DIP (pino1 na origem do footprint):
 90 = pino1 SW, pinos p/ leste, outra fileira ao norte
  0 = pino1 NW, pinos p/ sul, outra fileira a leste
180 = pino1 SE, pinos p/ norte, outra fileira a oeste
0805: rot0 pino1 oeste; rot90 pino1 norte. Pinheader rot90 pinos p/ leste.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
from circuit_vram2 import COMPS

ROOT = os.path.dirname(os.path.abspath(__file__))
FPDIR = os.path.join(os.environ["PL48_ROOTFS"], "usr/share/kicad/footprints")
MM = pcbnew.FromMM
def K(x, y): return pcbnew.VECTOR2I(MM(x + 15), MM(112 - y))

# ref -> (x, y, rot_kicad, flip_bottom) ; DIP/pinheader/radial: (x,y)=pino1; 0805/TP/H: centro
PLACE = {
 "J1": (0, 0, 90, "B"), "J2": (43.18, 0.2, 90, "B"), "J2S": (45.72, 2.74, 90, False),
 "U1": (-3.5, 28, 90, False), "U2": (-2, 49, 90, False),
 "U7": (-1, 69, 90, False), "U3": (-3.5, 79.5, 90, False), "U4": (-3.5, 89.5, 90, False),
 "U6": (39.62, 28, 180, False), "U5": (39.62, 49, 180, False), "U8": (39.62, 70, 180, False),
 "U9": (-1, 4, 90, False), "U10": (18, 4, 90, False),
 "JP1": (-3, -4.5, 90, False), "JP2": (6, -4.5, 90, False),
 "JP3": (15, -4.5, 90, False), "JP4": (24, -4.5, 90, False),
 "R1": (1.27, -1.7, 0, False), "R2": (8.89, -1.7, 0, False),
 "R3": (16.51, -1.7, 0, False), "R4": (26.67, -1.7, 0, False),
 "R5": (-4.2, 4, 0, False), "R6": (28.5, 19.5, 0, False), "R7": (16.1, 19.5, 0, False),
 "R8": (35, -4.5, 0, False), "D1": (38.5, -4.5, 180, False),
 "C1": (-3.5, 46, 90, False), "C2": (-4.5, 66, 0, False),
 "C3": (26.5, 83.3, 90, False), "C4": (26.5, 93.3, 90, False),
 "C5": (29.8, 46.5, 90, False), "C6": (29.8, 24.8, 90, False),
 "C7": (-4.8, 72.8, 90, False), "C8": (28.8, 67.8, 90, False),
 "C9": (-4.5, 11.62, 0, False), "C10": (21, 19.5, 90, False),
 "C11": (5, 19.5, 90, False), "C12": (82.5, -4.5, 0, False),
 "C13": (-4.2, 7.6, 90, False), "C14": (25, 19.5, 90, False),
 "C15": (19, 19.5, 90, False), "C16": (89, -4.5, 90, False),
 "TP1": (88.9, 20.8, 0, False), "TP2": (48.26, 20.8, 0, False),
 "TP3": (36, 19.5, 0, False), "TP4": (12.7, 20, 0, False),
 "TP5": (-5.5, 49, 0, False), "TP6": (32, 19.5, 0, False),
 "TP7": (45.5, -4.5, 0, False), "TP8": (71.12, -4.5, 0, False),
 "TP9": (29.8, 64, 0, False), "TP10": (-5, 0, 0, False),
 "TP11": (60.96, 20.8, 0, False), "TP12": (42, -4.5, 0, False),
 "TP13": (50.8, 20.8, 0, False), "TP14": (63.5, 20.8, 0, False),
 "H1": (-5, 100, 0, False), "H2": (38, 100, 0, False),
 "H3": (98, -4, 0, False), "H4": (-4.5, 20, 0, False),
}
for i in range(8):  # R101-R108 fileira entre U2 e U7, pino1 oeste=ATB
    PLACE[f"R10{i+1}"] = (i * 3.6, 66.62, 0, False)  # horizontal: vertical nao cabia entre U2/U7 (clearance 0)
for i in range(8):  # R111-R118 coluna entre GAL/U7 e U8, pino1 oeste=ATL
    PLACE[f"R11{i+1}"] = (29.3, 72 + i * 3, 0, False)

# contorno em L: faixa x-7..101 y-7..23 + braco x-7..41 y23..102
OUTLINE = [(-7,-7),(101,-7),(101,23),(41,23),(41,102),(-7,102)]

def main():
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(2)
    ds = board.GetDesignSettings()
    ds.m_MinClearance = MM(0.15); ds.m_TrackMinWidth = MM(0.2)
    ds.m_ViasMinSize = MM(0.6); ds.m_MinThroughDrill = MM(0.3)
    ds.m_CopperEdgeClearance = MM(0.3)
    try: ds.m_HoleClearance = MM(0.25)
    except Exception: pass
    ns = ds.m_NetSettings
    nc = ns.m_DefaultNetClass
    nc.SetClearance(MM(0.15)); nc.SetTrackWidth(MM(0.2))
    nc.SetViaDiameter(MM(0.6)); nc.SetViaDrill(MM(0.3))
    # classe power (+5V 0,5mm) aplicada no DSN (route_vram2.py) e no .kicad_pro

    nets = {}
    def net_obj(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name); board.Add(n); nets[name] = n
        return nets[name]

    fps = {}
    for ref, c in COMPS.items():
        fp = pcbnew.FootprintLoad(os.path.join(FPDIR, c["lib"] + ".pretty"), c["fp"])
        assert fp, (ref, c["fp"])
        fp.SetFPID(pcbnew.LIB_ID(c["lib"], c["fp"]))
        fp.SetReference(ref); fp.SetValue(c["value"])
        board.Add(fp); fps[ref] = fp
        x, y, rot, flip = PLACE[ref]
        fp.SetOrientationDegrees(rot)
        fp.SetPosition(K(x, y))
        if flip == "B":
            # pinos torneados individuais na face de baixo: posicoes dos furos
            # sao as do DIP visto de cima; so silk/courtyard vao p/ B.
            # (Flip() espelharia a numeracao dos pinos.)
            fp.SetLayer(pcbnew.B_Cu)
            layermap = {pcbnew.F_SilkS: pcbnew.B_SilkS, pcbnew.F_CrtYd: pcbnew.B_CrtYd,
                        pcbnew.F_Fab: pcbnew.B_Fab, pcbnew.F_Adhes: pcbnew.B_Adhes,
                        pcbnew.F_Paste: pcbnew.B_Paste, pcbnew.F_Mask: pcbnew.B_Mask}
            for item in fp.GraphicalItems():
                if item.GetLayer() in layermap:
                    item.SetLayer(layermap[item.GetLayer()])
            fp.Reference().SetLayer(pcbnew.B_SilkS)
            fp.Value().SetLayer(pcbnew.B_Fab)
        for pad in fp.Pads():
            net = c["pins"].get(pad.GetNumber())
            if net: pad.SetNet(net_obj(net))
        # referencia pequena, acima do componente (local: norte = -ky)
        r = fp.Reference(); r.SetTextSize(pcbnew.VECTOR2I(MM(0.9), MM(0.9)))
        r.SetTextThickness(MM(0.15))
        v = fp.Value(); v.SetVisible(False)

    # contorno
    for i in range(len(OUTLINE)):
        x1, y1 = OUTLINE[i]; x2, y2 = OUTLINE[(i + 1) % len(OUTLINE)]
        seg = pcbnew.PCB_SHAPE(board); seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(K(x1, y1)); seg.SetEnd(K(x2, y2))
        seg.SetLayer(pcbnew.Edge_Cuts); seg.SetWidth(MM(0.1)); board.Add(seg)

    # keepout ao redor dos furos de apoio (sem trilha/via)
    for ref in ("H1", "H2", "H3", "H4"):
        hx, hy = PLACE[ref][0], PLACE[ref][1]
        z = pcbnew.ZONE(board); z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True); z.SetDoNotAllowPads(False)
        z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.B_Cu)
        z.SetLayerSet(ls)
        import math
        ol = z.Outline(); ol.NewOutline()
        for k in range(8):
            a = math.radians(45 * k + 22.5)
            p = K(hx + 2.0 * math.cos(a), hy + 2.0 * math.sin(a))  # r2,0: r3 pegava pad U4-24
            ol.Append(p.x, p.y)
        board.Add(z)

    # plano de terra nas duas faces (poligono = contorno recuado 0,5)
    inset = [(-6.5,-6.5),(100.5,-6.5),(100.5,22.5),(40.5,22.5),(40.5,101.5),(-6.5,101.5)]
    for layer in (pcbnew.B_Cu, pcbnew.F_Cu):
        z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(net_obj("GND"))
        z.SetLocalClearance(MM(0.15)); z.SetMinThickness(MM(0.2))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)  # solido: thermal deixava ilhas GND
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        z.SetThermalReliefGap(MM(0.3)); z.SetThermalReliefSpokeWidth(MM(0.3))
        ol = z.Outline(); ol.NewOutline()
        for (x, y) in inset:
            p = K(x, y); ol.Append(p.x, p.y)
        board.Add(z)

    # passagens J2->J2S pre-roteadas (diagonal curta, sem tap nos analogicos)
    def pad_xy(ref, num):
        for pad in fps[ref].Pads():
            if pad.GetNumber() == str(num):
                p = pad.GetPosition()
                return pcbnew.ToMM(p.x) - 15, 112 - pcbnew.ToMM(p.y)
        raise KeyError((ref, num))
    passthrough = [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,
                   24,25,26,28,33,36,37,38,40]
    for pin in passthrough:
        x1, y1 = pad_xy("J2", pin); x2, y2 = pad_xy("J2S", pin)
        net = COMPS["J2"]["pins"][str(pin)]
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(K(x1, y1)); tr.SetEnd(K(x2, y2))
        tr.SetWidth(MM(0.5 if net in ("+5V", "GND") else 0.25))
        tr.SetLayer(pcbnew.F_Cu); tr.SetNet(net_obj(net)); board.Add(tr)

    # serigrafia
    def text(s, x, y, size=1.2, layer=pcbnew.F_SilkS, rot=0):
        t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(K(x, y))
        t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
        t.SetTextThickness(MM(max(0.12, size * 0.15)))
        t.SetLayer(layer); t.SetTextAngleDegrees(rot); board.Add(t)
    text("VRAM2", 74, 20.9, 2.0)
    text("Preparado por Marcelo Coelho Silva.", 17, 100.6, 1.15)
    text("J1 pino1", -3.4, -3.2, 0.9)
    text("J2 pino1", 39.5, 2.2, 0.9)
    text("J2S pino1", 38.5, 6.5, 0.9)
    for ref, lab in [("JP1","JP1 2-3 AUTO"),("JP2","JP2 2-3 AUTO"),
                     ("JP3","JP3 2-3 AUTO"),("JP4","JP4 1-2 orig")]:
        text(lab, PLACE[ref][0] + 2.54, -6.1, 0.8)
    text("DNP", 35.8, 94.8, 1.0)          # U8/R111-R118
    text("DNP", 25.6, 1.8, 1.0)           # U10
    text("0R direto R101-108", 12.6, 65.2, 0.8)
    text("ATTR", 38.5, -2.6, 0.8)

    board.Save(os.path.join(ROOT, "vram2.kicad_pcb"))
    print(f"saved vram2.kicad_pcb footprints={len(fps)} nets={len(nets)}")
    for ref in ("J1", "J2", "J2S", "U1", "U5"):
        print(ref, "pino1 local", [round(v,2) for v in pad_xy(ref,1)],
              "pino2", [round(v,2) for v in pad_xy(ref,2)])

if __name__ == "__main__":
    main()
