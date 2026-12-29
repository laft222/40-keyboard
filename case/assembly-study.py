"""B-Rep fit study. Inputs are KiCad STEP exports and a PG1353 reference STEP."""
import csv
import json
import math
import re
import sys
from pathlib import Path

import cadquery as cq

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]).resolve()
SCAD = (ROOT / "case/review.scad").read_text()


def shape(name):
    return cq.importers.importStep(str(OUT / (name + ".step"))).val()


def field(name):
    return float(re.search(rf"^{name} = ([\d.]+);", SCAD, re.M)[1])


def box(x, y, z, w, h, d):
    return cq.Workplane("XY").box(w, h, d).translate((x, y, z)).val()


def common(a, b):
    return sum(abs(s.Volume()) for s in a.intersect(b).Solids())


def export(mesh, name):
    cq.exporters.export(mesh, str(OUT / (name + ".stl")), tolerance=0.065, angularTolerance=0.12)


def position_board(name, bottom, origin):
    # KiCad exports +X/right and -Y/front. Mirror about XZ, move the CSV origin
    # back to zero, and center the STEP substrate in its nominal 1.6 mm stack.
    geom = shape(name).mirror("XZ")
    margin = (1.6-geom.BoundingBox().zlen)/2
    return geom.translate((-origin, -origin, bottom+margin))


def check_centers():
    rows = list(csv.DictReader((ROOT / "switch-centers.csv").open()))
    plate_text = (ROOT / "plate-fit-study.kicad_pcb").read_text()
    arcs = re.findall(r'\(gr_arc \(start ([.0-9]+) ([.0-9]+)\)', plate_text)
    pcb_text = (ROOT / "hybrid-common-draft.kicad_pcb").read_text()
    placements = re.findall(
        r'\(footprint "Keyboard40:ChocV2_or_MX5_Hotswap" \(layer "F.Cu"\) \(uuid "[^"]+"\) \(at ([\d.]+) ([\d.]+) ([-\d.]+)\)',
        pcb_text,
    )
    errs = []
    assert len(rows) == len(placements) == 44 and len(arcs) >= 4*len(rows)
    for i, row in enumerate(rows):
        expected = (float(row["x_mm"]), float(row["y_mm"]))
        center = tuple((float(j)+float(k))/2-30 for j,k in zip(arcs[4*i], arcs[4*i+2]))
        pcb_center = tuple(float(j)-30 for j in placements[i][:2])
        errs.extend((math.dist(center, expected), math.dist(pcb_center, expected), math.dist(center, pcb_center)))
    return rows, [float(point[2]) for point in placements], max(errs)


def main():
    rows, pcb_angles, center_error = check_centers()
    underside = field("pcb_under")
    pcb_top = underside+field("pcb_thickness")
    # Reference offset from the PG1353 footprint; the housing base approaches PCB top.
    switch_z = pcb_top+2.6
    # The model expands to its 15 mm flange at local Z ≈ -0.4 mm.
    plate_top = switch_z-0.45
    pcb = position_board("pcb", underside, 30)
    plate = position_board("plate", plate_top-1.6, 30)
    pg = shape("switch").rotate((0,0,0), (1,0,0), 90)
    assembled = pg.rotate((0,0,0), (0,0,1), 90)
    # SW1 is representative: all 44 footprints are identically oriented, and
    # the surrounding board edge and adjacent drills lie outside its body.
    x, y = float(rows[0]["x_mm"]), float(rows[0]["y_mm"])
    crop = box(x, y, switch_z, 17, 17, 18)
    pcb_local, plate_local = pcb.intersect(crop), plate.intersect(crop)
    pcb_volumes = {}
    for heading in (0,90,180,270):
        trial = pg.rotate((0,0,0),(0,0,1),heading).translate((x,y,switch_z))
        pcb_volumes[heading] = round(common(trial, pcb_local), 4)
    best_switch = assembled.translate((x,y,switch_z))
    pcb_fit_volume = pcb_volumes[90]
    plate_fit_volume = round(common(best_switch, plate_local), 4)
    wide_volumes = {}
    for key, angle in zip(rows, pcb_angles):
        if not angle:
            continue
        sx, sy = float(key["x_mm"]), float(key["y_mm"])
        trial = assembled.rotate((0,0,0),(0,0,1),-angle).translate((sx,sy,switch_z))
        window = box(sx,sy,switch_z,17,17,18)
        wide_volumes[key["ref"]] = {
            "switch_heading_degrees": 90-angle,
            "pcb_overlap_mm3": round(common(trial, pcb.intersect(window)), 4),
            "plate_overlap_mm3": round(common(trial, plate.intersect(window)), 4),
        }
    # A conservative rectangular interior with its rounded corners excluded.
    gap = field("fit")
    low = re.search(r"^pcb_min = \[([^]]+)\];", SCAD, re.M)[1]
    high = re.search(r"^pcb_max = \[([^]]+)\];", SCAD, re.M)[1]
    xmin, ymin = map(float, low.split(","))
    xmax, ymax = map(float, high.split(","))
    inner = (xmin-gap+1, ymin-gap+1, xmax+gap-1, ymax+gap-1)
    bb = assembled.BoundingBox()
    gaps = []
    for row in rows:
        kx, ky = float(row["x_mm"]), float(row["y_mm"])
        gaps.extend((kx+bb.xmin-inner[0], ky+bb.ymin-inner[1],
                     inner[2]-kx-bb.xmax, inner[3]-ky-bb.ymax))
    result = {
        "center_count": len(rows),
        "max_xy_axis_error_mm": round(center_error, 5),
        "representative": "SW1",
        "pcb_overlap_mm3_by_heading": pcb_volumes,
        "pcb_overlap_mm3_at_display_heading": pcb_fit_volume,
        "plate_overlap_mm3_at_display_heading": plate_fit_volume,
        "choc_sample_contact_model_xy_mm_at_90": [[0,5.9],[5,3.8],[-5,-5.15]],
        "choc_current_board_hole_xy_mm": [[0,5.9],[5,3.8],[-5,-5.15]],
        "min_switch_to_conservative_inner_wall_mm": round(min(gaps), 4),
        "pcb_substrate_z_mm": [round(pcb.BoundingBox().zmin, 4), round(pcb.BoundingBox().zmax, 4)],
        "plate_substrate_z_mm": [round(plate.BoundingBox().zmin, 4), round(plate.BoundingBox().zmax, 4)],
        "switch_origin_z_mm": round(switch_z, 4),
        "wide_switch_checks": wide_volumes,
    }
    (OUT / "results.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result, indent=2), flush=True)
    export(pcb, "pcb-positioned")
    export(plate, "plate-positioned")
    export(assembled, "switch-oriented")


if __name__ == "__main__":
    main()
