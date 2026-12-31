#!/usr/bin/env python3
"""Reconstrucao VRAM2 31/12/2026 (TXH/MCS/RHy/CHy; GR8/HGR8/MCS8
extintos) - parte PLACA. Sobre a placa fechada de 29/12/2026
(preservada em ../../../historico/pre-reconstrucao-2026-12-31/
layout-4camadas/):
(1) renomeia redes (so nome, cobre igual): GR8->RHCH, nGR8->nRHCH,
nGR8_1->nRHCH_1 (acrescido: a logica nova usa nRHCH_1),
CSS_GR8->CSS_TA, MCS8->MCS, nMCS8->nMCS, MCS8_N1->MCS_N1,
MCS_GM2->MCS_GM0, GM2_IN->GM0_IN.
(2) Correcao MCS: GM forcado 011/111 -> 110/111 (CG6/RG6). No mux
U39 (GM_FORCE), a entrada forcada de GM0 (pino 3) deixa de ser +5V
e passa a ser GM0_IN (vinda de U41.7); a de GM2 (pino 10) deixa de
ser GM0_IN e passa a ser +5V. GM1 forcado +5V (pino 6) e CSS
forcado CSS_IN (pino 13) inalterados.
Rip-up so dos rabos afetados: stub +5V B.Cu ate U39.3 (3 segmentos,
incl. a vertical x39,428 que so servia esse pino) e rabo GM0_IN
B.Cu da via (31,559;1,281) ate U39.10 (5 segmentos). O tronco
GM0_IN In2.Cu U41->via e todo o resto do cobre ficam.
Re-rota com o A* de repair_astar.py (grade 0,1 mm, clearance
0,135 no raster, verificacao geometrica 0,1275 no emit): +5V
(0,30 mm) ate U39.10 primeiro, depois GM0_IN (0,15 mm) ate U39.3.
Cada fase em processo proprio (board.Remove corrompe o SWIG para
os jobs seguintes no mesmo processo, como em txh_route.py).
Uso: source ~/.cache/pl48-tools/env.sh &&
  python3 reconstrucao_2026_12_31.py fase1 &&
  python3 reconstrucao_2026_12_31.py rota +5V 10 &&
  python3 reconstrucao_2026_12_31.py rota GM0_IN 3 &&
  python3 check_3op.py
"""
import math, os, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")
RENAME = {"GR8": "RHCH", "nGR8": "nRHCH", "nGR8_1": "nRHCH_1",
          "CSS_GR8": "CSS_TA", "MCS8": "MCS", "nMCS8": "nMCS",
          "MCS8_N1": "MCS_N1", "MCS_GM2": "MCS_GM0", "GM2_IN": "GM0_IN"}
# segmentos +5V B.Cu a remover (extremos locais, sem ordem)
RIP_5V = [((40.383, 2.405), (40.725, 2.405)),
          ((39.428, 3.359), (40.383, 2.405)),
          ((39.428, 8.025), (39.428, 3.359))]

def fase1():
    import pcbnew
    def local(p): return (pcbnew.ToMM(p.x) - 15, 112 - pcbnew.ToMM(p.y))
    board = pcbnew.LoadBoard(PCB)
    nets = {n.GetNetname(): n for n in board.GetNetInfo().NetsByName().values()}
    for old, new in RENAME.items():
        assert old in nets and new not in nets, (old, new)
        nets[old].SetNetname(new)
        print(f"rede {old} -> {new}", flush=True)
    nets = {n.GetNetname(): n for n in board.GetNetInfo().NetsByName().values()}
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    for ref, num, new in (("U39", "3", "GM0_IN"), ("U39", "10", "+5V")):
        pad = [p for p in fps[ref].Pads() if p.GetNumber() == num][0]
        print(f"{ref}.{num}: {pad.GetNetname()!r} -> {new}", flush=True)
        pad.SetNet(nets[new])
    remover = []
    for t in list(board.GetTracks()):
        if t.GetClass() == "PCB_VIA":
            continue
        a, b = local(t.GetStart()), local(t.GetEnd())
        if t.GetNetname() == "+5V" and t.GetLayer() == pcbnew.B_Cu:
            for (c, d) in RIP_5V:
                if (math.hypot(a[0]-c[0], a[1]-c[1]) < 0.01 and
                    math.hypot(b[0]-d[0], b[1]-d[1]) < 0.01) or \
                   (math.hypot(a[0]-d[0], a[1]-d[1]) < 0.01 and
                    math.hypot(b[0]-c[0], b[1]-c[1]) < 0.01):
                    remover.append((t, f"+5V B {a}->{b}"))
        elif t.GetNetname() == "GM0_IN" and t.GetLayer() == pcbnew.B_Cu \
                and min(a[0], b[0]) > 30:
            remover.append((t, f"GM0_IN rabo B {a}->{b}"))
    for t, msg in remover:
        board.Remove(t); print("removido:", msg, flush=True)
    print("remocoes:", len(remover), "(esperado 8)", flush=True)
    assert len(remover) == 8
    board.Save(PCB)
    print("fase1 salva", flush=True)

def rota(net, pin):
    import numpy as np
    width = 0.3 if net == "+5V" else 0.15
    src = open(os.path.join(ROOT, "repair_astar.py")).read()
    head = src.split("# ---------- GND pads ----------")[0]
    g = {"__name__": "repair_astar_head",
         "__file__": os.path.join(ROOT, "repair_astar.py")}
    exec(compile(head, "repair_astar.py(head)", "exec"), g)
    rasterize, astar, emit = g["rasterize"], g["astar"], g["emit"]
    unblock_disk, pad_cell, cell = g["unblock_disk"], g["pad_cell"], g["cell"]
    collect, board = g["collect"], g["board"]
    LAYERS, LNAME, STEP = g["LAYERS"], g["LNAME"], g["STEP"]
    blocked, via_ok = rasterize(net, width / 2)
    target = np.zeros((3, g["NY"], g["NX"]), bool)
    pc, lis = pad_cell("U39", pin)
    for li in lis:
        unblock_disk(blocked, li, pc[0], pc[1], 0.55)
        iy, ix = cell(*pc); target[li, iy, ix] = True
    # fontes: todo o cobre existente da rede (tronco), menos o alvo
    sources = []
    segs, vias, pads = collect()
    for a, b, shw, lay, snet in segs:
        if snet != net or lay not in LAYERS:
            continue
        li = LAYERS.index(lay)
        n = max(2, int(math.hypot(b[0]-a[0], b[1]-a[1]) / STEP) + 1)
        for i in range(n + 1):
            x = a[0] + (b[0]-a[0]) * i / n; y = a[1] + (b[1]-a[1]) * i / n
            iy, ix = cell(x, y); blocked[li][iy, ix] = False
            sources.append((li, iy, ix))
    for (vx, vy), vnet in vias:
        if vnet != net:
            continue
        iy, ix = cell(vx, vy)
        for li in range(3):
            blocked[li][iy, ix] = False
            sources.append((li, iy, ix))
    for bbox, play, ref, num, pnet, ppc, drill in pads:
        if pnet != net or (ref, num) == ("U39", pin):
            continue
        lis2 = [0, 1, 2] if play is None else [LAYERS.index(play)]
        iy, ix = cell(*ppc)
        for li in lis2:
            blocked[li][iy, ix] = False
            sources.append((li, iy, ix))
    for li, iy, ix in sources:
        target[li, iy, ix] = False
    path = astar(blocked, via_ok, sources, target, allow_via=True)
    if path is None:
        print(f"{net} -> U39.{pin}: SEM CAMINHO", flush=True)
        return 1
    ns, nv, tot = emit(path, net, width)
    print(f"{net} -> U39.{pin}: {ns} seg, {nv} vias, {tot:.2f} mm, "
          f"camadas {[LNAME[LAYERS[li]] for li in dict.fromkeys(n[0] for n in path)]}",
          flush=True)
    board.Save(PCB)
    return 0

if __name__ == "__main__":
    if sys.argv[1] == "fase1":
        fase1()
    elif sys.argv[1] == "rota":
        sys.exit(rota(sys.argv[2], sys.argv[3]))
    else:
        print(__doc__); sys.exit(2)
