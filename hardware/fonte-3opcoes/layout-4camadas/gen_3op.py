#!/usr/bin/env python3
"""Gera vram2-3op.kicad_pcb 4 CAMADAS (decisao Marcelo 26/12/2026):
F.Cu sinal / In1.Cu plano GND (LT_POWER, nao roteavel) / In2.Cu sinal /
B.Cu sinal; GND so no plano In1 (pours F/B fragmentavam em ilhas;
pads GND SMD ligam por via, ver gnd_vias.py). Mesmo placement v3.
Adaptado de
../base/gen_vram2.py; diferencas: COMPS de ../logica/circuit_3op.py,
placement de common_3op.PLACE, SOIC por centro, face de baixo (flip),
DD fora das passagens (mux DD), saidas nesta pasta.
Uso: source ~/.cache/pl48-tools/env.sh && python3 gen_3op.py [--check-interface]
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_3op import PLACE, OUTLINE, PCB, require_comps, check_interface

# Pinos J2 que continuam passagem direta J2->J2S. DD0-DD7 (pinos
# 3,4,5,6,7,8,2,40) SAEM: passam pelo mux DD.
# TODO(logica): confirmar nomes DD lado mae x lado chip em circuit_3op.
PASSTHROUGH = [1,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,
               28,33,36,37,38]  # GND,CHB,PHIB,PHIA,nMS,DA*,+5V,Y,CLK,RP,nFS,nHS

def main():
    if "--check-interface" in sys.argv or "--help" in sys.argv:
        check_interface(); return
    comps = require_comps()
    faltam = sorted(set(comps) - set(PLACE))
    if faltam:
        sys.exit(f"ERRO: refs sem placement: {faltam} "
                 "(completar common_3op.PLACE; ver PLACEMENT.md 2.3)")
    import pcbnew
    FPDIR = os.path.join(os.environ["PL48_ROOTFS"],
                         "usr/share/kicad/footprints")
    MM = pcbnew.FromMM
    def K(x, y): return pcbnew.VECTOR2I(MM(x + 15), MM(112 - y))
    board = pcbnew.BOARD(); board.SetCopperLayerCount(4)
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)  # plano GND, fora do roteamento
    board.SetLayerType(pcbnew.In2_Cu, pcbnew.LT_SIGNAL)
    ds = board.GetDesignSettings()
    ds.m_MinClearance = MM(0.127); ds.m_TrackMinWidth = MM(0.15)
    ds.m_ViasMinSize = MM(0.45); ds.m_MinThroughDrill = MM(0.2)
    ds.m_CopperEdgeClearance = MM(0.3)
    try: ds.m_HoleClearance = MM(0.25)
    except Exception: pass
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetClearance(MM(0.127)); nc.SetTrackWidth(MM(0.15))
    nc.SetViaDiameter(MM(0.45)); nc.SetViaDrill(MM(0.2))
    nets = {}
    def net_obj(name):
        if name not in nets:
            n = pcbnew.NETINFO_ITEM(board, name); board.Add(n); nets[name] = n
        return nets[name]
    fps = {}
    for ref, c in comps.items():
        fpname = c["fp"]
        if fpname == "SOIC-20_3.9x12.8mm_P1.27mm":
            fpname = "SOIC-20W_7.5x12.8mm_P1.27mm"  # 245/574 SOIC sao largos; nome estreito nao existe
        fp = pcbnew.FootprintLoad(os.path.join(FPDIR, c["lib"] + ".pretty"), fpname)
        assert fp, (ref, c["fp"])
        fp.SetFPID(pcbnew.LIB_ID(c["lib"], fpname))
        fp.SetReference(ref); fp.SetValue(c["value"])
        board.Add(fp); fps[ref] = fp
        x, y, rot, face = PLACE[ref]
        fp.SetOrientationDegrees(rot); fp.SetPosition(K(x, y))
        if face == "B" and ref in ("J1", "J2"):
            # pinos torneados: furos como DIP visto de cima; so silk/
            # courtyard vao p/ B (Flip espelharia a numeracao).
            fp.SetLayer(pcbnew.B_Cu)
            lm = {pcbnew.F_SilkS: pcbnew.B_SilkS, pcbnew.F_CrtYd: pcbnew.B_CrtYd,
                  pcbnew.F_Fab: pcbnew.B_Fab, pcbnew.F_Adhes: pcbnew.B_Adhes,
                  pcbnew.F_Paste: pcbnew.B_Paste, pcbnew.F_Mask: pcbnew.B_Mask}
            for item in fp.GraphicalItems():
                if item.GetLayer() in lm: item.SetLayer(lm[item.GetLayer()])
            fp.Reference().SetLayer(pcbnew.B_SilkS)
            fp.Value().SetLayer(pcbnew.B_Fab)
        elif face == "B":
            # SOIC na face de baixo: flip em torno do centro.
            # TODO: validar em copia que Flip() do KiCad 7.0.11 mantem
            # centro/rotacao e espelha pads p/ B.Cu como esperado.
            fp.Flip(K(x, y), False)
        for pad in fp.Pads():
            net = c["pins"].get(pad.GetNumber())
            if net: pad.SetNet(net_obj(net))
        r = fp.Reference(); r.SetTextSize(pcbnew.VECTOR2I(MM(0.9), MM(0.9)))
        r.SetTextThickness(MM(0.15)); fp.Value().SetVisible(False)
    for i in range(len(OUTLINE)):
        x1, y1 = OUTLINE[i]; x2, y2 = OUTLINE[(i + 1) % len(OUTLINE)]
        seg = pcbnew.PCB_SHAPE(board); seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(K(x1, y1)); seg.SetEnd(K(x2, y2))
        seg.SetLayer(pcbnew.Edge_Cuts); seg.SetWidth(MM(0.1)); board.Add(seg)
    import math
    for ref in ("H1", "H2", "H3", "H4"):
        hx, hy = PLACE[ref][0], PLACE[ref][1]
        z = pcbnew.ZONE(board); z.SetIsRuleArea(True)
        z.SetDoNotAllowTracks(True); z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False); z.SetDoNotAllowCopperPour(True)
        z.SetDoNotAllowFootprints(False)
        ls = pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.In1_Cu); ls.AddLayer(pcbnew.In2_Cu); ls.AddLayer(pcbnew.B_Cu)
        z.SetLayerSet(ls); ol = z.Outline(); ol.NewOutline()
        for k in range(8):
            a = math.radians(45 * k + 22.5)
            p = K(hx + 2.0 * math.cos(a), hy + 2.0 * math.sin(a))
            ol.Append(p.x, p.y)
        board.Add(z)
    inset = [(-6.5,-6.5),(100.5,-6.5),(100.5,22.5),(40.5,22.5),
             (40.5,101.5),(-6.5,101.5)]
    for layer in (pcbnew.In1_Cu,):  # GND: so plano In1; F/B/In2 sinal
        z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(net_obj("GND"))
        z.SetLocalClearance(MM(0.127)); z.SetMinThickness(MM(0.15))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
        ol = z.Outline(); ol.NewOutline()
        for (x, y) in inset:
            p = K(x, y); ol.Append(p.x, p.y)
        board.Add(z)
    def pad_xy(ref, num):
        for pad in fps[ref].Pads():
            if pad.GetNumber() == str(num):
                p = pad.GetPosition()
                return pcbnew.ToMM(p.x) - 15, 112 - pcbnew.ToMM(p.y)
        raise KeyError((ref, num))
    for pin in PASSTHROUGH:
        x1, y1 = pad_xy("J2", pin); x2, y2 = pad_xy("J2S", pin)
        net = comps["J2"]["pins"][str(pin)]
        assert net == comps["J2S"]["pins"][str(pin)], (pin, net)
        tr = pcbnew.PCB_TRACK(board)
        tr.SetStart(K(x1, y1)); tr.SetEnd(K(x2, y2))
        tr.SetWidth(MM(0.5 if net in ("+5V", "GND") else 0.25))
        tr.SetLayer(pcbnew.F_Cu); tr.SetNet(net_obj(net)); board.Add(tr)
    def text(s, x, y, size=1.2):
        t = pcbnew.PCB_TEXT(board); t.SetText(s); t.SetPosition(K(x, y))
        t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size)))
        t.SetTextThickness(MM(max(0.12, size * 0.15)))
        t.SetLayer(pcbnew.F_SilkS); board.Add(t)
    text("VRAM2 3OP", 58, 20.9, 1.6)
    text("Preparado por Marcelo Coelho Silva.", 17, 100.6, 1.15)
    text("DNP op3", 14, 63.5, 1.0)  # U12
    text("J1 pino1", -3.4, -3.2, 0.9)
    text("JP5/6 MODE0/1 JP7 FONT", 60, -6.2, 0.8)
    text("0R FONT AT/FIO", 57, 19.6, 0.8)
    board.Save(PCB)
    print(f"saved {PCB} footprints={len(fps)} nets={len(nets)}")
    # conferencia de orientacao: pino 1 local de cada SOIC/face B
    for ref in sorted(fps):
        if PLACE[ref][3] == "B" and ref not in ("J1", "J2"):
            print(ref, "face B, pino1 local",
                  [round(v, 2) for v in pad_xy(ref, 1)])

if __name__ == "__main__":
    main()
