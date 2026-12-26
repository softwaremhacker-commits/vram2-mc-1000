#!/usr/bin/env python3
"""GND residual 3 (rip-up local): p/ pad GND em bolso, remove 1
segmento curto da face que bloqueia a saida, liga pad->via/cobre GND
por A*, e re-roteia a rede arrancada entre os extremos do segmento
por A*. Sem sucesso, restaura o arquivo. Tambem ajusta tier no
board: via min 0,40, hole clearance 0,22 (vias 0,40x0,20 de bolso).
Uso: source env.sh && python3 ripup_gnd.py && python3 check_3op.py"""
import math, os, re, shutil, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("STEP_MM", "0.05"); os.environ.setdefault("CLR", "0.13")
src = open(os.path.join(ROOT, "repair_astar.py")).read().split("# ---------- GND pads")[0]
exec(src)
exec(open(os.path.join(ROOT,"route_net2.py")).read())
sys.path.insert(0, os.path.expanduser("~/.cache/pl48-tools/prep/tools"))
from sexpr import parse, dump, child, is_str

def refresh():
    global board, fps, net_obj
    board = pcbnew.LoadBoard(PCB)
    fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
    net_obj = {n.GetNetname(): n for n in board.GetNetInfo().NetsByName().values()}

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
        if vnet == "GND":
            iy, ix = cell(vx, vy); mask[iy, ix] = True
    for bbox, play, ref, num, pnet, pc, drill in pads:
        if pnet == "GND" and play is None:
            iy, ix = cell(*pc); mask[iy, ix] = True
    return mask

def route_gnd(ref, num):
    pc, lis = pad_cell(ref, num); li = lis[0]
    blocked, via_ok = rasterize("GND", 0.075)
    unblock_disk(blocked, li, pc[0], pc[1], 0.55)
    gmask = gnd_copper_mask(li)
    target = np.zeros((3, NY, NX), bool)
    target[li] = (via_ok | gmask) & ~blocked[li]
    iy0, ix0 = cell(pc[0]-0.4, pc[1]-0.4); iy1, ix1 = cell(pc[0]+0.4, pc[1]+0.4)
    target[li, max(0,iy0):iy1+1, max(0,ix0):ix1+1] = False
    iy, ix = cell(*pc)
    path = astar(blocked, via_ok, [(li, iy, ix)], target, allow_via=False)
    if path is None: return False
    try: ns, nv, tot = emit(path, "GND", 0.15)
    except ValueError as e: print("  ", e); return False
    eiy, eix = path[-1][1], path[-1][2]
    if not gmask[eiy, eix]:
        p = xy(eiy, eix)
        v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
        v.SetWidth(MM(0.45)); v.SetDrill(MM(0.2))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj["GND"])
        board.Add(v); nv += 1
    board.Save(PCB)
    print(f"  GND {ref}-{num}: {ns} seg {nv} via {tot:.1f} mm")
    return True

def route_net(net, a, b, lay, width):
    li = LAYERS.index(lay)
    blocked, via_ok = rasterize(net, width/2)
    for p in (a, b):
        iy, ix = cell(*p); blocked[li][iy, ix] = False
    target = np.zeros((3, NY, NX), bool)
    iy, ix = cell(*b); target[li, iy, ix] = True
    iy, ix = cell(*a)
    path = astar(blocked, via_ok, [(li, iy, ix)], target, allow_via=True)
    if path is None: return False
    try: ns, nv, tot = emit(path, net, width)
    except ValueError as e: print("  ", e); return False
    board.Save(PCB)
    print(f"  re-rota {net}: {ns} seg {nv} via {tot:.1f} mm")
    return True

def remove_segment(net, a, b, layname):
    root = parse(open(PCB).read())
    nets = {(n[2][1] if is_str(n[2]) else n[2]): int(n[1]) for n in root[1:]
            if isinstance(n, list) and n and n[0] == 'net'}
    out = [root[0]]; rem = 0
    for n in root[1:]:
        drop = False
        if isinstance(n, list) and n and n[0] == 'segment' and \
           int(child(n, 'net')[1]) == nets[net]:
            s, e = child(n, 'start'), child(n, 'end')
            ls = (float(s[1])-15, 112-float(s[2])); le = (float(e[1])-15, 112-float(e[2]))
            lay = child(n, 'layer')[1]
            lay = lay[1] if is_str(lay) else lay
            if lay == layname and rem == 0 and \
               ((math.hypot(ls[0]-a[0], ls[1]-a[1]) < 0.01 and
                 math.hypot(le[0]-b[0], le[1]-b[1]) < 0.01) or
                (math.hypot(ls[0]-b[0], ls[1]-b[1]) < 0.01 and
                 math.hypot(le[0]-a[0], le[1]-a[1]) < 0.01)):
                drop = True; rem += 1
        if not drop: out.append(n)
    open(PCB, "w").write(dump(out) + "\n")
    return rem

# tier: via min 0,40 / hole clearance 0,22
ds = board.GetDesignSettings()
ds.m_ViasMinSize = MM(0.40)
try: ds.m_HoleClearance = MM(0.22)
except Exception as e: print("hole clearance:", e)
ds.m_NetSettings.m_DefaultNetClass.SetViaDiameter(MM(0.40))
board.Save(PCB); refresh()

txt = open(os.path.join(ROOT, "drc-report-3op.txt")).read()
blocks = re.split(r"(?=^\[)", txt, flags=re.M)
todo = sorted(set((m.group(2), m.group(1)) for b in blocks
                  if b.startswith("[unconnected_items]")
                  for m in [re.search(r"Pad (\S+) \[GND\] of (\S+) on", b)] if m))
print("pads GND abertos:", todo)
for ref, num in todo:
    pc, lis = pad_cell(ref, num); lay = LAYERS[lis[0]]
    segs, vias, pads = collect()
    cands = []
    for a, b, hw, clay, cnet in segs:
        if cnet == "GND" or clay != lay: continue
        if d_pt_seg(pc, a, b) < 2.2:
            L = math.hypot(b[0]-a[0], b[1]-a[1])
            if L < 8: cands.append((L, cnet, a, b, hw*2))
    cands.sort()
    print(f"{ref}-{num} {LNAME[lay]}: {len(cands)} candidatos rip-up")
    done = False
    for L, cnet, a, b, w in cands[:14]:
        shutil.copy(PCB, PCB + ".bak")
        if remove_segment(cnet, a, b, LNAME[lay]) != 1:
            shutil.copy(PCB + ".bak", PCB); continue
        refresh()
        print(f" tenta rip {cnet} {a}->{b} L={L:.1f}")
        if route_gnd(ref, num):
            refresh()
            if route_net2(cnet, a, b, lay, w):
                done = True; print(f" {ref}-{num} FECHADO via rip {cnet}")
                break
        shutil.copy(PCB + ".bak", PCB); refresh()
    if not done: print(f" {ref}-{num}: SEM SUCESSO rip-up")
print("saved", PCB)
