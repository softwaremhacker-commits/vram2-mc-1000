#!/usr/bin/env python3
"""VRAM2 tres opcoes: BOM, pick-place. SO com DRC eletrico fechado.
BOM, pick-place, .kicad_pro, Gerbers+drill, SVG/PNG (via kicad-cli)."""
import sys as _s
if "--help" in _s.argv: print('finish_3op.py - BOM/pick-place/Gerbers; so com DRC fechado'); _s.exit(0)

import csv, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew
from common_3op import require_comps, load_module
COMPS = require_comps()
POPULACAO = load_module().POPULACAO
ROOT = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(ROOT, "vram2-3op.kicad_pcb")
board = pcbnew.LoadBoard(PCB)
fps = {fp.GetReference(): fp for fp in board.GetFootprints()}

def refkey(r):
    import re
    m = re.match(r"([A-Z]+)(\d+)", r)
    return (m.group(1), int(m.group(2))) if m else (r, 0)

# BOM agrupada, com DNP separado
from collections import defaultdict
groups = defaultdict(list)
for ref, c in COMPS.items():
    groups[(c["value"], fps[ref].GetFPIDAsString(), c["dnp"])].append(ref)
with open(os.path.join(ROOT, "bom-3op.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Value","Footprint","Qty","References","DNP","Description"])
    for (val, fp, dnp), refs in sorted(groups.items()):
        desc = COMPS[refs[0]]["desc"]
        w.writerow([val, fp, len(refs), " ".join(sorted(refs, key=refkey)),
                    "DNP" if dnp else "", desc])
print("bom-3op.csv ok")
# BOM por opcao (base/1/2/3) usando POPULACAO; DNP listado a parte
for op in ("B","1","2","3"):
    nome = {"B":"base","1":"opcao1","2":"opcao2","3":"opcao3"}[op]
    with open(os.path.join(ROOT, f"bom-{nome}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ref","Value","Footprint","Populado","Descricao"])
        for ref in sorted(COMPS, key=refkey):
            c = COMPS[ref]
            w.writerow([ref, c["value"], fps[ref].GetFPIDAsString(),
                        "SIM" if op in POPULACAO[ref] else "DNP", c["desc"]])
    print(f"bom-{nome}.csv ok")

# pick-place em coordenadas locais (origem J1 pino1, x leste, y norte)
with open(os.path.join(ROOT, "pick-place-3op.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["Ref","Value","Footprint","PosX_mm_local","PosY_mm_local",
                "Rot_kicad_deg","Layer","DNP"])
    for ref in sorted(COMPS, key=refkey):
        fp = fps[ref]; p = fp.GetPosition()
        w.writerow([ref, COMPS[ref]["value"], fp.GetFPIDAsString(),
                    f"{pcbnew.ToMM(p.x)-15:.3f}", f"{112-pcbnew.ToMM(p.y):.3f}",
                    f"{fp.GetOrientationDegrees():.1f}",
                    "bottom" if fp.GetLayer() == pcbnew.B_Cu else "top",
                    "DNP" if COMPS[ref]["dnp"] else ""])
print("pick-place-3op.csv ok")
for face, layer in (("top", pcbnew.F_Cu), ("bottom", pcbnew.B_Cu)):
    with open(os.path.join(ROOT, f"pick-place-{face}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Ref","Value","Footprint","PosX_mm_local","PosY_mm_local",
                    "Rot_kicad_deg","Layer","DNP"])
        for ref in sorted(COMPS, key=refkey):
            fp = fps[ref]
            if fp.GetLayer() != layer: continue
            p = fp.GetPosition()
            w.writerow([ref, COMPS[ref]["value"], fp.GetFPIDAsString(),
                        f"{pcbnew.ToMM(p.x)-15:.3f}", f"{112-pcbnew.ToMM(p.y):.3f}",
                        f"{fp.GetOrientationDegrees():.1f}", face,
                        "DNP" if COMPS[ref]["dnp"] else ""])
    print(f"pick-place-{face}.csv ok")

pro = {
  "board": {"design_settings": {"defaults": {}, "diff_pair_dimensions": [],
    "drc_exclusions": [], "meta": {"version": 2},
    "rule_severities": {}, "rules": {
      "max_error": 0.005, "min_clearance": 0.127, "min_connection": 0,
      "min_copper_edge_clearance": 0.3, "min_hole_clearance": 0.20,
      "min_hole_to_hole": 0.25, "min_microvia_diameter": 0.2,
      "min_microvia_drill": 0.1, "min_resolved_spokes": 2,
      "min_silk_clearance": 0.0, "min_text_height": 0.8,
      "min_text_thickness": 0.08, "min_through_hole_diameter": 0.15,
      "min_track_width": 0.15, "min_via_annular_width": 0.075,
      "min_via_diameter": 0.30, "solder_mask_to_copper_clearance": 0,
      "use_height_for_length_calcs": True},
    "teardrop_options": [], "teardrop_parameters": [],
    "track_widths": [0.15, 0.2, 0.25, 0.3, 0.5], "via_dimensions": [{"diameter": 0.45, "drill": 0.2}, {"diameter": 0.4, "drill": 0.2}, {"diameter": 0.35, "drill": 0.15}, {"diameter": 0.3, "drill": 0.15}]},
    "layer_presets": [], "viewports": []},
  "boards": [], "cvpcb": {"equivalence_files": []},
  "erc": {"erc_exclusions": [], "meta": {"version": 0}, "pin_map": [],
          "rule_severities": {}},
  "libraries": {"pinned_footprint_libs": [], "pinned_symbol_libs": []},
  "meta": {"filename": "vram2-3op.kicad_pro", "version": 1},
  "net_settings": {"classes": [
      {"bus_width": 12, "clearance": 0.127, "diff_pair_gap": 0.25,
       "diff_pair_via_gap": 0.25, "diff_pair_width": 0.25, "line_style": 0,
       "microvia_diameter": 0.3, "microvia_drill": 0.1, "name": "Default",
       "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647,
       "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": 0.15,
       "via_diameter": 0.45, "via_drill": 0.2, "wire_width": 6},
      {"bus_width": 12, "clearance": 0.127, "diff_pair_gap": 0.25,
       "diff_pair_via_gap": 0.25, "diff_pair_width": 0.25, "line_style": 0,
       "microvia_diameter": 0.3, "microvia_drill": 0.1, "name": "power",
       "pcb_color": "rgba(0, 0, 0, 0.000)", "priority": 1,
       "schematic_color": "rgba(0, 0, 0, 0.000)", "track_width": 0.3,  # +5V 0,30/0,127 (classe power do DSN)
       "via_diameter": 0.45, "via_drill": 0.2, "wire_width": 6}],
    "meta": {"version": 3},
    "net_colors": None,
    "netclass_assignments": None,
    "netclass_patterns": [{"netclass": "power", "pattern": "+5V"}]},
  "pcbnew": {"last_paths": {"gencad": "", "idf": "", "netlist": "", "plot": "",
             "pos_files": "", "specctra_dsn": "", "step": "", "svg": "", "vrml": ""},
             "page_layout_descr_file": ""},
  "schematic": {"annotate_start_num": 0, "drawing": {}, "legacy_lib_dir": "",
                "legacy_lib_list": [], "meta": {"version": 1},
                "net_format_name": "", "spice_current_sheet_as_root": False,
                "spice_external_command": "spice \"%I\""},
  "sheets": [["00000000-0000-0000-0000-000000000000", ""]],
  "text_variables": {}}
open(os.path.join(ROOT, "vram2-3op.kicad_pro"), "w").write(json.dumps(pro, indent=2))
print("vram2-3op.kicad_pro ok")

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    print(" ".join(cmd), "->", r.returncode)
    if r.returncode: print(r.stdout[-2000:], r.stderr[-2000:])
    return r.returncode

os.makedirs(os.path.join(ROOT, "gerbers"), exist_ok=True)
run(["kicad-cli","pcb","export","gerbers","-o","gerbers/",
     "-l","F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts", PCB])
run(["kicad-cli","pcb","export","drill","-o","gerbers/",
     "--format","excellon","--excellon-units","mm","--generate-map",
     "--map-format","svg", PCB])
run(["kicad-cli","pcb","export","svg","-o","vram2-3op-top.svg",
     "-l","F.Cu,F.SilkS,Edge.Cuts","--page-size-mode","2",
     PCB])
run(["kicad-cli","pcb","export","svg","-o","vram2-3op-bottom.svg",
     "-l","B.Cu,B.SilkS,Edge.Cuts","--page-size-mode","2",
     "--exclude-drawing-sheet","--mirror", PCB])
run(["kicad-cli","pcb","export","svg","-o","vram2-3op-in1-gnd.svg",
     "-l","In1.Cu,Edge.Cuts","--page-size-mode","2","--exclude-drawing-sheet",PCB])
run(["kicad-cli","pcb","export","svg","-o","vram2-3op-in2.svg",
     "-l","In2.Cu,Edge.Cuts","--page-size-mode","2","--exclude-drawing-sheet",PCB])
run(["kicad-cli","pcb","export","pdf","-o","vram2-3op.pdf",
     "-l","F.Cu,In1.Cu,In2.Cu,B.Cu,F.SilkS,Edge.Cuts",PCB])
# PNG a partir do SVG se houver conversor
for tool in ("rsvg-convert", "convert"):
    if subprocess.run(["which", tool], capture_output=True).returncode == 0:
        for side in ("top", "bottom"):
            args = (["-w","1600",f"vram2-3op-{side}.svg","-o",f"vram2-3op-{side}.png"]
                    if tool == "rsvg-convert" else
                    ["-density","150",f"vram2-3op-{side}.svg",f"vram2-3op-{side}.png"])
            run([tool] + args)
        break
else:
    print("sem conversor SVG->PNG (rsvg-convert/convert)")
print("gerbers:", sorted(os.listdir(os.path.join(ROOT, "gerbers"))))
