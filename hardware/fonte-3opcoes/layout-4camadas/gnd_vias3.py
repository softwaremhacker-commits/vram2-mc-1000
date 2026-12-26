#!/usr/bin/env python3
"""GND residual 2: via sobre borda do pad com busca fina (0,01 mm),
clearance exata 0,128; tenta via 0,45 e depois 0,40x0,20 (anel 0,10).
Uso: source env.sh && python3 gnd_vias3.py && python3 check_3op.py"""
import math, os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STEP_MM", "0.05"); os.environ.setdefault("CLR", "0.13")
src = open(os.path.join(ROOT, "repair_astar.py")).read().split("# ---------- GND pads")[0]
exec(src)

segs0, vias0, pads0 = collect()
todo = []
for ref, fp in fps.items():
    for pad in fp.Pads():
        if pad.GetNetname() != "GND" or pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH: continue
        pc = local(pad.GetPosition()); lay = pad.GetLayerSet().CuStack()[0]
        bb = pad.GetBoundingBox()
        bbox = (pcbnew.ToMM(bb.GetX())-15, 112-pcbnew.ToMM(bb.GetY()+bb.GetHeight()),
                pcbnew.ToMM(bb.GetX()+bb.GetWidth())-15, 112-pcbnew.ToMM(bb.GetY()))
        def inbb(p, m=0.05, bbox=bbox):
            return bbox[0]-m <= p[0] <= bbox[2]+m and bbox[1]-m <= p[1] <= bbox[3]+m
        ok = any(clay == lay and cnet == "GND" and (inbb(a) or inbb(b))
                 for a, b, hw, clay, cnet in segs0) or \
             any(vnet == "GND" and inbb((vx, vy), 0.25) for (vx, vy), vnet in vias0)
        if not ok: todo.append((ref, pad.GetNumber()))
print("pads GND isolados (geometrico):", todo)
segs, vias, pads = collect()

def try_via(ref, num, dia):
    vr = dia / 2
    pad = [p for p in fps[ref].Pads() if p.GetNumber() == num][0]
    pc = local(pad.GetPosition()); bb = pad.GetBoundingBox()
    bbox = (pcbnew.ToMM(bb.GetX()) - 15, 112 - pcbnew.ToMM(bb.GetY() + bb.GetHeight()),
            pcbnew.ToMM(bb.GetX() + bb.GetWidth()) - 15, 112 - pcbnew.ToMM(bb.GetY()))
    near_segs = [(a,b,hw) for a,b,hw,clay,cnet in segs if cnet != "GND"
                 and d_pt_seg(pc, a, b) < 4]
    near_pads = [(bb2,pc2,drill) for bb2,play,r2,n2,pnet,pc2,drill in pads
                 if pnet != "GND" and math.hypot(pc2[0]-pc[0], pc2[1]-pc[1]) < 4]
    near_vias = [(vx,vy) for (vx,vy),vnet in vias
                 if math.hypot(vx-pc[0], vy-pc[1]) < 4]
    drills = [(pc2,drill) for bb2,play,r2,n2,pnet,pc2,drill in pads
              if drill > 0 and math.hypot(pc2[0]-pc[0], pc2[1]-pc[1]) < 4]
    cands = []
    for ix in range(-90, 91):
        for iy in range(-90, 91):
            p = (pc[0] + ix * 0.01, pc[1] + iy * 0.01)
            dpad = math.hypot(p[0]-max(bbox[0],min(p[0],bbox[2])),
                              p[1]-max(bbox[1],min(p[1],bbox[3])))
            if dpad > vr - 0.05: continue  # anel sobrepoe pad >=0,05
            cands.append((math.hypot(p[0]-pc[0], p[1]-pc[1]), p))
    for d, p in sorted(cands, reverse=True):
        # copper-edge 0,30: centro longe do contorno L
        if not ((-6.7+vr < p[0] < 100.7-vr and -6.7+vr < p[1] < 22.7-vr) or
                (-6.7+vr < p[0] < 40.7-vr and 22.7-vr <= p[1] < 101.7-vr)):
            continue
        if any(d_pt_seg(p, a, b) < hw + vr + 0.128 for a, b, hw in near_segs): continue
        if any(math.hypot(p[0]-max(bb2[0],min(p[0],bb2[2])),
                          p[1]-max(bb2[1],min(p[1],bb2[3]))) < vr + 0.128
               for bb2, pc2, drill in near_pads): continue
        if any(math.hypot(p[0]-vx, p[1]-vy) < vr + VR + 0.128 for vx, vy in near_vias): continue
        if any(math.hypot(p[0]-pc2[0], p[1]-pc2[1]) < (0.2+drill)/2 + 0.26
               for pc2, drill in drills): continue
        v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
        v.SetWidth(MM(dia)); v.SetDrill(MM(0.2 if dia>=0.4 else 0.15))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj["GND"])
        board.Add(v); vias.append((p, "GND"))
        print(f"{ref}-{num}: via {dia:.2f} em ({p[0]:.2f},{p[1]:.2f}) local")
        return True
    return False

for ref, num in todo:
    ok = try_via(ref, num, 0.30) or try_via(ref, num, 0.25)
    if not ok: print(f"{ref}-{num}: FALHOU via-in-pad 0,45/0,40")
    board.Save(PCB)
print("saved", PCB)
