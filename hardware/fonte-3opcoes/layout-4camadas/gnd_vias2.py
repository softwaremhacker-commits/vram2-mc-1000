#!/usr/bin/env python3
"""GND residual: pads SMD ainda abertos (drc-report) ligam por trilha
na face ate cobre GND existente da face (stub/via/pad TH) ou ponto
de via nova; fallback via sobre a borda do pad com clearance exata.
Uso: source env.sh && python3 gnd_vias2.py && python3 check_3op.py"""
import math, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STEP_MM", "0.05"); os.environ.setdefault("CLR", "0.13")
src = open(os.path.join(ROOT, "repair_astar.py")).read().split("# ---------- GND pads")[0]
exec(src)

txt = open(os.path.join(ROOT, "drc-report-3op.txt")).read()
blocks = re.split(r"(?=^\[)", txt, flags=re.M)
todo = sorted(set((m.group(2), m.group(1)) for b in blocks
                  if b.startswith("[unconnected_items]")
                  for m in [re.search(r"Pad (\S+) \[GND\] of (\S+) on", b)] if m))
print("pads GND abertos:", todo)

def gnd_copper_mask(li):
    lay = LAYERS[li]; mask = np.zeros((NY, NX), bool)
    segs, vias, pads = collect()
    for a, b, hw, clay, cnet in segs:
        if cnet != "GND" or clay != lay: continue
        n = max(2, int(math.hypot(b[0]-a[0], b[1]-a[1]) / (STEP/2)) + 1)
        for i in range(n + 1):
            x = a[0] + (b[0]-a[0]) * i / n; y = a[1] + (b[1]-a[1]) * i / n
            iy, ix = cell(x, y)
            if 0 <= iy < NY and 0 <= ix < NX: mask[iy, ix] = True
    for (vx, vy), vnet in vias:
        if vnet != "GND": continue
        iy, ix = cell(vx, vy); mask[iy, ix] = True
    for bbox, play, ref, num, pnet, pc, drill in pads:
        if pnet == "GND" and play is None:
            iy, ix = cell(*pc); mask[iy, ix] = True
    return mask

def via_in_pad(ref, num):
    pad = [p for p in fps[ref].Pads() if p.GetNumber() == num][0]
    pc = local(pad.GetPosition()); bb = pad.GetBoundingBox()
    bbox = (pcbnew.ToMM(bb.GetX()) - 15, 112 - pcbnew.ToMM(bb.GetY() + bb.GetHeight()),
            pcbnew.ToMM(bb.GetX() + bb.GetWidth()) - 15, 112 - pcbnew.ToMM(bb.GetY()))
    segs, vias, pads = collect()
    cands = []
    for ix in range(-32, 33):
        for iy in range(-32, 33):
            p = (pc[0] + ix * 0.025, pc[1] + iy * 0.025)
            dpad = math.hypot(p[0]-max(bbox[0],min(p[0],bbox[2])),
                              p[1]-max(bbox[1],min(p[1],bbox[3])))
            if dpad > 0.10: continue
            cands.append((math.hypot(p[0]-pc[0], p[1]-pc[1]), p))
    for d, p in sorted(cands, reverse=True):  # prefere borda externa do pad
        if any(d_pt_seg(p, a, b) < hw + VR + 0.13
               for a, b, hw, clay, cnet in segs if cnet != "GND"): continue
        if any(math.hypot(p[0]-max(bb2[0],min(p[0],bb2[2])),
                          p[1]-max(bb2[1],min(p[1],bb2[3]))) < VR + 0.13
               for bb2, play, r2, n2, pnet, pc2, drill in pads if pnet != "GND"): continue
        if any(math.hypot(p[0]-vx, p[1]-vy) < 0.60 for (vx, vy), vnet in vias): continue
        if any(drill > 0 and math.hypot(p[0]-pc2[0], p[1]-pc2[1]) < (0.2+drill)/2 + 0.27
               for bb2, play, r2, n2, pnet, pc2, drill in pads): continue
        v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
        v.SetWidth(MM(0.45)); v.SetDrill(MM(0.2))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj["GND"])
        board.Add(v)
        print(f"{ref}-{num}: via na borda do pad em ({p[0]:.3f},{p[1]:.3f}) local")
        return True
    return False

for ref, num in todo:
    pc, lis = pad_cell(ref, num); li = lis[0]; lay = LAYERS[li]
    blocked, via_ok = rasterize("GND", 0.075)
    unblock_disk(blocked, li, pc[0], pc[1], 0.55)
    gmask = gnd_copper_mask(li)
    target = np.zeros((3, NY, NX), bool)
    target[li] = (via_ok | gmask) & ~blocked[li]
    iy0, ix0 = cell(pc[0]-0.4, pc[1]-0.4); iy1, ix1 = cell(pc[0]+0.4, pc[1]+0.4)
    target[li, max(0,iy0):iy1+1, max(0,ix0):ix1+1] = False
    iy, ix = cell(*pc)
    path = astar(blocked, via_ok, [(li, iy, ix)], target, allow_via=False)
    if path is None:
        ok = via_in_pad(ref, num)
        print(f"{ref}-{num}: sem caminho; via-in-pad {'ok' if ok else 'FALHOU'}")
    else:
        ns, nv, tot = emit(path, "GND", 0.15)
        eiy, eix = path[-1][1], path[-1][2]
        if not gmask[eiy, eix]:
            p = xy(eiy, eix)
            v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
            v.SetWidth(MM(0.45)); v.SetDrill(MM(0.2))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj["GND"])
            board.Add(v); nv += 1
        print(f"{ref}-{num} {LNAME[lay]}: {ns} seg, {nv} via, {tot:.1f} mm")
    board.Save(PCB)
print("saved", PCB)
