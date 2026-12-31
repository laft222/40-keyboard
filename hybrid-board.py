"""Generate the netlisted Choc V2 / 5-pin MX assembly-option PCB draft."""
import csv
import re
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from controller_interface import HARNESS
from plate_geometry import stabilizer_pcb

ROOT = Path(__file__).resolve().parent
# SideraKB hybrid pad geometry, in board coordinates, with separate back-side
# socket land pairs. Choc coordinates are mirrored relative to the previous
# draft to match actual pin locations when viewed from the component side.
# The switch contact pair has no electrical polarity.
SOCKET_LANDS = (
    ("CHOC", 1, -3.70, 5.90, 2.60, 2.60),
    ("CHOC", 2, 8.70, 3.80, 2.60, 2.60),
    ("MX", 1, 7.30, -5.08, 2.50, 2.55),
    ("MX", 2, -7.56, -2.54, 2.50, 2.55),
)
ROUND_HOLES = (
    (0, 0, 5), (5, 3.8, 3), (0, 5.9, 3),
    (-3.81, -2.54, 3), (2.54, -5.08, 3),
    (-5, -5.15, 1.4),
)
GUIDE_SLOTS = ((-5.29, 0), (5.29, 0))


def uid(*parts):
    return uuid5(NAMESPACE_URL, "keyboard40/hybrid/" + "/".join(map(str, parts)))


def reference(ref, x, y, value, angle=0):
    return (
        f'(footprint "Keyboard40:{value}" (layer "F.Cu") (uuid "{uid(ref)}") (at {x:.4f} {y:.4f} {angle}) '
        f'(property "Reference" "{ref}" (at 0 -2) (layer "F.Fab") (uuid "{uid(ref, "ref")}") '
        '(effects (font (size 1 1) (thickness 0.15)))) '
        f'(property "Value" "{value}" (at 0 2) (layer "F.Fab") (hide yes) (uuid "{uid(ref, "val")}") '
        '(effects (font (size 1 1) (thickness 0.15)))) (attr smd)'
    )


def pad(ref, tag, pin, x, y, w, h, side, net):
    return (
        f'(pad "{pin}" smd roundrect (at {x} {y}) (size {w} {h}) '
        f'(layers "{side}.Cu" "{side}.Mask") (roundrect_rratio 0.2) '
        f'(net {net[0]} "{net[1]}") (uuid "{uid(ref, tag, pin)}"))'
    )


def switch(ref, x, y, row_net, link_net, angle=0):
    footprint = "ChocV2_or_MX5_Hotswap_2u" if angle else "ChocV2_or_MX5_Hotswap"
    parts = [reference(ref, x, y, footprint, angle)]
    for i, (dx, dy, diameter) in enumerate(ROUND_HOLES):
        parts.append(f'(pad "" np_thru_hole circle (at {dx} {dy}) (size {diameter} {diameter}) '
                     f'(drill {diameter}) (layers "*.Cu" "*.Mask") (uuid "{uid(ref, "hole", i)}"))')
    for i, (dx, dy) in enumerate(GUIDE_SLOTS):
        # The reference overlays two circular openings on each side. One
        # oblong opening preserves their envelope without intersecting drills.
        parts.append(f'(pad "" np_thru_hole oval (at {dx} {dy}) (size 2.13 1.71) '
                     f'(drill oval 2.13 1.71) (layers "*.Cu" "*.Mask") (uuid "{uid(ref, "slot", i)}"))')
    for option, pin, dx, dy, w, h in SOCKET_LANDS:
        parts.append(pad(ref, option, pin, dx, dy, w, h, "B", row_net if pin == 1 else link_net))
    silk = (("CHOC", 0, 8.55), ("MX", 0, -7.1)) if not angle else (
        ("CHOC", -8.2, 6), ("MX", -8.2, -6)
    )
    for option, lx, ly in silk:
        parts.append(f'(fp_text user "{option}" (at {lx} {ly}) (layer "B.SilkS") '
                     f'(uuid "{uid(ref, option, "label")}") '
                     '(effects (font (size 0.85 0.85) (thickness 0.12)) (justify mirror)))')
    return "\n".join(parts) + ")"


def main():
    keys = list(csv.DictReader((ROOT / "switch-centers.csv").open(encoding="utf-8")))
    nets = {name: (i, name) for i, name in enumerate(
        list(HARNESS) + [
            f"Net-(D{i}-A)" for i in range(1, len(keys) + 1)], 1
    )}
    source = (ROOT / "board-placement-study.kicad_pcb").read_text(encoding="utf-8").rstrip()
    header, drawing = source[:-1].split("\n(gr_rect", 1)
    header = header.replace('(paper "A4")', '(paper "A3")').replace(
        '(44 "Edge.Cuts" user)',
        '(36 "B.SilkS" user "b.silkscreen") (37 "F.SilkS" user "f.silkscreen") '
        '(38 "B.Mask" user) (39 "F.Mask" user) (49 "F.Fab" user) (44 "Edge.Cuts" user)'
    )
    output = [header]
    output.extend(f'(net {number} "{name}")' for number, name in nets.values())
    # Placement guides use a 20 mm canvas offset; the hybrid board uses 30.
    output.append(re.sub(
        r'\((start|end|mid|center|at) (-?[\d.]+) (-?[\d.]+)(?=[ )])',
        lambda m: f'({m[1]} {float(m[2])+10:.5f} {float(m[3])+10:.5f}', "(gr_rect" + drawing
    ))
    # 30 mm canvas offset also keeps the rear edge within the drawing sheet.
    output.append(f'(gr_rect (start 29 29) (end 259.60 107.20) '
                  f'(stroke (width 0.05) (type solid)) (fill none) (layer "Edge.Cuts") (uuid "{uid("edge")}"))')
    case = (ROOT / "case/review.scad").read_text(encoding="utf-8")
    mounts = re.search(r"^mounts = (.*?);", case, re.M)
    assert mounts
    coords = [float(n) for n in re.findall(r"-?[\d.]+", mounts[1])]
    for i, (x, y) in enumerate(zip(coords[::2], coords[1::2]), 1):
        ref = f"H{i}"
        output.append(reference(ref, x+30, y+30, "M2_clearance") +
                      f'(pad "" np_thru_hole oval (at 0 0) (size 2.8 2.3) (drill oval 2.8 2.3) '
                      f'(layers "*.Cu" "*.Mask") (uuid "{uid(ref, "hole")}")))')
    # Fifteen flat solder terminals for the lower-tray module wiring,
    # located to the left of the antenna review area.
    interconnect = [
        reference("J2", 89.0, 31.0, "XIAO_wire_pads"),
        f'(fp_text user "1" (at -1.5 0) (layer "B.SilkS") (uuid "{uid("J2", "pin1")}") '
        '(effects (font (size 0.85 0.85) (thickness 0.12)) (justify mirror)))',
    ]
    for number, net in enumerate(HARNESS, 1):
        dx = round((number-1)*2.1,3)
        interconnect.append(pad("J2", "lead", number, dx, 0, 1.4, 1.65, "B", nets[net]))
    output.append("\n".join(interconnect) + ")")
    for i, key in enumerate(keys, 1):
        x, y = float(key["x_mm"]) + 30, float(key["y_mm"]) + 30
        row = nets["R" + key["candidate_matrix_row"]]
        col = nets["C" + key["candidate_matrix_col"]]
        link = nets[f"Net-(D{i}-A)"]
        is_wide = key["key"] in {"Space", "Fn1"}
        output.append(switch(key["ref"], x, y, row, link, 90 if is_wide else 0))
        if is_wide:
            output.extend(stabilizer_pcb(key["ref"], x, y, uid, reference))

        ref = f"D{i}"
        cathode = (f'(fp_line (start -2.4 -0.65) (end -2.4 0.65) '
                   f'(stroke (width 0.12) (type solid)) (layer "F.SilkS") '
                   f'(uuid "{uid(ref, "cathode")}"))')
        output.append(reference(ref, x, y - 8.15, "D_SOD-123_study") + "\n" + cathode + "\n"
                      + pad(ref, "diode", 1, -1.65, 0, 0.9, 1.2, "F", col) + "\n"
                      + pad(ref, "diode", 2, 1.65, 0, 0.9, 1.2, "F", link) + ")")
    (ROOT / "hybrid-common-draft.kicad_pcb").write_text("\n".join(output) + "\n)\n", encoding="utf-8")


if __name__ == "__main__":
    main()
