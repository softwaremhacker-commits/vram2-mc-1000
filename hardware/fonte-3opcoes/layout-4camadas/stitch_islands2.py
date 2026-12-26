#!/usr/bin/env python3
"""Ilhas GND: trilha A* na face do fragmento ate pour principal /
cobre GND. Uso: source env.sh && python3 stitch_islands2.py"""
import math, os
ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STEP_MM", "0.05"); os.environ.setdefault("CLR", "0.13")
src = open(os.path.join(ROOT, "repair_astar.py")).read().split("# ---------- GND pads")[0]
exec(src)
exec(open(os.path.join(ROOT, "stitch_islands.py")).read()
     .split("added = 0")[0].split("exec(src)")[1])

pour = main_pour_mask()
for z in list(board.Zones()):
    if z.GetNetname() != "GND" or z.GetIsRuleArea() or z.GetLayer() not in (pcbnew.F_Cu, pcbnew.B_Cu):
        continue
    lay = z.GetLayer(); li = LAYERS.index(lay); ps = z.GetFilledPolysList(lay)
    for oi in range(ps.OutlineCount()):
        ol = ps.Outline(oi)
        verts = [local(ol.CPoint(i)) for i in range(ol.PointCount())]
        if any(in_poly(p, verts) for p in gnd_points):
            continue
        area = abs(ol.Area()) / 1e12
        blocked, via_ok = rasterize("GND", 0.075)
        # fontes: celulas dentro do fragmento
        xs = [v[0] for v in verts]; ys = [v[1] for v in verts]
        sources = []
        iy0, ix0 = cell(min(xs), min(ys)); iy1, ix1 = cell(max(xs), max(ys))
        for iy in range(max(0,iy0), min(NY,iy1+1)):
            for ix in range(max(0,ix0), min(NX,ix1+1)):
                if in_poly(xy(iy, ix), verts):
                    blocked[li][iy, ix] = False
                    sources.append((li, iy, ix))
        target = np.zeros((3, NY, NX), bool)
        target[li] = pour[lay] & ~blocked[li]
        for s in sources: target[s] = False
        path = astar(blocked, via_ok, sources, target, allow_via=False)
        if path is None:
            print(f"{LNAME[lay]} fragmento {area:.1f} mm2: SEM TRILHA")
            continue
        try:
            ns, nv, tot = emit(path, "GND", 0.15)
            print(f"{LNAME[lay]} fragmento {area:.1f} mm2: trilha {ns} seg {tot:.1f} mm")
            board.Save(PCB); refresh_board = None
        except ValueError as e:
            print(f"{LNAME[lay]} fragmento {area:.1f} mm2: {e}")
print("saved", PCB)
