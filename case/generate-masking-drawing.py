"""Generate a 2D factory masking, hanger-point, and critical-section drawing (SVG)
directly from case/review.scad parameters for JLC3DP SLA + spray painting quotes.
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCAD_PATH = ROOT / "case/review.scad"
OUT_SVG = ROOT / "case/masking-and-hanger-drawing.svg"


def parse_scad(path: Path) -> dict[str, list[float]]:
    text = path.read_text(encoding="utf-8")
    params: dict[str, list[float]] = {}
    for m in re.finditer(r"^([a-zA-Z_][a-zA-Z0-9_]*) = ([^;]+);", text, re.M):
        nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", m.group(2))]
        if nums:
            params[m.group(1)] = nums
    return params


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def main() -> None:
    p = parse_scad(SCAD_PATH)
    pcb_min = p["pcb_min"]
    pcb_max = p["pcb_max"]
    fit = p["fit"][0]
    paint = p["paint_offset"][0]
    wall = p["wall"][0]
    floor = p["floor"][0]
    pcb_under = p["pcb_under"][0]
    lip = p["lip"][0]
    chamfer = p["chamfer"][0]
    corner = p["corner"][0]
    mounts = list(zip(p["mounts"][::2], p["mounts"][1::2]))
    washer_h = p["washer_compressed"][0]
    collar_d = p["collar_diameter"][0]
    insert_d = p["insert_bore"][0]
    insert_depth = p["insert_depth"][0]
    boss_d = p["boss_diameter"][0]
    boss_root_d = p["boss_root_diameter"][0]
    usb_x = p["usb_x"][0]
    usb_z = p["usb_z"][0]
    usb_w, usb_h = p["usb_window"]
    usb_ch = p["usb_chamfer"][0]
    usb_web = p["usb_inner_web"][0]
    usb_rel_w, usb_rel_h = p["usb_inner_relief"]
    usb_rec = p["usb_face_recess_raw"][0]
    overhang = p["xiao_connector_overhang_study"][0]
    plug_reach = p["plug_reach_study"][0]
    bat_x, bat_y = p["battery_xy"]
    bat_w, bat_h = p["battery_wh"]
    sp_w, sp_h = p["shared_pack_wh"]
    xiao_w, xiao_l = p["xiao_wh"]
    rail_gap = p["xiao_locating_gap"][0]
    rail_w = p["xiao_rail_width"][0]
    stop_w = p["xiao_stopper_width"][0]
    rail_start = p["xiao_rail_start"][0]
    rail_len = p["xiao_rail_length"][0]

    in_lo = [pcb_min[0] - fit, pcb_min[1] - fit]
    in_hi = [pcb_max[0] + fit, pcb_max[1] + fit]
    out_lo = [in_lo[0] - wall, in_lo[1] - wall]
    out_hi = [in_hi[0] + wall, in_hi[1] + wall]
    raw_w = out_hi[0] - out_lo[0]
    raw_d = out_hi[1] - out_lo[1]
    in_w = in_hi[0] - in_lo[0]
    in_d = in_hi[1] - in_lo[1]
    fin_w = raw_w + 2 * paint
    fin_d = raw_d + 2 * paint
    fin_h = lip + 2 * paint

    xiao_x = usb_x - xiao_w / 2
    xiao_y = out_lo[1] + usb_rec + overhang
    sp_x = bat_x + (bat_w - sp_w) / 2
    sp_y = bat_y + (bat_h - sp_h) / 2

    collar_wall = (collar_d - insert_d) / 2
    usb_min_wall = usb_web - usb_ch
    eng_worst = plug_reach - (usb_rec + 0.40)

    # SVG canvas 1400 x 960
    W, H = 1400, 960
    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
        "<defs>",
        '  <pattern id="maskHatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">',
        '    <line x1="0" y1="0" x2="0" y2="8" stroke="#d93829" stroke-width="2.2"/>',
        "  </pattern>",
        '  <pattern id="hangerHatch" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">',
        '    <line x1="0" y1="0" x2="0" y2="10" stroke="#1f8a4c" stroke-width="2.0"/>',
        "  </pattern>",
        '  <pattern id="solidHatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">',
        '    <line x1="0" y1="0" x2="0" y2="7" stroke="#5b6f82" stroke-width="1.2"/>',
        "  </pattern>",
        '  <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '    <path d="M 0 1 L 10 5 L 0 9 z" fill="#1e293b"/>',
        "  </marker>",
        "</defs>",
        "<style>",
        "  .bg { fill: #f8fafc; }",
        "  .panel { fill: #ffffff; stroke: #cbd5e1; stroke-width: 1.5; }",
        "  .title { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 20px; font-weight: 700; fill: #0f172a; }",
        "  .sub { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 13px; fill: #334155; }",
        "  .sec { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 14px; font-weight: 700; fill: #0f172a; }",
        "  .lbl { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 11px; fill: #1e293b; }",
        "  .lbl-b { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 11px; font-weight: 700; fill: #0f172a; }",
        "  .lbl-red { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 11px; font-weight: 700; fill: #b91c1c; }",
        "  .lbl-grn { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 11px; font-weight: 700; fill: #15803d; }",
        "  .dim { stroke: #1e293b; stroke-width: 1.1; fill: none; }",
        "  .case-out { fill: #e2e8f0; stroke: #0f172a; stroke-width: 1.8; }",
        "  .case-in { fill: #f8fafc; stroke: #334155; stroke-width: 1.3; }",
        "  .mask-zone { fill: url(#maskHatch); stroke: #dc2626; stroke-width: 1.6; }",
        "  .hanger-zone { fill: url(#hangerHatch); stroke: #16a34a; stroke-width: 1.6; }",
        "  .guide-blue { fill: #dbeafe; stroke: #2563eb; stroke-width: 1.2; fill-opacity: 0.7; }",
        "  .guide-amber { fill: #fef3c7; stroke: #d97706; stroke-width: 1.2; fill-opacity: 0.7; }",
        "  .cut { fill: url(#solidHatch); stroke: #0f172a; stroke-width: 1.6; }",
        "</style>",
        f'<rect width="{W}" height="{H}" class="bg"/>',
        # Header banner
        '<rect x="20" y="16" width="1360" height="58" rx="6" fill="#0f172a"/>',
        '<text x="38" y="42" font-family="DejaVu Sans, Arial, sans-serif" font-size="20" font-weight="700" fill="#f8fafc">'
        "KEYBOARD40 REV E — SLA + SPRAY PAINTING MASKING &amp; HANGER DRAWING (2D APPROVAL INPUT)</text>",
        f'<text x="38" y="62" font-family="DejaVu Sans, Arial, sans-serif" font-size="12" fill="#cbd5e1">'
        f"Source: case/review.scad | Material: JLC3DP 9600 Resin (or LEDO 6060 comparison) | Units: mm | "
        f"Raw: {raw_w:.2f} x {raw_d:.2f} x {lip:.2f} mm | Painted Nom. (0.10/face): {fin_w:.2f} x {fin_d:.2f} x {fin_h:.2f} mm</text>",
    ]

    # =====================================================================
    # VIEW A: TOP PLAN VIEW (INTERIOR) - x=20..920, y=88..508
    # =====================================================================
    out.append('<rect x="20" y="88" width="900" height="420" rx="6" class="panel"/>')
    out.append('<text x="38" y="112" class="sec">A. TOP VIEW (INTERIOR CAVITY — MASKING &amp; HANGER ZONES)</text>')
    out.append('<text x="38" y="128" class="sub">Origin (0,0) = SW1 key-grid reference; +X right, +Y front (user side), Rear wall at top (-Y)</text>')

    # Scale: raw_w=239.3 -> 760 px => scale = 3.15 px/mm
    sA = 3.15
    oxA = 92.0 - out_lo[0] * sA
    oyA = 190.0 - out_lo[1] * sA

    def txA(x: float) -> float:
        return oxA + x * sA

    def tyA(y: float) -> float:
        return oyA + y * sA

    # Outer & inner case outlines
    out.append(
        f'<rect x="{txA(out_lo[0]):.2f}" y="{tyA(out_lo[1]):.2f}" '
        f'width="{raw_w*sA:.2f}" height="{raw_d*sA:.2f}" rx="{corner*sA:.2f}" class="case-out"/>'
    )
    out.append(
        f'<rect x="{txA(in_lo[0]):.2f}" y="{tyA(in_lo[1]):.2f}" '
        f'width="{in_w*sA:.2f}" height="{in_d*sA:.2f}" rx="{1.0*sA:.2f}" class="case-in"/>'
    )
    # PCB nominal footprint (dashed)
    out.append(
        f'<rect x="{txA(pcb_min[0]):.2f}" y="{tyA(pcb_min[1]):.2f}" '
        f'width="{(pcb_max[0]-pcb_min[0])*sA:.2f}" height="{(pcb_max[1]-pcb_min[1])*sA:.2f}" '
        'fill="none" stroke="#64748b" stroke-width="1" stroke-dasharray="6,4"/>'
    )

    # Preferred Hanger Zone (inside bottom non-mating floor, left half away from bosses/XIAO/battery)
    hx, hy, hw, hh = 22.0, 18.0, 62.0, 42.0
    out.append(
        f'<rect x="{txA(hx):.2f}" y="{tyA(hy):.2f}" width="{hw*sA:.2f}" height="{hh*sA:.2f}" rx="6" class="hanger-zone"/>'
    )
    hcx, hcy = txA(hx + hw / 2), tyA(hy + hh / 2)
    out.append(
        f'<rect x="{hcx-88:.2f}" y="{hcy-22:.2f}" width="176" height="54" rx="4" fill="#ffffff" fill-opacity="0.90" stroke="#86efac" stroke-width="1"/>'
    )
    out.append(
        f'<text x="{hcx:.2f}" y="{hcy-6:.2f}" text-anchor="middle" class="lbl-grn">PREFERRED HANGER ZONE</text>'
    )
    out.append(
        f'<text x="{hcx:.2f}" y="{hcy+9:.2f}" text-anchor="middle" class="lbl">Inside floor X=22..84, Y=18..60</text>'
    )
    out.append(
        f'<text x="{hcx:.2f}" y="{hcy+23:.2f}" text-anchor="middle" class="lbl">(Avoid outer surfaces &amp; mating pads)</text>'
    )

    # XIAO bay & reinforced locating ribs
    out.append(
        f'<rect x="{txA(xiao_x):.2f}" y="{tyA(xiao_y):.2f}" width="{xiao_w*sA:.2f}" height="{xiao_l*sA:.2f}" class="guide-blue"/>'
    )
    out.append(
        f'<text x="{txA(xiao_x+xiao_w/2):.2f}" y="{tyA(xiao_y+xiao_l/2)+4:.2f}" text-anchor="middle" class="lbl-b">XIAO</text>'
    )
    # XIAO locating rails + stoppers
    rail_rects = [
        (xiao_x - rail_gap - rail_w, xiao_y + rail_start, rail_w, rail_len),
        (xiao_x + xiao_w + rail_gap, xiao_y + rail_start, rail_w, rail_len),
        (xiao_x + 0.25, xiao_y + xiao_l + rail_gap, stop_w, rail_w),
        (xiao_x + xiao_w - 0.25 - stop_w, xiao_y + xiao_l + rail_gap, stop_w, rail_w),
    ]
    for rx, ry, rw, rh in rail_rects:
        out.append(
            f'<rect x="{txA(rx):.2f}" y="{tyA(ry):.2f}" width="{rw*sA:.2f}" height="{rh*sA:.2f}" fill="#334155"/>'
        )
    out.append(
        f'<text x="{txA(xiao_x+xiao_w/2):.2f}" y="{tyA(xiao_y+xiao_l+rail_gap+rail_w)+14:.2f}" '
        f'text-anchor="middle" class="lbl">XIAO ribs {rail_w:.1f} mm W (MASK seat)</text>'
    )

    # Battery bay & SPINE 503048 outline
    out.append(
        f'<rect x="{txA(bat_x):.2f}" y="{tyA(bat_y):.2f}" width="{bat_w*sA:.2f}" height="{bat_h*sA:.2f}" class="guide-amber"/>'
    )
    out.append(
        f'<rect x="{txA(sp_x):.2f}" y="{tyA(sp_y):.2f}" width="{sp_w*sA:.2f}" height="{sp_h*sA:.2f}" '
        'fill="none" stroke="#92400e" stroke-width="1.2" stroke-dasharray="4,3"/>'
    )
    out.append(
        f'<text x="{txA(bat_x+bat_w/2):.2f}" y="{tyA(bat_y+bat_h/2)-4:.2f}" text-anchor="middle" class="lbl-b">BATTERY BAY 66x38</text>'
    )
    out.append(
        f'<text x="{txA(bat_x+bat_w/2):.2f}" y="{tyA(bat_y+bat_h/2)+11:.2f}" text-anchor="middle" class="lbl">SPINE 503048 (50x30.5) / MASK floor</text>'
    )

    # USB-C throat masking highlight on rear wall
    out.append(
        f'<rect x="{txA(usb_x-usb_w/2):.2f}" y="{tyA(out_lo[1]):.2f}" '
        f'width="{usb_w*sA:.2f}" height="{wall*sA:.2f}" class="mask-zone"/>'
    )
    out.append(
        f'<text x="{txA(usb_x):.2f}" y="{tyA(out_lo[1])-26:.2f}" text-anchor="middle" class="lbl-red">'
        f'MASK: USB-C THROAT ({usb_w:.2f} x {usb_h:.2f})</text>'
    )
    out.append(
        f'<line x1="{txA(usb_x):.2f}" y1="{tyA(out_lo[1])-22:.2f}" x2="{txA(usb_x):.2f}" y2="{tyA(out_lo[1])-2:.2f}" '
        'stroke="#dc2626" stroke-width="1.2" marker-end="url(#arr)"/>'
    )

    # Bosses H1..H4 with red masking rings
    label_offsets = {
        1: (18, 18),
        2: (-106, 18),
        3: (18, -14),
        4: (-106, -14),
    }
    for i, (bx, by) in enumerate(mounts, 1):
        cx, cy = txA(bx), tyA(by)
        out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{boss_d/2*sA:.2f}" class="mask-zone"/>')
        out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{collar_d/2*sA:.2f}" fill="none" stroke="#991b1b" stroke-width="1.1"/>')
        out.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{insert_d/2*sA:.2f}" fill="#ffffff" stroke="#dc2626" stroke-width="1.2"/>')
        dx, dy = label_offsets[i]
        out.append(f'<text x="{cx+dx:.2f}" y="{cy+dy:.2f}" class="lbl-red">H{i} ({bx:.1f},{by:.1f})</text>')

    # Outer width & depth dimension lines
    y_dim_bot = tyA(out_hi[1]) + 28
    out.append(
        f'<line x1="{txA(out_lo[0]):.2f}" y1="{y_dim_bot:.2f}" x2="{txA(out_hi[0]):.2f}" y2="{y_dim_bot:.2f}" '
        'class="dim" marker-start="url(#arr)" marker-end="url(#arr)"/>'
    )
    out.append(
        f'<text x="{(txA(out_lo[0])+txA(out_hi[0]))/2:.2f}" y="{y_dim_bot+16:.2f}" text-anchor="middle" class="lbl-b">'
        f'Raw {raw_w:.2f} mm (Inner {in_w:.2f} mm / Painted Nom. {fin_w:.2f} mm)</text>'
    )
    x_dim_r = txA(out_hi[0]) + 28
    out.append(
        f'<line x1="{x_dim_r:.2f}" y1="{tyA(out_lo[1]):.2f}" x2="{x_dim_r:.2f}" y2="{tyA(out_hi[1]):.2f}" '
        'class="dim" marker-start="url(#arr)" marker-end="url(#arr)"/>'
    )
    out.append(
        f'<text x="{x_dim_r+14:.2f}" y="{(tyA(out_lo[1])+tyA(out_hi[1]))/2:.2f}" '
        f'transform="rotate(90 {x_dim_r+14:.2f} {(tyA(out_lo[1])+tyA(out_hi[1]))/2:.2f})" '
        f'text-anchor="middle" class="lbl-b">Raw {raw_d:.2f} mm (Inner {in_d:.2f})</text>'
    )

    # =====================================================================
    # VIEW B: REAR ELEVATION (USB-C) - x=20..920, y=524..720
    # =====================================================================
    out.append('<rect x="20" y="524" width="900" height="196" rx="6" class="panel"/>')
    out.append('<text x="38" y="548" class="sec">B. REAR VIEW (USB-C APERTURE &amp; PAINT BOUNDARY)</text>')
    sB = 3.05
    oxB = 72.0 - out_lo[0] * sB
    yB_bot = 684.0
    out.append(
        f'<rect x="{oxB+out_lo[0]*sB:.2f}" y="{yB_bot-lip*sB:.2f}" width="{raw_w*sB:.2f}" height="{lip*sB:.2f}" class="case-out"/>'
    )
    # Top chamfer line
    out.append(
        f'<line x1="{oxB+out_lo[0]*sB:.2f}" y1="{yB_bot-(lip-chamfer)*sB:.2f}" '
        f'x2="{oxB+out_hi[0]*sB:.2f}" y2="{yB_bot-(lip-chamfer)*sB:.2f}" stroke="#64748b" stroke-width="1"/>'
    )
    # USB-C outer chamfer + throat
    ux_c = oxB + usb_x * sB
    uz_c = yB_bot - usb_z * sB
    cw_px = (usb_w + 2 * usb_ch) * sB
    ch_px = (usb_h + 2 * usb_ch) * sB
    out.append(
        f'<rect x="{ux_c-cw_px/2:.2f}" y="{uz_c-ch_px/2:.2f}" width="{cw_px:.2f}" height="{ch_px:.2f}" '
        f'rx="{ch_px/2:.2f}" fill="#fee2e2" stroke="#dc2626" stroke-width="1.2"/>'
    )
    tw_px, th_px = usb_w * sB, usb_h * sB
    out.append(
        f'<rect x="{ux_c-tw_px/2:.2f}" y="{uz_c-th_px/2:.2f}" width="{tw_px:.2f}" height="{th_px:.2f}" '
        f'rx="{th_px/2:.2f}" fill="#ffffff" stroke="#0f172a" stroke-width="1.4"/>'
    )
    out.append(
        f'<text x="{ux_c:.2f}" y="{yB_bot-lip*sB-12:.2f}" text-anchor="middle" class="lbl-red">'
        f'USB-C Center X={usb_x:.1f}, Z={usb_z:.1f} | Throat {usb_w:.2f} x {usb_h:.2f} (C{usb_ch:.2f}) — MASK THROAT WALLS</text>'
    )
    out.append(
        f'<line x1="{ux_c:.2f}" y1="{yB_bot-lip*sB-8:.2f}" x2="{ux_c:.2f}" y2="{uz_c-ch_px/2-3:.2f}" '
        'stroke="#dc2626" stroke-width="1.1" marker-end="url(#arr)"/>'
    )
    # Height dimension (fits cleanly inside right edge x=920)
    xB_r = oxB + out_hi[0] * sB + 18
    out.append(
        f'<line x1="{xB_r:.2f}" y1="{yB_bot-lip*sB:.2f}" x2="{xB_r:.2f}" y2="{yB_bot:.2f}" '
        'class="dim" marker-start="url(#arr)" marker-end="url(#arr)"/>'
    )
    out.append(
        f'<text x="{xB_r+8:.2f}" y="{yB_bot-lip*sB/2-1:.2f}" class="lbl-b">H={lip:.2f} mm</text>'
    )
    out.append(
        f'<text x="{xB_r+8:.2f}" y="{yB_bot-lip*sB/2+14:.2f}" class="lbl">(Nom. {fin_h:.2f})</text>'
    )

    # =====================================================================
    # VIEW C: SECTION DETAIL — USB-C REAR WALL (x=936..1380, y=88..400)
    # =====================================================================
    out.append('<rect x="936" y="88" width="444" height="312" rx="6" class="panel"/>')
    out.append('<text x="954" y="112" class="sec">C. SECTION DETAIL: USB-C WALL (X=114.3)</text>')
    out.append('<text x="954" y="128" class="sub">Verifies min rear wall &gt;0.8 mm (9600 Resin) &amp; plug reach</text>')

    # Scale: Y from 0 to 5.5 mm (left=outside face, right=inside), Z from 3.0 to 12.0 mm
    sC = 20.0
    oxC = 1020.0
    ozC = 360.0

    def cyC(y_from_out: float) -> float:
        return oxC + y_from_out * sC

    def czC(z: float) -> float:
        return ozC - (z - 2.8) * sC

    z_bot_view = 3.0
    z_top_view = 12.0
    z_rel_lo = usb_z - usb_rel_h / 2  # 4.8
    z_rel_hi = usb_z + usb_rel_h / 2  # 10.8
    z_win_lo = usb_z - usb_h / 2      # 5.6
    z_win_hi = usb_z + usb_h / 2      # 10.0
    z_ch_lo = z_win_lo - usb_ch       # 5.25
    z_ch_hi = z_win_hi + usb_ch       # 10.35

    upper_pts = [
        (0, z_top_view),
        (wall, z_top_view),
        (wall, z_rel_hi),
        (usb_web, z_rel_hi),
        (usb_web, z_win_hi),
        (usb_ch, z_win_hi),
        (0, z_ch_hi),
    ]
    lower_wall_pts = [
        (0, z_bot_view),
        (wall + 2.4, z_bot_view),
        (wall + 2.4, floor),
        (wall, floor),
        (wall, z_rel_lo),
        (usb_web, z_rel_lo),
        (usb_web, z_win_lo),
        (usb_ch, z_win_lo),
        (0, z_ch_lo),
    ]
    for pts in (upper_pts, lower_wall_pts):
        pstr = " ".join(f"{cyC(yy):.2f},{czC(zz):.2f}" for yy, zz in pts)
        out.append(f'<polygon points="{pstr}" class="cut"/>')

    # USB-C metal shell & XIAO PCB reference guides
    out.append(
        f'<rect x="{cyC(usb_rec):.2f}" y="{czC(usb_z+1.45):.2f}" '
        f'width="{(overhang+1.0)*sC:.2f}" height="{2.9*sC:.2f}" fill="#cbd5e1" stroke="#475569" stroke-width="1"/>'
    )
    out.append(
        f'<rect x="{cyC(usb_rec+overhang):.2f}" y="{czC(9.6):.2f}" '
        f'width="{4.0*sC:.2f}" height="{4.5*sC:.2f}" class="guide-blue"/>'
    )
    out.append(
        f'<text x="{cyC(usb_rec+overhang+2.0):.2f}" y="{czC(7.35):.2f}" text-anchor="middle" class="lbl-b">XIAO</text>'
    )

    # Highlight minimum wall thickness (usb_ch .. usb_web) with clear leader to the right
    y_mw = czC(z_win_hi) + 10
    out.append(
        f'<line x1="{cyC(usb_ch):.2f}" y1="{y_mw:.2f}" x2="{cyC(usb_web):.2f}" y2="{y_mw:.2f}" '
        'stroke="#dc2626" stroke-width="2" marker-start="url(#arr)" marker-end="url(#arr)"/>'
    )
    out.append(
        f'<line x1="{cyC(usb_web):.2f}" y1="{y_mw:.2f}" x2="1172" y2="{czC(10.6):.2f}" '
        'stroke="#dc2626" stroke-width="1.1" stroke-dasharray="3,2"/>'
    )
    out.append(
        f'<text x="1176" y="{czC(10.8):.2f}" class="lbl-red">MIN WALL {usb_min_wall:.2f} mm</text>'
    )
    out.append(
        f'<text x="1176" y="{czC(10.8)+14:.2f}" class="lbl">(STL scan 1.020 mm &gt;0.8)</text>'
    )
    # Wall total dimension cleanly below subtitle
    out.append(
        f'<line x1="{cyC(0):.2f}" y1="{czC(z_top_view)-12:.2f}" x2="{cyC(wall):.2f}" y2="{czC(z_top_view)-12:.2f}" '
        'class="dim" marker-start="url(#arr)" marker-end="url(#arr)"/>'
    )
    out.append(
        f'<text x="{cyC(wall/2):.2f}" y="{czC(z_top_view)-17:.2f}" text-anchor="middle" class="lbl-b">Wall {wall:.2f} mm</text>'
    )
    out.append(
        f'<text x="954" y="384" class="lbl">Recess raw {usb_rec:.2f} | Worst-case engagement {eng_worst:.2f} mm (&gt;=5.50)</text>'
    )

    # =====================================================================
    # VIEW D: SECTION DETAIL — M2 BOSS & MASKING (x=936..1380, y=416..720)
    # =====================================================================
    out.append('<rect x="936" y="416" width="444" height="304" rx="6" class="panel"/>')
    out.append('<text x="954" y="440" class="sec">D. SECTION DETAIL: M2 BOSS H1–H4 (4 PLACES)</text>')
    out.append('<text x="954" y="456" class="sub">Collar radial wall 0.90 mm (&gt;0.8 mm). Mask bore, collar &amp; seat.</text>')

    sD = 19.0
    cxD = 1126.0
    zD0 = 696.0

    def xd(r_mm: float) -> float:
        return cxD + r_mm * sD

    def zd(z_mm: float) -> float:
        return zD0 - (z_mm - 2.5) * sD

    seat_z = pcb_under - washer_h  # 12.35
    bore_bot = pcb_under - insert_depth  # 9.40
    # Single continuous boss cross-section polygon (clean CAD hatching without center seam)
    boss_poly = [
        (-5.8, 2.8),
        (-5.8, floor),
        (-boss_root_d / 2, floor),
        (-boss_d / 2, floor + 1.3),
        (-boss_d / 2, seat_z),
        (-collar_d / 2, seat_z),
        (-collar_d / 2, pcb_under),
        (-insert_d / 2, pcb_under),
        (-insert_d / 2, bore_bot),
        (insert_d / 2, bore_bot),
        (insert_d / 2, pcb_under),
        (collar_d / 2, pcb_under),
        (collar_d / 2, seat_z),
        (boss_d / 2, seat_z),
        (boss_d / 2, floor + 1.3),
        (boss_root_d / 2, floor),
        (5.8, floor),
        (5.8, 2.8),
    ]
    pstr = " ".join(f"{xd(xx):.2f},{zd(zz):.2f}" for xx, zz in boss_poly)
    out.append(f'<polygon points="{pstr}" class="cut"/>')
    # Centerline (dash-dot)
    out.append(
        f'<line x1="{xd(0):.2f}" y1="{zd(pcb_under+0.6):.2f}" x2="{xd(0):.2f}" y2="{zd(2.6):.2f}" '
        'stroke="#64748b" stroke-width="1" stroke-dasharray="8,3,2,3"/>'
    )

    # Red masking lines on bore walls, collar top, washer seat
    out.append(
        f'<rect x="{xd(-insert_d/2):.2f}" y="{zd(pcb_under):.2f}" '
        f'width="{insert_d*sD:.2f}" height="{insert_depth*sD:.2f}" class="mask-zone"/>'
    )
    out.append(
        f'<line x1="{xd(-boss_d/2):.2f}" y1="{zd(seat_z)-2:.2f}" x2="{xd(-collar_d/2):.2f}" y2="{zd(seat_z)-2:.2f}" '
        'stroke="#dc2626" stroke-width="3.2"/>'
    )
    out.append(
        f'<line x1="{xd(collar_d/2):.2f}" y1="{zd(seat_z)-2:.2f}" x2="{xd(boss_d/2):.2f}" y2="{zd(seat_z)-2:.2f}" '
        'stroke="#dc2626" stroke-width="3.2"/>'
    )
    out.append(
        f'<line x1="{xd(-collar_d/2):.2f}" y1="{zd(pcb_under)-2:.2f}" x2="{xd(collar_d/2):.2f}" y2="{zd(pcb_under)-2:.2f}" '
        'stroke="#dc2626" stroke-width="3.2"/>'
    )
    # Callouts
    out.append(f'<text x="{xd(0):.2f}" y="{zd(pcb_under)-14:.2f}" text-anchor="middle" class="lbl-red">MASK: Ø{insert_d:.1f} x {insert_depth:.1f} BORE + Ø{collar_d:.1f} COLLAR + Ø{boss_d:.1f} SEAT</text>')
    out.append(f'<text x="{xd(boss_d/2)+12:.2f}" y="{zd(pcb_under)+4:.2f}" class="lbl-b">Collar Ø{collar_d:.2f} (wall {collar_wall:.2f})</text>')
    out.append(f'<text x="{xd(boss_d/2)+12:.2f}" y="{zd(seat_z)+16:.2f}" class="lbl">Seat Ø{boss_d:.2f} (step {washer_h:.2f})</text>')
    out.append(f'<text x="{xd(boss_d/2)+12:.2f}" y="{zd(bore_bot)+4:.2f}" class="lbl">PCB under Z={pcb_under:.1f}</text>')
    out.append(f'<text x="{xd(-boss_root_d/2)-10:.2f}" y="{zd(floor)-6:.2f}" text-anchor="end" class="lbl">Root Ø{boss_root_d:.1f}</text>')

    # =====================================================================
    # FOOTER: FACTORY SPEC & COORDINATE TABLE (x=20..1380, y=736..942)
    # =====================================================================
    out.append('<rect x="20" y="736" width="1360" height="206" rx="6" class="panel"/>')
    out.append('<text x="38" y="760" class="sec">E. JLC3DP FACTORY INSTRUCTIONS, MASKING SCHEDULE &amp; TOLERANCE SUMMARY</text>')

    notes_left = [
        "1. MASKING (NO PAINT): H1–H4 Ø3.20 mm blind bores (depth 3.40 mm), Ø5.00 mm collar tops, and Ø7.00 mm washer seats.",
        "2. MASKING (NO PAINT): USB-C capsule throat inner walls (10.40 x 4.40 mm). Confirm exterior chamfer (C0.35) paint edge on 2D proof.",
        "3. MASKING (ADHESIVE SEATS): XIAO bottom floor seat and 66x38 mm battery bay floor (confirm whether Interior is masked / Exterior-Only).",
        "4. HANGER POINT: Place paint hanger inside cavity on non-mating floor (X=22..84, Y=18..60 mm). Confirm mark size &amp; position on 2D proof.",
        "5. PCB MATING FIT: Confirm inner perimeter (232.80 x 80.40 mm) coating state; worst-case 0.20 mm/side paint + -0.3% SLA leaves 0.90 mm.",
    ]
    for idx, line in enumerate(notes_left):
        out.append(f'<text x="38" y="{784 + idx*21}" class="lbl">{line}</text>')

    out.append('<line x1="38" y1="888" x2="1360" y2="888" stroke="#cbd5e1" stroke-width="1"/>')
    out.append(
        '<text x="38" y="908" class="lbl-b">COORDINATES &amp; VERIFIED MARGINS: '
        f'H1(2.0,0.5) H2(211.5,0.5) H3(1.0,75.5) H4(210.5,75.5) | '
        f'USB X={usb_x:.1f}, Z={usb_z:.1f} | Min Wall: USB 1.02 mm, Collar {collar_wall:.2f} mm, Ribs {rail_w:.2f} mm (all &gt;0.80 mm)</text>'
    )
    out.append(
        '<text x="38" y="928" class="lbl">PCB M2 Mounting Slots: 4x 2.80 x 2.30 mm NPTH oval (absorbs ±0.3% SLA pitch tolerance) | '
        'Approval Gate: Verify 2D factory proof, actual paint film thickness, and physical plug/PCB/M2 fit before mass order.</text>'
    )

    out.append("</svg>\n")
    OUT_SVG.write_text("\n".join(out), encoding="utf-8")
    print(f"Wrote {OUT_SVG} ({OUT_SVG.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
