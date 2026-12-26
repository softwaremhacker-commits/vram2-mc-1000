#!/usr/bin/env python3
"""Costura dirigida de ilhas GND F/B: p/ cada fragmento de pour sem
via/pad TH GND dentro, procura via (0,45/0,40/0,35) dentro do
fragmento com clearance exata de cobre nao-GND em todas camadas.
Uso: source env.sh && python3 stitch_islands.py && python3 check_3op.py"""
import math, os
ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STEP_MM", "0.05"); os.environ.setdefault("CLR", "0.13")
src = open(os.path.join(ROOT, "repair_astar.py")).read().split("# ---------- GND pads")[0]
exec(src)

pcbnew.ZONE_FILLER(board).Fill(board.Zones())
segs, vias, pads = collect()
gnd_points = [(vx, vy) for (vx, vy), vnet in vias if vnet == "GND"] + \
             [pc for bbox, play, ref, num, pnet, pc, drill in pads
              if pnet == "GND" and play is None]

def in_poly(p, verts):
    inside = False
    for (x1, y1), (x2, y2) in zip(verts, verts[1:] + verts[:1]):
        if (y1 <= p[1] < y2) or (y2 <= p[1] < y1):
            if p[0] < x1 + (p[1]-y1) * (x2-x1) / (y2-y1):
                inside = not inside
    return inside

def via_ok_exact(p, dia):
    vr = dia / 2
    if not ((-6.7+vr < p[0] < 100.7-vr and -6.7+vr < p[1] < 22.7-vr) or
            (-6.7+vr < p[0] < 40.7-vr and 22.7-vr <= p[1] < 101.7-vr)):
        return False
    if any(math.hypot(p[0]-hx, p[1]-hy) < 2.3 for hx, hy in HOLES):
        return False
    for a, b, hw, clay, cnet in segs:
        if cnet != "GND" and d_pt_seg(p, a, b) < hw + vr + 0.128:
            return False
    for bbox, play, ref, num, pnet, pc, drill in pads:
        if pnet != "GND" and math.hypot(
                p[0]-max(bbox[0], min(p[0], bbox[2])),
                p[1]-max(bbox[1], min(p[1], bbox[3]))) < vr + 0.128:
            return False
        if drill > 0 and math.hypot(p[0]-pc[0], p[1]-pc[1]) < (0.2+drill)/2 + 0.26:
            return False
    if any(math.hypot(p[0]-vx, p[1]-vy) < vr + VR + 0.128 for (vx, vy), vnet in vias):
        return False
    return True

added = 0
for z in list(board.Zones()):
    if z.GetNetname() != "GND" or z.GetIsRuleArea() or z.GetLayer() not in (pcbnew.F_Cu, pcbnew.B_Cu):
        continue
    lay = z.GetLayer(); ps = z.GetFilledPolysList(lay)
    for oi in range(ps.OutlineCount()):
        ol = ps.Outline(oi)
        verts = [local(ol.CPoint(i)) for i in range(ol.PointCount())]
        if any(in_poly(p, verts) for p in gnd_points):
            continue
        area = abs(ol.Area()) / 1e12
        xs = [v[0] for v in verts]; ys = [v[1] for v in verts]
        placed = False
        for dia in (0.30, 0.25):
            vr = dia / 2
            cands = []
            x = min(xs)
            while x <= max(xs):
                y = min(ys)
                while y <= max(ys):
                    p = (round(x, 2), round(y, 2))
                    # dentro do fragmento com margem p/ anel
                    if in_poly(p, verts) and all(
                            in_poly((p[0]+dx, p[1]+dy), verts)
                            for dx, dy in ((vr,0),(-vr,0),(0,vr),(0,-vr))):
                        cands.append(p)
                    y += 0.1
                x += 0.1
            for p in cands:
                if via_ok_exact(p, dia):
                    v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
                    v.SetWidth(MM(dia)); v.SetDrill(MM(0.2 if dia >= 0.4 else 0.15))
                    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj["GND"])
                    board.Add(v); vias.append((p, "GND")); gnd_points.append(p)
                    added += 1; placed = True
                    print(f"{LNAME[lay]} fragmento {area:.1f} mm2: via {dia:.2f} em {p}")
                    break
            if placed: break
        if not placed:
            print(f"{LNAME[lay]} fragmento {area:.1f} mm2 em "
                  f"x{min(xs):.1f}..{max(xs):.1f} y{min(ys):.1f}..{max(ys):.1f}: SEM VIA")
print("vias de ilha adicionadas:", added)
board.Save(PCB)
