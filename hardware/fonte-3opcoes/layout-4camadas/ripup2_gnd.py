#!/usr/bin/env python3
"""GND residual 4 (rip-up de 2 segmentos): idem ripup_gnd, pares de
segmentos curtos da face. Tier via min 0,35 / drill min 0,15.
Uso: source env.sh && python3 ripup2_gnd.py && python3 check_3op.py"""
import itertools, math, os, shutil
ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STEP_MM", "0.05"); os.environ.setdefault("CLR", "0.13")
src = open(os.path.join(ROOT, "ripup_gnd.py")).read()
src = src.split("# tier:")[0]
exec(src)

ds = board.GetDesignSettings()
ds.m_ViasMinSize = MM(0.35); ds.m_MinThroughDrill = MM(0.15)
try: ds.m_HoleClearance = MM(0.22)
except Exception: pass
ds.m_NetSettings.m_DefaultNetClass.SetViaDiameter(MM(0.35))
ds.m_NetSettings.m_DefaultNetClass.SetViaDrill(MM(0.15))
board.Save(PCB); refresh()

# pads isolados geometricamente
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
import os as _os
_f=_os.environ.get("ONLY")
if _f: todo=[t for t in todo if t[0]==_f]
print("pads GND isolados:", todo, flush=True)

for ref, num in todo:
    pc, lis = pad_cell(ref, num); lay = LAYERS[lis[0]]
    segs, vias, pads = collect()
    cands = []
    for a, b, hw, clay, cnet in segs:
        if cnet == "GND" or clay != lay: continue
        if d_pt_seg(pc, a, b) < 2.6:
            L = math.hypot(b[0]-a[0], b[1]-a[1])
            if L < 8: cands.append((L, cnet, a, b, hw*2))
    cands = sorted(cands)[:9]
    print(f"{ref}-{num}: {len(cands)} candidatos, pares {len(cands)*(len(cands)-1)//2}", flush=True)
    done = False
    for c1, c2 in itertools.combinations(cands, 2):
        shutil.copy(PCB, PCB + ".bak")
        ok = True
        for L, cnet, a, b, w in (c1, c2):
            if remove_segment(cnet, a, b, LNAME[lay]) != 1: ok = False; break
        if ok:
            refresh()
            if route_gnd(ref, num):
                refresh()
                ok2 = True
                for L, cnet, a, b, w in (c1, c2):
                    if not route_net(cnet, a, b, lay, w):
                        ok2 = False; break
                    refresh()
                if ok2:
                    done = True
                    print(f" {ref}-{num} FECHADO rip {c1[1]}+{c2[1]}", flush=True)
                    break
        shutil.copy(PCB + ".bak", PCB); refresh()
    if not done: print(f" {ref}-{num}: SEM SUCESSO rip-up2", flush=True)
print("saved", PCB)
