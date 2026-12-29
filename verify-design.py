"""Standalone engineering verification for Keyboard40 Rev E enclosure & PCB.

Requires only the Python standard library so any contributor can re-run the
complete SLA thin-wall, worst-case paint/shrinkage fit, M2 slot clearance,
and lower-bay non-overlap checks without needing KiCad GUI or pcbnew.
"""
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def parse_scad(path: Path) -> dict[str, list[float]]:
    text = path.read_text(encoding="utf-8")
    params: dict[str, list[float]] = {}
    for m in re.finditer(r"^([a-zA-Z_][a-zA-Z0-9_]*) = ([^;]+);", text, re.M):
        nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", m.group(2))]
        if nums:
            params[m.group(1)] = nums
    return params


def overlaps(a, b) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def box(x, y, w, h):
    return (x, y, x + w, y + h)


def seg_to_seg_dist(ax1, ay1, ax2, ay2, bx1, by1, bx2, by2) -> float:
    def pt_seg(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        l2 = dx * dx + dy * dy
        if l2 == 0:
            return math.hypot(px - x1, py - y1)
        t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / l2))
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))

    def ccw(p1, p2, p3):
        return (p3[1] - p1[1]) * (p2[0] - p1[0]) - (p2[1] - p1[1]) * (p3[0] - p1[0])

    a1, a2, b1, b2 = (ax1, ay1), (ax2, ay2), (bx1, by1), (bx2, by2)
    if (ccw(a1, a2, b1) * ccw(a1, a2, b2) < 0) and (ccw(b1, b2, a1) * ccw(b1, b2, a2) < 0):
        return 0.0
    return min(
        pt_seg(ax1, ay1, bx1, by1, bx2, by2),
        pt_seg(ax2, ay2, bx1, by1, bx2, by2),
        pt_seg(bx1, by1, ax1, ay1, ax2, ay2),
        pt_seg(bx2, by2, ax1, ay1, ax2, ay2),
    )


def circle_rect_dist(cx, cy, rect) -> float:
    dx = max(rect[0] - cx, 0.0, cx - rect[2])
    dy = max(rect[1] - cy, 0.0, cy - rect[3])
    return math.hypot(dx, dy)


def verify_enclosure_and_tolerances(p: dict[str, list[float]]) -> dict:
    pcb_min = p["pcb_min"]
    pcb_max = p["pcb_max"]
    pcb_w = pcb_max[0] - pcb_min[0]
    pcb_d = pcb_max[1] - pcb_min[1]
    fit = p["fit"][0]
    paint = p["paint_offset"][0]
    wall = p["wall"][0]
    lip = p["lip"][0]
    collar_d = p["collar_diameter"][0]
    insert_d = p["insert_bore"][0]
    boss_d = p["boss_diameter"][0]
    usb_w, usb_h = p["usb_window"]
    usb_ch = p["usb_chamfer"][0]
    usb_web = p["usb_inner_web"][0]
    usb_rec = p["usb_face_recess_raw"][0]
    overhang = p["xiao_connector_overhang_study"][0]
    plug_reach = p["plug_reach_study"][0]
    min_eng = p["min_usb_engagement"][0]
    rail_w = p["xiao_rail_width"][0]

    raw_w = pcb_w + 2 * (fit + wall)
    raw_d = pcb_d + 2 * (fit + wall)
    fin_w = raw_w + 2 * paint
    fin_d = raw_d + 2 * paint
    fin_h = lip + 2 * paint

    # 1. SLA >0.8 mm wall thickness checks
    collar_wall = (collar_d - insert_d) / 2
    boss_seat_ring = (boss_d - collar_d) / 2
    usb_wall_nom = usb_web - usb_ch
    assert collar_wall >= 0.85, f"Boss collar radial wall too thin: {collar_wall:.3f} mm"
    assert boss_seat_ring >= 1.00, f"Boss washer seat ring too narrow: {boss_seat_ring:.3f} mm"
    assert usb_wall_nom >= 1.00, f"USB-C rear web behind chamfer too thin: {usb_wall_nom:.3f} mm"
    assert usb_web <= usb_rec + overhang, "USB inner relief starts behind XIAO PCB front"
    assert rail_w >= 1.60, f"XIAO locating rail width too thin: {rail_w:.2f} mm"

    # 2. Worst-case painted PCB fit (0.20 mm paint/side, -0.3% SLA shrink, +0.20 mm PCB)
    inner_w_raw = pcb_w + 2 * fit
    inner_w_worst = inner_w_raw * 0.997 - 2 * 0.20
    pcb_w_worst = pcb_w + 0.20
    pcb_w_margin_worst = inner_w_worst - pcb_w_worst
    assert pcb_w_margin_worst >= 0.60, f"Worst-case PCB width margin too small: {pcb_w_margin_worst:.3f} mm"

    # 3. Worst-case USB-C throat (0.20 mm paint/side + -0.20 mm SLA tolerance)
    usb_w_paint02 = usb_w - 2 * 0.20
    usb_h_paint02 = usb_h - 2 * 0.20
    usb_w_worst = usb_w_paint02 - 0.20
    usb_h_worst = usb_h_paint02 - 0.20
    assert usb_w_worst >= 9.60 and usb_h_worst >= 3.80, (
        f"Worst-case USB throat too small: {usb_w_worst:.2f} x {usb_h_worst:.2f} mm"
    )

    # 4. Worst-case USB-C plug engagement (0.20 mm paint + 0.20 mm deeper XIAO)
    eng_nom = plug_reach - (usb_rec + paint)
    eng_paint02 = plug_reach - (usb_rec + 0.20)
    eng_worst = plug_reach - (usb_rec + 0.20 + 0.20)
    assert eng_worst >= min_eng, f"Worst-case USB engagement below target: {eng_worst:.3f} mm"

    print(f"[PASS] Enclosure bounds: raw {raw_w:.2f} x {raw_d:.2f} x {lip:.2f} mm, "
          f"nominal painted {fin_w:.2f} x {fin_d:.2f} x {fin_h:.2f} mm")
    print(f"[PASS] SLA wall margins: USB web {usb_wall_nom:.2f} mm, boss collar {collar_wall:.2f} mm, "
          f"boss seat ring {boss_seat_ring:.2f} mm, XIAO rail {rail_w:.2f} mm")
    print(f"[PASS] Worst-case PCB width fit: inner {inner_w_worst:.3f} - PCB {pcb_w_worst:.2f} = "
          f"{pcb_w_margin_worst:.3f} mm total ({pcb_w_margin_worst/2:.3f} mm/side)")
    print(f"[PASS] Worst-case USB-C throat: {usb_w_worst:.2f} x {usb_h_worst:.2f} mm "
          f"(0.20 mm paint: {usb_w_paint02:.2f} x {usb_h_paint02:.2f} mm)")
    print(f"[PASS] USB-C engagement: nominal {eng_nom:.2f} mm, 0.20 mm paint {eng_paint02:.2f} mm, "
          f"worst-case {eng_worst:.2f} mm (>= {min_eng:.2f} mm)")

    return {
        "raw_size": (raw_w, raw_d, lip),
        "fin_size": (fin_w, fin_d, fin_h),
        "pcb_w_margin_worst": pcb_w_margin_worst,
        "usb_worst": (usb_w_worst, usb_h_worst),
        "eng_worst": eng_worst,
    }


def verify_pcb_and_interfaces(p: dict[str, list[float]]) -> None:
    pcb_path = ROOT / "hybrid-route-review.kicad_pcb"
    draft_path = ROOT / "hybrid-common-draft.kicad_pcb"
    fp_path = ROOT / "footprints/Keyboard40.pretty/M2_clearance.kicad_mod"

    fp_text = fp_path.read_text(encoding="utf-8")
    assert "(pad \"\" np_thru_hole oval" in fp_text and "(drill oval 2.8 2.3)" in fp_text, (
        "M2_clearance.kicad_mod is not updated to 2.8 x 2.3 mm oval"
    )

    draft_text = draft_path.read_text(encoding="utf-8")
    assert draft_text.count("(drill oval 2.8 2.3)") == 4, (
        "hybrid-common-draft.kicad_pcb must have 4 M2 oval slots"
    )

    text = pcb_path.read_text(encoding="utf-8")
    edge_m = None
    for m in re.finditer(
        r'\(gr_rect\s+\(start ([\d.-]+) ([\d.-]+)\)\s+\(end ([\d.-]+) ([\d.-]+)\)[\s\S]*?\(layer "([^"]+)"\)',
        text,
    ):
        if m.group(5) == "Edge.Cuts":
            edge_m = tuple(map(float, m.groups()[:4]))
            break
    assert edge_m is not None
    ex1, ey1, ex2, ey2 = edge_m
    origin = 30.0
    assert abs((ex1 - origin) - p["pcb_min"][0]) < 1e-3 and abs((ex2 - origin) - p["pcb_max"][0]) < 1e-3
    assert abs((ey1 - origin) - p["pcb_min"][1]) < 1e-3 and abs((ey2 - origin) - p["pcb_max"][1]) < 1e-3

    # Verify M2 slots in routed PCB match SCAD mounts
    scad_mounts = list(zip(p["mounts"][::2], p["mounts"][1::2]))
    routed_mounts = {}
    for m in re.finditer(
        r'\(footprint "Keyboard40:M2_clearance"[\s\S]*?\(at ([\d.-]+) ([\d.-]+)\)[\s\S]*?'
        r'\(property "Reference" "(H\d+)"[\s\S]*?'
        r'\(pad "" np_thru_hole oval\s+\(at 0 0\)\s+\(size ([\d.]+) ([\d.]+)\)\s+\(drill oval ([\d.]+) ([\d.]+)\)',
        text,
    ):
        ref = m.group(3)
        mx, my = float(m.group(1)), float(m.group(2))
        sw, sh, dw, dh = map(float, m.groups()[3:])
        assert (sw, sh) == (2.8, 2.3) and (dw, dh) == (2.8, 2.3), f"Unexpected slot on {ref}"
        routed_mounts[ref] = (mx, my)
    assert len(routed_mounts) == 4, f"Expected 4 oval M2 slots in routed PCB, found {len(routed_mounts)}"
    for i, (sx, sy) in enumerate(scad_mounts, 1):
        mx, my = routed_mounts[f"H{i}"]
        assert abs((mx - origin) - sx) < 1e-3 and abs((my - origin) - sy) < 1e-3

    # Verify 4-point SLA pitch tolerance absorption
    x_span = max(x for x, _ in scad_mounts) - min(x for x, _ in scad_mounts)
    y_span = max(y for _, y in scad_mounts) - min(y for _, y in scad_mounts)
    sla_x_delta = x_span * 0.003
    sla_y_delta = y_span * 0.003
    slot_x_absorb = 2 * (2.8 - 2.0) / 2  # combined pair absorption
    slot_y_absorb = 2 * (2.3 - 2.0) / 2
    assert slot_x_absorb > sla_x_delta, "X slot cannot absorb ±0.3% SLA pitch tolerance"
    assert slot_y_absorb > sla_y_delta, "Y slot cannot absorb ±0.3% SLA pitch tolerance"
    print(f"[PASS] 4-point M2 slot pitch absorption: X ±{slot_x_absorb:.2f} mm (> ±{sla_x_delta:.3f} mm), "
          f"Y ±{slot_y_absorb:.2f} mm (> ±{sla_y_delta:.3f} mm)")

    # Parse segments & vias in routed PCB and check clearance to all 4 M2 oval slots
    segments = [
        (float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), float(m.group(5)), m.group(6))
        for m in re.finditer(
            r'\(segment\s+\(start ([\d.-]+) ([\d.-]+)\)\s+\(end ([\d.-]+) ([\d.-]+)\)\s+'
            r'\(width ([\d.-]+)\)\s+\(layer "([^"]+)"\)',
            text,
        )
    ]
    vias = [
        (float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)))
        for m in re.finditer(
            r'\(via\s+\(at ([\d.-]+) ([\d.-]+)\)\s+\(size ([\d.-]+)\)\s+\(drill ([\d.-]+)\)',
            text,
        )
    ]
    r_slot = 2.3 / 2
    half_len = (2.8 - 2.3) / 2
    min_trace_all = float("inf")
    min_via_all = float("inf")
    min_edge_all = float("inf")
    for ref, (mx, my) in sorted(routed_mounts.items()):
        sx1, sy1, sx2, sy2 = mx - half_len, my, mx + half_len, my
        edge_c = min((mx - 1.4) - ex1, ex2 - (mx + 1.4), (my - 1.15) - ey1, ey2 - (my + 1.15))
        trace_c = min(
            seg_to_seg_dist(sx1, sy1, sx2, sy2, x1, y1, x2, y2) - r_slot - w / 2
            for x1, y1, x2, y2, w, _ in segments
        )
        via_c = min(
            seg_to_seg_dist(sx1, sy1, sx2, sy2, vx, vy, vx, vy) - r_slot - vs / 2
            for vx, vy, vs, _ in vias
        )
        min_edge_all = min(min_edge_all, edge_c)
        min_trace_all = min(min_trace_all, trace_c)
        min_via_all = min(min_via_all, via_c)
        assert edge_c >= 0.30, f"{ref} too close to PCB edge: {edge_c:.3f} mm"
        assert trace_c >= 0.50, f"{ref} trace clearance < 0.50 mm: {trace_c:.3f} mm"
        assert via_c >= 0.50, f"{ref} via clearance < 0.50 mm: {via_c:.3f} mm"
    print(f"[PASS] Routed PCB M2 slot clearances ({len(segments)} traces, {len(vias)} vias): "
          f"min trace {min_trace_all:.3f} mm, min via {min_via_all:.3f} mm, min edge {min_edge_all:.3f} mm")

    # Verify boss envelopes (diameter = boss_diameter) do not overlap any B.Cu SMD pads
    boss_r = p["boss_diameter"][0] / 2
    fps = re.split(r'\n\t\(footprint ', text)[1:]
    boss_pad_min = float("inf")
    boss_hits = set()
    for fp in fps:
        ref_m = re.search(r'\(property "Reference" "([^"]+)"', fp)
        at_m = re.search(r'\(at ([\d.-]+) ([\d.-]+)(?: ([\d.-]+))?\)', fp)
        if not ref_m or not at_m:
            continue
        ref = ref_m.group(1)
        fx, fy = float(at_m.group(1)) - origin, float(at_m.group(2)) - origin
        ang = math.radians(float(at_m.group(3) or 0))
        for pm in re.finditer(
            r'\(pad "[^"]*" smd \S+\s+\(at ([\d.-]+) ([\d.-]+)(?: ([\d.-]+))?\)\s+'
            r'\(size ([\d.-]+) ([\d.-]+)\)\s+\(layers ([^)]+)\)',
            fp,
        ):
            if '"B.Cu"' not in pm.group(6):
                continue
            px, py = float(pm.group(1)), float(pm.group(2))
            pw, ph = float(pm.group(4)), float(pm.group(5))
            wx = fx + px * math.cos(ang) + py * math.sin(ang)
            wy = fy - px * math.sin(ang) + py * math.cos(ang)
            # Footprint rotation is 0 or 90 deg here; swap dims at 90 deg.
            if abs(abs(math.degrees(ang)) - 90) < 1:
                pw, ph = ph, pw
            rect = box(wx - pw / 2, wy - ph / 2, pw, ph)
            for bx, by in scad_mounts:
                d = circle_rect_dist(bx, by, rect) - boss_r
                boss_pad_min = min(boss_pad_min, d)
                if d < 0:
                    boss_hits.add(ref)
    assert not boss_hits, f"Boss (D={2*boss_r:.2f} mm) overlaps B.Cu pads: {sorted(boss_hits)}"
    print(f"[PASS] Boss (Ø{2*boss_r:.2f} mm) vs all B.Cu SMD pads: 0 overlaps (min clearance {boss_pad_min:.3f} mm)")

    # Lower-bay mechanical separation: XIAO, rails, stoppers, battery bay, shared 503048, bosses
    fit = p["fit"][0]
    wall = p["wall"][0]
    outer_rear = p["pcb_min"][1] - fit - wall
    xiao_w, xiao_l = p["xiao_wh"]
    xiao_x = p["usb_x"][0] - xiao_w / 2
    xiao_y = outer_rear + p["usb_face_recess_raw"][0] + p["xiao_connector_overhang_study"][0]
    xiao_box = box(xiao_x, xiao_y, xiao_w, xiao_l)

    gap = p["xiao_locating_gap"][0]
    rw = p["xiao_rail_width"][0]
    sw = p["xiao_stopper_width"][0]
    rs = p["xiao_rail_start"][0]
    rl = p["xiao_rail_length"][0]
    rails = [
        box(xiao_x - gap - rw, xiao_y + rs, rw, rl),
        box(xiao_x + xiao_w + gap, xiao_y + rs, rw, rl),
        box(xiao_x + 0.25, xiao_y + xiao_l + gap, sw, rw),
        box(xiao_x + xiao_w - 0.25 - sw, xiao_y + xiao_l + gap, sw, rw),
    ]
    battery_box = box(p["battery_xy"][0], p["battery_xy"][1], p["battery_wh"][0], p["battery_wh"][1])
    boss_boxes = [box(bx - boss_r, by - boss_r, 2 * boss_r, 2 * boss_r) for bx, by in scad_mounts]

    assert not overlaps(xiao_box, battery_box)
    assert all(not overlaps(r, battery_box) for r in rails), "XIAO locating rib overlaps battery bay"
    assert all(not overlaps(xiao_box, b) for b in boss_boxes)
    assert all(not overlaps(battery_box, b) for b in boss_boxes)
    assert all(not overlaps(r, b) for r in rails for b in boss_boxes), "XIAO locating rib overlaps boss"
    rear_inside = p["pcb_min"][1] - fit
    assert all(r[1] >= rear_inside for r in rails), "XIAO locating rib extends into rear wall"
    print(f"[PASS] Lower bay separation verified (XIAO y={xiao_y:.2f}..{xiao_y+xiao_l:.2f} mm, "
          f"battery x={battery_box[0]:.1f}..{battery_box[2]:.1f} mm, 0 overlaps)")


def main() -> int:
    params = parse_scad(ROOT / "case/review.scad")
    verify_enclosure_and_tolerances(params)
    verify_pcb_and_interfaces(params)
    print("ALL REV E ENGINEERING CHECKS PASSED.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
