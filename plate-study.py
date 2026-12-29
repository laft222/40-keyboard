"""Generate the 44-opening FR-4 fit study from the PCB switch-center table."""
import argparse
import csv
from pathlib import Path

from plate_geometry import RADIUS, point, round_opening, uid

ROOT = Path(__file__).resolve().parent
OUTLINE = (-1.0, -1.0, 229.60, 77.20)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--switch", choices=("choc-v2", "mx5"), default="choc-v2")
    variant = parser.parse_args().switch
    mx = variant == "mx5"
    opening = 14.00 if mx else 14.10
    plate_file = "plate-mx-fit-study" if mx else "plate-fit-study"
    preview_file = "plate-mx-preview" if mx else "plate-preview"
    with (ROOT / "switch-centers.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    plate = [
        '(kicad_pcb (version 20241229) (generator "keyboard40_plate") (general (thickness 1.6)) (paper "A3")',
        '(layers (0 "F.Cu" signal) (31 "B.Cu" signal) (41 "Cmts.User" user "User.Comments") (44 "Edge.Cuts" user))',
        '(setup (pad_to_mask_clearance 0))',
        f'(gr_rect (start {point(OUTLINE[:2])}) (end {point(OUTLINE[2:])}) (stroke (width 0.05) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid("outline")}"))',
    ]
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="470" viewBox="-8 -14 245 99" role="img" aria-label="44-key FR-4 plate fit study">',
           '<rect x="-8" y="-14" width="245" height="99" fill="#122129"/>',
           '<g font-family="DejaVu Sans,sans-serif">',
           '<text x="-1" y="-7" fill="#edf6f6" font-size="5">FR-4 switch plate / fit study</text>',
           '<rect x="-1" y="-1" width="230.6" height="78.2" fill="#2b6251" stroke="#9ac9a9" stroke-width=".25"/>']
    if mx:
        svg[3] = svg[3].replace("FR-4 switch plate", "5-pin MX FR-4 switch plate")
    centers = []
    stabilizer_edges = []
    for row in rows:
        x, y = float(row["x_mm"]), float(row["y_mm"])
        centers.append((x, y))
        plate.extend(round_opening(row["ref"], x, y, opening))
        svg.append(f'<rect x="{x-opening/2}" y="{y-opening/2}" width="{opening}" height="{opening}" rx="{RADIUS}" fill="#122129" stroke="#a8cbbc" stroke-width=".2"/>')
        svg.append(f'<text x="{x}" y="{y+1}" fill="#edf6f6" font-size="2.7" text-anchor="middle">{row["key"]}</text>')
        if row["key"] in {"Space", "Fn1"} and not mx:
            for side in (-1, 1):
                sx = x + side * 11.9
                name = f"{row['ref']}-stab-{side}"
                # 180° orientation of the OEM screw-in relief keeps the wire
                # opening inboard of the front plate edge.
                stabilizer_edges.extend(round_opening(name, sx, y+2.725, 6, 12.95, 0.6))
                sy = y-9.9
                stabilizer_edges.append(
                    f'(gr_circle (center {point((sx,sy))}) (end {point((sx+1.6,sy))}) '
                    f'(stroke (width 0.05) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid(name+"-screw")}"))'
                )
                svg.append(f'<rect x="{sx-3}" y="{y-3.75}" width="6" height="12.95" rx=".6" fill="#122129" stroke="#ffdb88" stroke-width=".2"/>')
                svg.append(f'<circle cx="{sx}" cy="{sy}" r="1.6" fill="#122129" stroke="#ffdb88" stroke-width=".2"/>')
    plate.extend(stabilizer_edges)
    assert len(centers) == len(set(centers)) == 44
    for i, (x, y) in enumerate(centers):
        assert OUTLINE[0] < x-opening/2 < x+opening/2 < OUTLINE[2]
        assert OUTLINE[1] < y-opening/2 < y+opening/2 < OUTLINE[3]
        assert all(abs(x-a) >= opening or abs(y-b) >= opening for a, b in centers[:i])
    svg += ['<text x="-1" y="83" fill="#ffdb88" font-size="2.8">Fit study. Verify switch and stabilizer clearances with the selected parts before fabrication.</text>', '</g></svg>']
    (ROOT / (preview_file + ".svg")).write_text("\n".join(svg) + "\n", encoding="utf-8")
    (ROOT / (plate_file + ".kicad_pcb")).write_text("\n".join(plate) + "\n)\n", encoding="utf-8")


if __name__ == "__main__":
    main()
