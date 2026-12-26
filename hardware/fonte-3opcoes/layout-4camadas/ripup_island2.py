#!/usr/bin/env python3
"""Ilhas GND: rip-up de 1 segmento que bloqueia via dentro do
fragmento, via GND, re-rota da rede arrancada. Rollback em falha.
Uso: source env.sh && python3 ripup_island.py && python3 check_3op.py"""
import math, os, shutil
ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STEP_MM", "0.05"); os.environ.setdefault("CLR", "0.13")
src = open(os.path.join(ROOT, "ripup_gnd.py")).read().split("# tier:")[0]
exec(src)
exec(open(os.path.join(ROOT, "route_net2.py")).read())
exec(open(os.path.join(ROOT, "stitch_islands.py")).read()
     .split("added = 0")[0].split("exec(src)")[1])

def fragments():
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    segs, vias, pads = collect()
    gpts = [(vx, vy) for (vx, vy), vnet in vias if vnet == "GND"] + \
           [pc for bbox, play, ref, num, pnet, pc, drill in pads
            if pnet == "GND" and play is None]
    out = []
    for z in board.Zones():
        if z.GetNetname() != "GND" or z.GetIsRuleArea() or \
           z.GetLayer() not in (pcbnew.F_Cu, pcbnew.B_Cu):
            continue
        lay = z.GetLayer(); ps = z.GetFilledPolysList(lay)
        for oi in range(ps.OutlineCount()):
            ol = ps.Outline(oi)
            verts = [local(ol.CPoint(i)) for i in range(ol.PointCount())]
            if not any(in_poly(p, verts) for p in gpts):
                out.append((lay, verts, abs(ol.Area())/1e12))
    return out

for lay, verts, area in fragments():
    segs, vias, pads = collect()
    xs = [v[0] for v in verts]; ys = [v[1] for v in verts]
    # candidatos: ponto de via no fragmento com poucos bloqueadores
    cands = []
    for dia in (0.35, 0.30):
        vr = dia/2
        x = min(xs)
        while x <= max(xs):
            y = min(ys)
            while y <= max(ys):
                p = (round(x,2), round(y,2))
                if in_poly(p, verts) and all(
                        in_poly((p[0]+dx, p[1]+dy), verts)
                        for dx, dy in ((vr,0),(-vr,0),(0,vr),(0,-vr))):
                    blockers = []
                    for a, b, hw, clay, cnet in segs:
                        if cnet != "GND" and d_pt_seg(p, a, b) < hw + vr + 0.128:
                            blockers.append((math.hypot(b[0]-a[0], b[1]-a[1]),
                                             cnet, a, b, clay, hw*2))
                    pad_block = any(
                        pnet != "GND" and math.hypot(
                            p[0]-max(bbox[0],min(p[0],bbox[2])),
                            p[1]-max(bbox[1],min(p[1],bbox[3]))) < vr + 0.128
                        for bbox, play, ref, num, pnet, pc, drill in pads)
                    via_block = any(math.hypot(p[0]-vx, p[1]-vy) < vr + VR + 0.128
                                    for (vx, vy), vnet in vias)
                    if not pad_block and not via_block and 1 <= len(blockers) <= 3:
                        cands.append((len(blockers), sum(b[0] for b in blockers),
                                      dia, p, blockers))
                y += 0.05
            x += 0.05
    cands.sort(key=lambda c: (c[0], c[1]))
    print(f"{LNAME[lay]} fragmento {area:.1f} mm2: {len(cands)} pontos rip-up", flush=True)
    done = False
    seen = set()
    for nb, totlen, dia, p, blockers in cands[:400]:
        key = tuple(sorted((b[1], b[2], b[3]) for b in blockers))
        if key in seen: continue
        seen.add(key)
        # expande cada extremo separadamente (par de extremos correto)
        segs_all, _, _ = collect()
        expanded = []
        for L, cnet, a, b, clay, w in blockers:
            chain = [(L, cnet, a, b, clay, w)]
            ends = [a, b]
            for side in range(2):
                e = ends[side]
                for _ in range(2):
                    nxt = None
                    for a2, b2, hw2, clay2, cnet2 in segs_all:
                        if cnet2 != cnet or clay2 != clay: continue
                        if any(math.hypot(a2[0]-x[2][0], a2[1]-x[2][1]) < 0.01 and
                               math.hypot(b2[0]-x[3][0], b2[1]-x[3][1]) < 0.01
                               for x in chain): continue
                        if math.hypot(a2[0]-e[0], a2[1]-e[1]) < 0.01:
                            nxt = (a2, b2, hw2); break
                        if math.hypot(b2[0]-e[0], b2[1]-e[1]) < 0.01:
                            nxt = (b2, a2, hw2); break
                    if nxt is None: break
                    a2, b2, hw2 = nxt
                    chain.append((math.hypot(b2[0]-a2[0], b2[1]-a2[1]),
                                  cnet, a2, b2, clay, hw2*2))
                    e = b2
                ends[side] = e
            expanded.append((cnet, chain, ends, clay, w))
        shutil.copy(PCB, PCB + ".bak")
        ok = True
        for cnet, chain, ends, clay, w in expanded:
            for L, cn, a, b, cl, ww in chain:
                if remove_segment(cn, a, b, LNAME[cl]) != 1:
                    ok = False; break
        if ok:
            refresh()
            v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
            v.SetWidth(MM(dia)); v.SetDrill(MM(0.2 if dia >= 0.4 else 0.15))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj["GND"])
            board.Add(v); board.Save(PCB); refresh()
            ok2 = True
            for cnet, chain, ends, clay, w in expanded:
                if len(ends) >= 2 and not route_net2(cnet, ends[0], ends[-1], clay, w):
                    ok2 = False; break
                refresh()
            if ok2:
                done = True
                print(f" FECHADO via {dia:.2f} em {p} rip {[b[1] for b in blockers]}",
                      flush=True)
                break
        shutil.copy(PCB + ".bak", PCB); refresh()
    if not done:
        print(" SEM SUCESSO", flush=True)
print("saved", PCB)
