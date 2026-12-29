"""Check the current PCB's placement against enclosure interface envelopes."""
from pathlib import Path
import math
import re
import sys

import pcbnew

ROOT = Path(__file__).resolve().parent.parent
source = (ROOT / "case/review.scad").read_text(encoding="utf-8")
board = pcbnew.LoadBoard(str(ROOT / "hybrid-common-draft.kicad_pcb"))


def dimensions(name):
    match = re.search(r"^" + name + r" = (.*?);", source, re.MULTILINE)
    return [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", match.group(1))]


def scalar(name):
    return dimensions(name)[0]


def overlaps(a, b):
    return all(a[i] < b[i+2] and b[i] < a[i+2] for i in range(2))


def box(x, y, width, height):
    return x, y, x + width, y + height


def pad_box(pad, canvas_origin):
    bounds = pad.GetBoundingBox()
    x = pcbnew.ToMM(bounds.GetX()) - canvas_origin
    y = pcbnew.ToMM(bounds.GetY()) - canvas_origin
    return box(x, y, pcbnew.ToMM(bounds.GetWidth()), pcbnew.ToMM(bounds.GetHeight()))


def main():
    perimeter = [drawing for drawing in board.GetDrawings() if drawing.GetLayer() == pcbnew.Edge_Cuts and drawing.GetShape() == pcbnew.SHAPE_T_RECT]
    if len(perimeter) != 1 or perimeter[0].GetShape() != pcbnew.SHAPE_T_RECT:
        sys.exit("Expected one rectangular study outline; update this check for the new PCB perimeter.")
    edge = perimeter[0]
    low = dimensions("pcb_min")
    high = dimensions("pcb_max")
    start, end = edge.GetStart(), edge.GetEnd()
    pcb_width = abs(pcbnew.ToMM(end.x-start.x))
    pcb_depth = abs(pcbnew.ToMM(end.y-start.y))
    assert abs(high[0]-low[0]-pcb_width) < 0.001 and abs(high[1]-low[1]-pcb_depth) < 0.001
    origin_x = min(pcbnew.ToMM(start.x), pcbnew.ToMM(end.x)) - low[0]
    origin_y = min(pcbnew.ToMM(start.y), pcbnew.ToMM(end.y)) - low[1]
    assert abs(origin_x-origin_y) < 0.001
    margin = scalar("fit")
    wall = scalar("wall")
    print(f"PCB outline: {pcb_width:.2f} × {pcb_depth:.2f} mm")
    print(f"Case outside: {pcb_width+2*(margin+wall):.2f} × {pcb_depth+2*(margin+wall):.2f} mm")

    battery = box(*dimensions("battery_xy"), *dimensions("battery_wh"))
    mount_xy = dimensions("mounts")
    r = scalar("boss_diameter")/2
    mounts = [box(x-r, y-r, 2*r, 2*r) for x, y in zip(mount_xy[::2], mount_xy[1::2])]
    assert all(not overlaps(battery, mount) for mount in mounts)
    # Some boss roots blend into the case wall. The actual 2.8 x 2.3 mm M2 slot,
    # rather than the boss diameter, must fit inside the PCB outline.
    assert all(min(x-low[0], y-low[1], high[0]-x, high[1]-y) >= 1.35
               for x,y in zip(mount_xy[::2],mount_xy[1::2]))
    rear_gap = battery[1] - (low[1] - margin)
    assert rear_gap >= 1.0
    print(f"Current battery guide rear wall gap: {rear_gap:.2f} mm")
    xiao_width, xiao_length = dimensions("xiao_wh")
    paint = scalar("paint_offset")
    outer_rear = low[1]-margin-wall
    xiao_y = outer_rear+scalar("usb_face_recess_raw")+scalar("xiao_connector_overhang_study")
    xiao = box(scalar("usb_x")-xiao_width/2, xiao_y, xiao_width, xiao_length)
    print(f"Nominal painted case: {pcb_width+2*(margin+wall+paint):.2f} × {pcb_depth+2*(margin+wall+paint):.2f} mm")
    assert not overlaps(xiao, battery)
    assert all(not overlaps(xiao, mount) for mount in mounts)
    sw, sh = dimensions("shared_pack_wh")
    bw, bh = dimensions("battery_wh")
    shared = box(battery[0]+(bw-sw)/2, battery[1]+(bh-sh)/2, sw, sh)
    assert sw <= bw and sh <= bh
    assert not overlaps(shared, xiao) and all(not overlaps(shared,m) for m in mounts)
    assert scalar("shared_pack_height") <= scalar("battery_height")
    print(f"503048 envelope margin: {(bw-sw)/2:.2f} × {(bh-sh)/2:.2f} mm per side, "
          f"{scalar('battery_height')-scalar('shared_pack_height'):.2f} mm in height")
    obstacles = {"battery bay": battery, "503048": shared, "XIAO": xiao}
    hits = {label: {"CHOC": set(), "MX": set()} for label in obstacles}
    mount_hits = set()
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            if pad.GetAttribute() != pcbnew.PAD_ATTRIB_SMD or not pad.GetLayerSet().Contains(pcbnew.B_Cu):
                continue
            copper = pad_box(pad, origin_x)
            # The hybrid footprint puts the Choc lands toward the front
            # (positive local Y), and MX lands toward the rear.
            a = math.radians(fp.GetOrientationDegrees())
            delta = pad.GetPosition()-fp.GetPosition()
            dx, dy = delta.x, delta.y
            local_y = math.sin(a)*dx + math.cos(a)*dy
            family = "CHOC" if local_y > 0 else "MX"
            for label, area in obstacles.items():
                if overlaps(area, copper):
                    hits[label][family].add(fp.GetReference())
            if any(math.hypot(max(copper[0]-x,0,x-copper[2]), max(copper[1]-y,0,y-copper[3])) < r
                   for x,y in zip(mount_xy[::2], mount_xy[1::2])):
                mount_hits.add(fp.GetReference())
    for label, variants in hits.items():
        for variant, refs in variants.items():
            print(f"Lower bay projection ({label}, {variant}): {', '.join(sorted(refs)) or 'none'}")
    print(f"Boss envelopes overlap back copper: {', '.join(sorted(mount_hits)) or 'none'}")
    # Guide dimensions from the review model, not a battery/switch measurement.
    battery_support = scalar("battery_z")
    cell_height = scalar("battery_height")
    allowed = scalar("pcb_under") - battery_support - cell_height
    print(f"Nominal gap above 5.50 mm battery mock-up: {allowed:.2f} mm")
    print(f"Available downward projection at 0.50 mm reserve: {allowed-0.5:.2f} mm")
    xiao_gap = scalar("pcb_under")-scalar("xiao_z")-scalar("xiao_height")
    print(f"XIAO to PCB underside: {xiao_gap:.2f} mm nominal, {xiao_gap-0.5:.2f} mm projection budget at 0.50 mm reserve")
    study = scalar("plug_reach_study") - scalar("usb_face_recess_raw") - paint
    w, h = dimensions("usb_window")
    print(f"Nominal painted USB throat: {w-2*paint:.2f} × {h-2*paint:.2f} mm")
    print(f"USB travel at assumed plug reach and connector position: {study:.2f} mm")
    print("Scope: pads and envelopes; assembly body, solder, tolerances and moving parts require Step 4.")


if __name__ == "__main__":
    main()
