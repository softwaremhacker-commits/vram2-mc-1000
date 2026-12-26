# route_net2: re-rota entre componentes da rede (nao so extremos)
import math
def route_net2(net, a, b, lay, width):
    segs, vias, pads = collect()
    items = []  # (tipo, dados, layer)
    for s in segs:
        if s[4] == net: items.append(("seg", s, s[3]))
    for v in vias:
        if v[1] == net: items.append(("via", v, None))
    for p in pads:
        if p[4] == net: items.append(("pad", p, p[1]))
    def touch(i, j):
        ti, di, li = items[i]; tj, dj, lj = items[j]
        def pts(t, d):
            if t == "seg": return [d[0], d[1]]
            if t == "via": return [d[0]]
            return [d[5]]
        if ti == "via" or tj == "via":
            return any(math.hypot(p[0]-q[0], p[1]-q[1]) < 0.3
                       for p in pts(ti, di) for q in pts(tj, dj))
        if li is not None and lj is not None and li != lj:
            return False
        return any(math.hypot(p[0]-q[0], p[1]-q[1]) < 0.3
                   for p in pts(ti, di) for q in pts(tj, dj))
    adj = {i: [] for i in range(len(items))}
    for i in range(len(items)):
        for j in range(i+1, len(items)):
            if touch(i, j):
                adj[i].append(j); adj[j].append(i)
    def comp(pt):
        start = [i for i, (t, d, l) in enumerate(items)
                 if t == "seg" and (math.hypot(d[0][0]-pt[0], d[0][1]-pt[1]) < 0.3 or
                                    math.hypot(d[1][0]-pt[0], d[1][1]-pt[1]) < 0.3)]
        seen = set(start); stack = list(start)
        while stack:
            i = stack.pop()
            for j in adj[i]:
                if j not in seen:
                    seen.add(j); stack.append(j)
        return seen
    ca, cb = comp(a), comp(b)
    if ca & cb:
        print(f"  {net} ja conectado"); return True
    blocked, via_ok = rasterize(net, width/2)
    sources = []; target = np.zeros((3, NY, NX), bool)
    for comp_set, is_src in ((ca, True), (cb, False)):
        for i in comp_set:
            t, d, l = items[i]
            if t == "seg" and l in LAYERS:
                li = LAYERS.index(l); aa, bb = d[0], d[1]
                n = max(2, int(math.hypot(bb[0]-aa[0], bb[1]-aa[1]) / STEP) + 1)
                for k in range(n + 1):
                    x = aa[0] + (bb[0]-aa[0]) * k / n
                    y = aa[1] + (bb[1]-aa[1]) * k / n
                    iy, ix = cell(x, y); blocked[li][iy, ix] = False
                    if is_src: sources.append((li, iy, ix))
                    else: target[li, iy, ix] = True
            elif t == "via":
                iy, ix = cell(*d[0])
                for li in range(3):
                    blocked[li][iy, ix] = False
                    if is_src: sources.append((li, iy, ix))
                    else: target[li, iy, ix] = True
            elif t == "pad":
                lis = [0, 1, 2] if l is None else [LAYERS.index(l)]
                iy, ix = cell(*d[5])
                for li in lis:
                    blocked[li][iy, ix] = False
                    if is_src: sources.append((li, iy, ix))
                    else: target[li, iy, ix] = True
    for li, iy, ix in sources: target[li, iy, ix] = False
    path = astar(blocked, via_ok, sources, target, allow_via=True)
    if path is None:
        print(f"  {net} sem caminho (componentes)"); return False
    try:
        ns, nv, tot = emit(path, net, width)
    except ValueError as e:
        print("  ", e); return False
    board.Save(PCB)
    print(f"  re-rota {net} (componentes): {ns} seg {nv} via {tot:.1f} mm")
    return True
