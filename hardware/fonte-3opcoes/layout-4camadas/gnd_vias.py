#!/usr/bin/env python3
"""GND deterministico 4 camadas: remove pours GND F/B (fica so o
plano In1.Cu), vias/trilhas GND de costura/reparo (mantem passagem
J2 GND 0,5 mm) e liga CADA pad GND SMD ao plano com trilha curta
na face + via through 0,45x0,20 no ponto viavel mais proximo
(A* grade 0,1 mm). Sem pour externo nao ha ilhas GND.
Uso: source env.sh && python3 gnd_vias.py && python3 check_3op.py"""
import math, os, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")

# --- fase 1: remocao via sexpr ---
sys.path.insert(0, os.path.expanduser("~/.cache/pl48-tools/prep/tools"))
from sexpr import parse, dump, child, is_str
root = parse(open(PCB).read())
nets = {(n[2][1] if is_str(n[2]) else n[2]): int(n[1]) for n in root[1:]
        if isinstance(n, list) and n and n[0] == 'net'}
gnd_id = nets["GND"]
out = [root[0]]; rem = {"zone": 0, "via": 0, "segment": 0}
for n in root[1:]:
    drop = False
    if isinstance(n, list) and n and n[0] == 'zone':
        nn = child(n, 'net_name'); lay = child(n, 'layer')
        if nn and is_str(nn[1]) and nn[1][1] == "GND" and lay and \
           is_str(lay[1]) and lay[1][1] in ("F.Cu", "B.Cu"):
            drop = True; rem["zone"] += 1
    elif isinstance(n, list) and n and n[0] == 'via' and \
            int(child(n, 'net')[1]) == gnd_id:
        drop = True; rem["via"] += 1
    elif isinstance(n, list) and n and n[0] == 'segment' and \
            int(child(n, 'net')[1]) == gnd_id and \
            abs(float(child(n, 'width')[1]) - 0.5) > 1e-9:
        drop = True; rem["segment"] += 1
    if not drop: out.append(n)
print("removidos:", rem)
open(PCB, "w").write(dump(out) + "\n")

# --- fase 2: A* pad->via (infra do repair_astar) ---
os.environ.setdefault("STEP_MM", "0.1"); os.environ.setdefault("CLR", "0.135")
src = open(os.path.join(ROOT, "repair_astar.py")).read().split("# ---------- GND pads")[0]
exec(src)

smd = []
for ref, fp in fps.items():
    for pad in fp.Pads():
        if pad.GetNetname() == "GND" and \
           pad.GetAttribute() != pcbnew.PAD_ATTRIB_PTH:
            smd.append((ref, pad.GetNumber()))
print("pads GND SMD:", len(smd))

def run_pass(todo, width):
    blocked, via_ok = rasterize("GND", width / 2)
    failed = []
    for ref, num in todo:
        pc, lis = pad_cell(ref, num); li = lis[0]; lay = LAYERS[li]
        saved = blocked[li].copy()
        unblock_disk(blocked, li, pc[0], pc[1], 0.55)
        target = np.zeros((3, NY, NX), bool)
        target[li] = via_ok & ~blocked[li]
        iy0, ix0 = cell(pc[0] - 0.4, pc[1] - 0.4)
        iy1, ix1 = cell(pc[0] + 0.4, pc[1] + 0.4)
        target[li, max(0,iy0):iy1+1, max(0,ix0):ix1+1] = False
        iy, ix = cell(*pc)
        path = astar(blocked, via_ok, [(li, iy, ix)], target, allow_via=False)
        blocked[li] = saved
        if path is None:
            failed.append((ref, num)); continue
        ns, nv, tot = emit(path, "GND", width)
        p = xy(path[-1][1], path[-1][2])
        v = pcbnew.PCB_VIA(board); v.SetPosition(K(*p))
        v.SetWidth(MM(0.45)); v.SetDrill(MM(0.2))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); v.SetNet(net_obj["GND"])
        board.Add(v)
        # via nova bloqueia via_ok num raio de 0,65
        jy0, jx0 = cell(p[0] - 0.65, p[1] - 0.65)
        jy1, jx1 = cell(p[0] + 0.65, p[1] + 0.65)
        for jy in range(max(0, jy0), min(NY, jy1 + 1)):
            for jx in range(max(0, jx0), min(NX, jx1 + 1)):
                x, y = xy(jy, jx)
                if math.hypot(x - p[0], y - p[1]) < 0.65:
                    via_ok[jy, jx] = False
    board.Save(PCB)
    return failed

failed = run_pass(smd, 0.2)
print(f"passada 0,20 mm: {len(smd)-len(failed)}/{len(smd)}; falhas {failed}")
if failed:
    f2 = run_pass(failed, 0.15)
    print(f"passada 0,15 mm: {len(failed)-len(f2)}/{len(failed)}; falhas {f2}")
print("saved", PCB)
