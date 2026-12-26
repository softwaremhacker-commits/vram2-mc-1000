#!/usr/bin/env python3
"""Remove segmentos/vias dangling um a um (DRC), rollback se
unconnected aumentar."""
import math, os, re, shutil, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")
sys.path.insert(0, os.path.expanduser("~/.cache/pl48-tools/prep/tools"))
from sexpr import parse, dump, child, is_str

def check():
    subprocess.run([sys.executable, "check_3op.py"], cwd=ROOT,
                   capture_output=True, text=True)
    txt = open(os.path.join(ROOT, "drc-report-3op.txt")).read()
    counts = {}
    for m in re.finditer(r"^\[([a-z_]+)\]", txt, re.M):
        counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    return counts, txt

for trial in range(12):
    counts, txt = check()
    print("counts", counts, flush=True)
    blocks = re.split(r"(?=^\[)", txt, flags=re.M)
    dang = [b for b in blocks if b.startswith("[track_dangling]")
            or b.startswith("[via_dangling]")]
    if not dang: break
    b = dang[0]
    m = re.search(r"@\(([-\d.]+) mm, ([-\d.]+) mm\): (Track|Via) \[([^\]]+)\] on ([A-Za-z0-9.]+)", b)
    if not m:
        print("parse falhou", b[:200]); break
    kx, ky, kind, net, lay = float(m.group(1)), float(m.group(2)), m.group(3), m.group(4), m.group(5)
    print("dangling", kind, net, lay, kx, ky, flush=True)
    shutil.copy(PCB, PCB + ".bak")
    root = parse(open(PCB).read())
    nets = {(n[2][1] if is_str(n[2]) else n[2]): int(n[1]) for n in root[1:]
            if isinstance(n, list) and n and n[0] == 'net'}
    out = [root[0]]; rem = 0
    for n in root[1:]:
        drop = False
        if kind == "Via" and isinstance(n, list) and n and n[0] == 'via' and \
           int(child(n, 'net')[1]) == nets[net]:
            at = child(n, 'at')
            if math.hypot(float(at[1])-kx, float(at[2])-ky) < 0.01:
                drop = True
        if kind == "Track" and isinstance(n, list) and n and n[0] == 'segment' and \
           int(child(n, 'net')[1]) == nets[net]:
            s, e = child(n, 'start'), child(n, 'end')
            a = (float(s[1]), float(s[2])); bb = (float(e[1]), float(e[2]))
            lay2 = child(n, 'layer')[1]; lay2 = lay2[1] if is_str(lay2) else lay2
            # ponto DRC = um extremo ou centro do segmento
            mid = ((a[0]+bb[0])/2, (a[1]+bb[1])/2)
            if lay2 == lay and rem == 0 and min(
                    math.hypot(a[0]-kx, a[1]-ky), math.hypot(bb[0]-kx, bb[1]-ky),
                    math.hypot(mid[0]-kx, mid[1]-ky)) < 0.01:
                drop = True
        if drop: rem += 1
        else: out.append(n)
    print("removidos", rem, flush=True)
    if rem != 1:
        shutil.copy(PCB + ".bak", PCB); break
    open(PCB, "w").write(dump(out) + "\n")
    counts2, _ = check()
    print("depois", counts2, flush=True)
    if counts2.get("unconnected_items", 0) > counts.get("unconnected_items", 0):
        print("rollback: unconnected aumentou")
        shutil.copy(PCB + ".bak", PCB); break
