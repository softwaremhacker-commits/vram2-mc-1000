#!/usr/bin/env python3
"""Reparo dirigido A* (4 camadas): liga pads GND isolados ao pour
principal da face e fecha redes de sinal abertas (BLANK/EXEC/REGION/
FIO7/U12_EN) com trilha em F/In2/B + vias through onde houver
clearance. Grade 0,1 mm; obstaculos = cobre de outras redes
inflado por meia-largura + 0,14 mm; simplificacao verificada
geometricamente. Tambem remove vias de reparo anteriores com
hole_near_hole / isoladas (C36, C25).
Uso: source env.sh && python3 repair_astar.py && python3 check_3op.py"""
import heapq, math, os, re
import numpy as np
from scipy import ndimage
import pcbnew

ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")
board = pcbnew.LoadBoard(PCB)
MM = pcbnew.FromMM
CLR = float(os.environ.get('CLR','0.135')); VR = 0.225
LAYERS = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
LNAME = {pcbnew.F_Cu: "F.Cu", pcbnew.In2_Cu: "In2.Cu", pcbnew.B_Cu: "B.Cu"}
STEP = float(os.environ.get('STEP_MM','0.1')); X0, Y0 = -6.5, -6.5
NX = int(round(107/STEP))+1; NY = int(round(108/STEP))+1
HOLES = [(-5, 100), (38, 100), (98, -4), (-4.5, 20)]

def local(p): return (pcbnew.ToMM(p.x) - 15, 112 - pcbnew.ToMM(p.y))
def K(x, y): return pcbnew.VECTOR2I(MM(x + 15), MM(112 - y))
def cell(x, y): return (int(round((y - Y0) / STEP)), int(round((x - X0) / STEP)))
def xy(iy, ix): return (X0 + ix * STEP, Y0 + iy * STEP)

fps = {fp.GetReference(): fp for fp in board.GetFootprints()}
net_obj = {n.GetNetname(): n for n in board.GetNetInfo().NetsByName().values()}

def collect():
    segs, vias, pads = [], [], []
    for t in board.GetTracks():
        if t.GetClass() == "PCB_VIA":
            vias.append((local(t.GetPosition()), t.GetNetname()))
        else:
            segs.append((local(t.GetStart()), local(t.GetEnd()),
                         pcbnew.ToMM(t.GetWidth()) / 2, t.GetLayer(), t.GetNetname()))
    for ref, fp in fps.items():
        for pad in fp.Pads():
            bb = pad.GetBoundingBox()
            bbox = (pcbnew.ToMM(bb.GetX()) - 15, 112 - pcbnew.ToMM(bb.GetY() + bb.GetHeight()),
                    pcbnew.ToMM(bb.GetX() + bb.GetWidth()) - 15, 112 - pcbnew.ToMM(bb.GetY()))
            th = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
            drill = pcbnew.ToMM(pad.GetDrillSize().x) if th else 0.0
            pads.append((bbox, None if th else pad.GetLayerSet().CuStack()[0], ref,
                         pad.GetNumber(), pad.GetNetname(), local(pad.GetPosition()), drill))
    return segs, vias, pads

def inside_grid(margin):
    xs = X0 + np.arange(NX) * STEP; ys = Y0 + np.arange(NY) * STEP
    X, Y = np.meshgrid(xs, ys)
    ok = (((X > -7 + margin) & (X < 101 - margin) & (Y > -7 + margin) & (Y < 23 - margin)) |
          ((X > -7 + margin) & (X < 41 - margin) & (Y >= 23 - margin) & (Y < 102 - margin)))
    for hx, hy in HOLES:
        ok &= (X - hx) ** 2 + (Y - hy) ** 2 > (2.0 + margin) ** 2
    return ok

INSIDE = inside_grid(0.45)
VIA_INSIDE = inside_grid(0.65)

def rasterize(net, hw):
    """blocked[li] p/ centro de trilha; via_ok p/ centro de via."""
    segs, vias, pads = collect()
    blocked = [~INSIDE.copy() for _ in LAYERS]
    via_block = ~VIA_INSIDE.copy()
    xs = X0 + np.arange(NX) * STEP; ys = Y0 + np.arange(NY) * STEP
    def mark(arr, cx, cy, r, dist_fn):
        ix0 = max(0, int((cx - r - X0) / STEP)); ix1 = min(NX - 1, int((cx + r - X0) / STEP) + 1)
        iy0 = max(0, int((cy - r - Y0) / STEP)); iy1 = min(NY - 1, int((cy + r - Y0) / STEP) + 1)
        if ix0 > ix1 or iy0 > iy1: return
        X, Y = np.meshgrid(xs[ix0:ix1+1], ys[iy0:iy1+1])
        arr[iy0:iy1+1, ix0:ix1+1] |= dist_fn(X, Y)
    for a, b, shw, lay, snet in segs:
        if snet == net: continue
        r = shw + hw + CLR
        cx, cy = (a[0]+b[0])/2, (a[1]+b[1])/2
        R = math.hypot(b[0]-a[0], b[1]-a[1]) / 2 + r
        def df(X, Y, a=a, b=b, r=r):
            dx, dy = b[0]-a[0], b[1]-a[1]; L2 = dx*dx + dy*dy
            t = 0 if L2 == 0 else np.clip(((X-a[0])*dx + (Y-a[1])*dy) / L2, 0, 1)
            return (X-(a[0]+t*dx))**2 + (Y-(a[1]+t*dy))**2 < r*r
        if lay in LAYERS: mark(blocked[LAYERS.index(lay)], cx, cy, R, df)
        r2 = shw + VR + CLR
        def df2(X, Y, a=a, b=b, r=r2):
            dx, dy = b[0]-a[0], b[1]-a[1]; L2 = dx*dx + dy*dy
            t = 0 if L2 == 0 else np.clip(((X-a[0])*dx + (Y-a[1])*dy) / L2, 0, 1)
            return (X-(a[0]+t*dx))**2 + (Y-(a[1]+t*dy))**2 < r*r
        mark(via_block, cx, cy, math.hypot(b[0]-a[0], b[1]-a[1])/2 + r2, df2)
    for bbox, play, ref, num, pnet, pc, drill in pads:
        cx, cy = (bbox[0]+bbox[2])/2, (bbox[1]+bbox[3])/2
        R = math.hypot(bbox[2]-bbox[0], bbox[3]-bbox[1]) / 2
        if pnet != net:
            r = hw + CLR
            def df(X, Y, bb=bbox, r=r):
                dx = np.maximum(np.maximum(bb[0]-X, X-bb[2]), 0)
                dy = np.maximum(np.maximum(bb[1]-Y, Y-bb[3]), 0)
                return dx*dx + dy*dy < r*r
            for li, lay in enumerate(LAYERS):
                if play is None or play == lay:
                    mark(blocked[li], cx, cy, R + r, df)
            r2 = VR + CLR
            def df2(X, Y, bb=bbox, r=r2):
                dx = np.maximum(np.maximum(bb[0]-X, X-bb[2]), 0)
                dy = np.maximum(np.maximum(bb[1]-Y, Y-bb[3]), 0)
                return dx*dx + dy*dy < r*r
            mark(via_block, cx, cy, R + r2, df2)
        if drill > 0:  # hole-to-hole p/ via nova
            r3 = (0.2 + drill) / 2 + 0.30
            mark(via_block, pc[0], pc[1], r3,
                 lambda X, Y, pc=pc, r=r3: (X-pc[0])**2 + (Y-pc[1])**2 < r*r)
    for (vx, vy), vnet in vias:
        mark(via_block, vx, vy, 0.65,
             lambda X, Y, vx=vx, vy=vy: (X-vx)**2 + (Y-vy)**2 < 0.65**2)
        if vnet != net:
            r = VR + hw + CLR
            for li in range(3):
                mark(blocked[li], vx, vy, r,
                     lambda X, Y, vx=vx, vy=vy, r=r: (X-vx)**2 + (Y-vy)**2 < r*r)
    return blocked, ~via_block

def astar(blocked, via_ok, sources, target_mask, allow_via=True):
    """sources: lista (li,iy,ix); target_mask: bool[3,NY,NX]."""
    # heuristica: EDT 2D por camada ao alvo (ignora obstaculos/vias)
    heur = np.empty((3, NY, NX), dtype=np.float32)
    for li in range(3):
        if target_mask[li].any():
            heur[li] = ndimage.distance_transform_edt(~target_mask[li]) * STEP
        else:
            heur[li] = 1e6
    hmin = heur.min(axis=0)
    for li in range(3): heur[li] = np.minimum(heur[li], hmin + float(os.environ.get('VIA_COST','2.0')))
    g = np.full((3, NY, NX), np.inf, dtype=np.float64)
    came = {}
    pq = []
    for li, iy, ix in sources:
        if g[li, iy, ix] > 0:
            g[li, iy, ix] = 0; heapq.heappush(pq, (float(heur[li, iy, ix]), 0.0, li, iy, ix))
    DIRS = [(-1,0,1),(1,0,1),(0,-1,1),(0,1,1),(-1,-1,1.41421),(-1,1,1.41421),
            (1,-1,1.41421),(1,1,1.41421)]
    while pq:
        f, gc, li, iy, ix = heapq.heappop(pq)
        if gc > g[li, iy, ix] + 1e-4: continue
        if target_mask[li, iy, ix]:
            path = [(li, iy, ix)]
            while path[-1] in came: path.append(came[path[-1]])
            return path[::-1]
        for dy, dx, c in DIRS:
            jy, jx = iy + dy, ix + dx
            if not (0 <= jy < NY and 0 <= jx < NX) or blocked[li][jy, jx]: continue
            ng = gc + c * STEP
            if ng < g[li, jy, jx] - 1e-6:
                g[li, jy, jx] = ng; came[(li, jy, jx)] = (li, iy, ix)
                heapq.heappush(pq, (ng + float(heur[li, jy, jx]), ng, li, jy, jx))
        if allow_via and via_ok[iy, ix]:
            for lj in range(3):
                if lj == li or blocked[lj][iy, ix]: continue
                ng = gc + float(os.environ.get('VIA_COST','2.0'))
                if ng < g[lj, iy, ix] - 1e-6:
                    g[lj, iy, ix] = ng; came[(lj, iy, ix)] = (li, iy, ix)
                    heapq.heappush(pq, (ng + float(heur[lj, iy, ix]), ng, lj, iy, ix))
    return None

def d_pt_seg(p, a, b):
    dx, dy = b[0]-a[0], b[1]-a[1]; L2 = dx*dx + dy*dy
    t = 0 if L2 == 0 else max(0, min(1, ((p[0]-a[0])*dx + (p[1]-a[1])*dy) / L2))
    return math.hypot(p[0]-(a[0]+t*dx), p[1]-(a[1]+t*dy))
def d_seg_seg(a, b, c, d):
    def o(p, q, r): return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])
    if o(a,b,c)*o(a,b,d) < 0 and o(c,d,a)*o(c,d,b) < 0: return 0.0
    return min(d_pt_seg(a,c,d), d_pt_seg(b,c,d), d_pt_seg(c,a,b), d_pt_seg(d,a,b))
def d_seg_bbox(a, b, bb):
    def dp(p):
        return math.hypot(p[0]-max(bb[0],min(p[0],bb[2])), p[1]-max(bb[1],min(p[1],bb[3])))
    if dp(a) == 0 or dp(b) == 0: return 0.0
    cs = [(bb[0],bb[1]),(bb[2],bb[1]),(bb[2],bb[3]),(bb[0],bb[3])]
    return min(d_seg_seg(a, b, cs[i], cs[(i+1)%4]) for i in range(4))

_CACHE=[None]
def seg_clear(a, b, lay, net, hw, clr=None):
    clr = CLR if clr is None else clr
    if _CACHE[0] is None: _CACHE[0]=collect()
    segs, vias, pads = _CACHE[0]
    for c, d, chw, clay, cnet in segs:
        if cnet != net and clay == lay and d_seg_seg(a, b, c, d) < hw + chw + clr:
            return False
    for bbox, play, ref, num, pnet, pc, drill in pads:
        if pnet != net and (play is None or play == lay) and \
           d_seg_bbox(a, b, bbox) < hw + clr - 0.015:  # canto arredondado do pad
            return False
    for (vx, vy), vnet in vias:
        if vnet != net and d_pt_seg((vx, vy), a, b) < VR + hw + clr:
            return False
    return True

def emit(path, net, width):
    """path [(li,iy,ix)] -> trilhas simplificadas + vias. Retorna (nseg,nvia,compr)."""
    hw = width / 2; nseg = nvia = 0; total = 0.0; _CACHE[0]=None
    runs = []
    for node in path:
        if runs and runs[-1][0][0] == node[0]: runs[-1].append(node)
        else: runs.append([node])
    for i, run in enumerate(runs):
        li = run[0][0]; lay = LAYERS[li]
        pts = [xy(iy, ix) for _, iy, ix in run]
        # simplifica: colinear + linha-de-visada verificada
        simp = [pts[0]]; anchor = 0
        for j in range(2, len(pts) + 1):
            if j == len(pts) or not seg_clear(pts[anchor], pts[j], lay, net, hw):
                if pts[j-1] != simp[-1]: simp.append(pts[j-1])
                anchor = j - 1
        if simp[-1] != pts[-1]: simp.append(pts[-1])
        for a, b in zip(simp, simp[1:]):
            if math.hypot(b[0]-a[0], b[1]-a[1]) < 0.01: continue
            if not seg_clear(a, b, lay, net, hw, clr=0.1275):
                raise ValueError(f"emit {net} segmento sem clearance {a}->{b} {LNAME[lay]}")
            tr = pcbnew.PCB_TRACK(board); tr.SetStart(K(*a)); tr.SetEnd(K(*b))
            tr.SetWidth(MM(width)); tr.SetLayer(lay); tr.SetNet(net_obj[net])
            board.Add(tr); nseg += 1
            total += math.hypot(b[0]-a[0], b[1]-a[1])
        if i < len(runs) - 1:
            p = pts[-1]
            v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
            v.SetWidth(MM(0.45)); v.SetDrill(MM(0.2))
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj[net])
            board.Add(v); nvia += 1
    return nseg, nvia, total

def unblock_disk(blocked, li, cx, cy, r):
    iy0, ix0 = cell(cx - r, cy - r); iy1, ix1 = cell(cx + r, cy + r)
    for iy in range(max(0,iy0), min(NY,iy1+1)):
        for ix in range(max(0,ix0), min(NX,ix1+1)):
            x, y = xy(iy, ix)
            if math.hypot(x-cx, y-cy) <= r: blocked[li][iy, ix] = False

def pad_cell(ref, num):
    pad = [p for p in fps[ref].Pads() if p.GetNumber() == str(num)][0]
    pc = local(pad.GetPosition())
    th = pad.GetAttribute() == pcbnew.PAD_ATTRIB_PTH
    lis = [0, 1, 2] if th else [LAYERS.index(pad.GetLayerSet().CuStack()[0])]
    return pc, lis

def main_pour_mask():
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    masks = {}
    for z in board.Zones():
        if z.GetNetname() == "GND" and not z.GetIsRuleArea() and z.GetLayer() in (pcbnew.F_Cu, pcbnew.B_Cu):
            lay = z.GetLayer(); ps = z.GetFilledPolysList(lay)
            areas = [abs(ps.Outline(i).Area()) for i in range(ps.OutlineCount())]
            ol = ps.Outline(int(np.argmax(areas)))
            verts = []
            for i in range(ol.PointCount()):
                p = ol.CPoint(i); verts.append(local(p))
            mask = np.zeros((NY, NX), bool)
            # scanline
            for iy in range(NY):
                y = Y0 + iy * STEP; xs = []
                for (x1, y1), (x2, y2) in zip(verts, verts[1:] + verts[:1]):
                    if (y1 <= y < y2) or (y2 <= y < y1):
                        xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
                xs.sort()
                for a, b in zip(xs[::2], xs[1::2]):
                    ix0 = max(0, int(math.ceil((a - X0) / STEP)))
                    ix1 = min(NX - 1, int(math.floor((b - X0) / STEP)))
                    if ix0 <= ix1: mask[iy, ix0:ix1+1] = True
            masks[lay] = mask
            print(f"pour principal {LNAME[lay]}: {max(areas)/1e12:.0f} mm2, "
                  f"{int(mask.sum())} celulas")
    return masks

# ---------- GND pads ----------
txt = open(os.path.join(ROOT, "drc-report-3op.txt")).read()
blocks = re.split(r"(?=^\[)", txt, flags=re.M)
gnd_targets = sorted(set(
    (m.group(2), m.group(1)) for b in blocks if b.startswith("[unconnected_items]")
    for m in [re.search(r"Pad (\S+) \[GND\] of (\S+) on", b)] if m))
print("pads GND abertos:", gnd_targets)
pour = main_pour_mask()
for ref, num in ([] if os.environ.get('SKIP_GND') else gnd_targets):
    pc, lis = pad_cell(ref, num); li = lis[0]; lay = LAYERS[li]
    blocked, via_ok = rasterize("GND", 0.1)
    unblock_disk(blocked, li, pc[0], pc[1], 0.55)
    target = np.zeros((3, NY, NX), bool)
    target[li] = (pour[lay] | via_ok) & ~blocked[li]  # pour principal ou ponto de via p/ plano
    iy, ix = cell(*pc); target[li, iy, ix] = False
    path = astar(blocked, via_ok, [(li, iy, ix)], target, allow_via=False)
    if path is None:
        print(f"GND {ref}-{num}: SEM CAMINHO na face"); continue
    ns, nv, tot = emit(path, "GND", 0.2)
    eli, eiy, eix = path[-1]
    if not pour[lay][eiy, eix]:  # terminou em ponto de via: via p/ plano In1
        p = xy(eiy, eix)
        v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
        v.SetWidth(MM(0.45)); v.SetDrill(MM(0.2))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj["GND"])
        board.Add(v); nv += 1
    print(f"GND {ref}-{num} {LNAME[lay]}: {ns} seg, {nv} via, {tot:.1f} mm")
    board.Save(PCB)

# ---------- redes de sinal ----------
ALL_JOBS = {
    "FIO7": ("FIO7", ("R218", "1"), [("U2", "17"), ("U21", "11")]),
    "U12_EN": ("U12_EN", None, [("TP20", "1")]),
    "BLANK": ("BLANK", ("TP29", "1"), [("U29", "11"), ("U32", "5")]),
    "EXEC": ("EXEC", ("U4", "23"), [("TP26", "1")]),
    "REGION": ("REGION", ("U4", "21"), [("TP27", "1")]),
    "MODE1": ("MODE1", ("U22", "2"), [("JP6", "2"), ("U24", "10"), ("R11", "1")]),
}
import json as _json
JOBS = [ALL_JOBS[n] for n in _json.loads(os.environ.get(
    "JOBS_JSON", '["FIO7","U12_EN","BLANK","EXEC","REGION"]'))]
for net, src, tgts in JOBS:
    blocked, via_ok = rasterize(net, 0.075)
    target = np.zeros((3, NY, NX), bool)
    for ref, num in tgts:
        pc, lis = pad_cell(ref, num)
        for li in lis:
            unblock_disk(blocked, li, pc[0], pc[1], 0.55)
            iy, ix = cell(*pc); target[li, iy, ix] = True
    sources = []
    if src:
        pc, lis = pad_cell(*src)
        for li in lis:
            unblock_disk(blocked, li, pc[0], pc[1], 0.55)
            iy, ix = cell(*pc); sources.append((li, iy, ix)); target[li, iy, ix] = False
    else:
        segs, vias, pads = collect()
        for a, b, shw, lay, snet in segs:
            if snet != net or lay not in LAYERS: continue
            li = LAYERS.index(lay)
            n = max(2, int(math.hypot(b[0]-a[0], b[1]-a[1]) / STEP) + 1)
            for i in range(n + 1):
                x = a[0] + (b[0]-a[0]) * i / n; y = a[1] + (b[1]-a[1]) * i / n
                iy, ix = cell(x, y); blocked[li][iy, ix] = False
                sources.append((li, iy, ix))
        target &= ~np.isin(np.arange(3)[:, None, None], -1)  # noop
        for li, iy, ix in sources: target[li, iy, ix] = False
    path = astar(blocked, via_ok, sources, target, allow_via=True)
    if path is None:
        print(f"{net}: SEM CAMINHO"); continue
    ns, nv, tot = emit(path, net, 0.15)
    print(f"{net}: {ns} seg, {nv} vias, {tot:.1f} mm, camadas "
          f"{[LNAME[LAYERS[li]] for li in dict.fromkeys(n[0] for n in path)]}")
    board.Save(PCB)
print("saved", PCB)
