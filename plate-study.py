"""Generate the 44-opening FR-4 fit study from the PCB switch-center table."""
import csv
import math
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent
OPENING = 14.10
RADIUS = 0.60
OFFSET = 30.0
OUTLINE = (-1.0, -1.0, 229.60, 77.20)


def uid(name):
    return uuid5(NAMESPACE_URL, "keyboard40/plate-study/" + name)


def point(xy):
    return " ".join(f"{value + OFFSET:.5f}" for value in xy)


def round_opening(ref, x, y):
    d = OPENING / 2
    r = RADIUS
    k = r / math.sqrt(2)
    corners = [
        ((x+d-r,y-d), (x+d-r+k,y-d+r-k), (x+d,y-d+r)),
        ((x+d,y+d-r), (x+d-r+k,y+d-r+k), (x+d-r,y+d)),
        ((x-d+r,y+d), (x-d+r-k,y+d-r+k), (x-d,y+d-r)),
        ((x-d,y-d+r), (x-d+r-k,y-d+r-k), (x-d+r,y-d)),
    ]
    for i, (start, mid, end) in enumerate(corners):
        yield f'(gr_arc (start {point(start)}) (mid {point(mid)}) (end {point(end)}) (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{uid(ref + f"-arc{i}")}"))'
        yield f'(gr_line (start {point(end)}) (end {point(corners[(i+1)%4][0])}) (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{uid(ref + f"-line{i}")}"))'


def main():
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
    centers = []
    for row in rows:
        x, y = float(row["x_mm"]), float(row["y_mm"])
        centers.append((x, y))
        plate.extend(round_opening(row["ref"], x, y))
        svg.append(f'<rect x="{x-OPENING/2}" y="{y-OPENING/2}" width="{OPENING}" height="{OPENING}" rx="{RADIUS}" fill="#122129" stroke="#a8cbbc" stroke-width=".2"/>')
        svg.append(f'<text x="{x}" y="{y+1}" fill="#edf6f6" font-size="2.7" text-anchor="middle">{row["key"]}</text>')
        if row["key"] in {"Space", "Fn1"}:
            for side in (-1, 1):
                sx = x + side * 12.0
                svg.append(f'<circle cx="{sx}" cy="{y}" r="2" fill="none" stroke="#ffdb88" stroke-width=".4" stroke-dasharray=".7,.5"/>')
            plate.append(f'(gr_text "2u stab clearance pending" (at {point((x,y-8.5))} 0) (layer "Cmts.User") (uuid "{uid(row["ref"]+"stab")}")(effects (font (size 0.9 0.9) (thickness 0.14))))')
    assert len(centers) == len(set(centers)) == 44
    for i, (x, y) in enumerate(centers):
        assert OUTLINE[0] < x-OPENING/2 < x+OPENING/2 < OUTLINE[2]
        assert OUTLINE[1] < y-OPENING/2 < y+OPENING/2 < OUTLINE[3]
        assert all(abs(x-a) >= OPENING or abs(y-b) >= OPENING for a, b in centers[:i])
    svg += ['<text x="-1" y="83" fill="#ffdb88" font-size="2.8">Dashed markers: stabilizer clearance pending. Do not fabricate from this study.</text>', '</g></svg>']
    (ROOT / "plate-preview.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")
    (ROOT / "plate-fit-study.kicad_pcb").write_text("\n".join(plate) + "\n)\n", encoding="utf-8")


if __name__ == "__main__":
    main()
