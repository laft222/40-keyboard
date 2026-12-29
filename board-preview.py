"""Generate a scaled placement preview and KiCad placement guide."""
import csv
from html import escape
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent
OUTLINE = (-1, -1, 229.6, 77.2)
MOUNTS = ((7.5, 2.75), (221.1, 2.75), (7.5, 73.45), (216.35, 73.45))
ZONES = (
    (105.4, -3.40, 17.8, 21, "XIAO underside*", "#66d4f2"),
    (104.4, 14, 19.8, 6, "RF reserve*", "#ffa970"),
    (143, 19, 66, 38, "LiPo underside*", "#f6d176"),
)



def rect(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def label(x, y, value, size=3, color="#dce9e7"):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}">{escape(value)}</text>'


def uid(name):
    return uuid5(NAMESPACE_URL, "keyboard40/mechanical-outline/" + name)


def main():
    with (ROOT / "switch-centers.csv").open(encoding="utf-8") as file:
        switches = list(csv.DictReader(file))
    x0, y0, x1, y1 = OUTLINE
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1260" height="740" viewBox="-15 -45 260 153"><rect x="-15" y="-45" width="260" height="153" fill="#101b22"/><g font-family="DejaVu Sans,sans-serif">']
    svg += [label(-3, -34, "44-key PCB / compact placement study", 6),
            label(-3, -28, "230.6 × 78.2 mm PCB · XIAO and LiPo below the key field", 3.2),
            rect(x0, y0, x1 - x0, y1 - y0, "#173f37", 'rx="2" stroke="#80c6ac" stroke-width="0.4"')]
    pcb = (ROOT / "switch-layout-draft.kicad_pcb").read_text(encoding="utf-8").rstrip()
    pcb = pcb[:-1].replace('(44 "Edge.Cuts" user)', '(41 "Cmts.User" user "User.Comments") (44 "Edge.Cuts" user)')
    guides = []

    def guide_box(name, x, y, w, h):
        guides.append(f'(gr_rect (start {x+20:.4f} {y+20:.4f}) (end {x+w+20:.4f} {y+h+20:.4f}) '
                      f'(stroke (width 0.2) (type dash)) (fill none) (layer "Cmts.User") (uuid "{uid(name)}"))')

    guide_box("board-envelope", x0, y0, x1 - x0, y1 - y0)
    for x, y, w, h, name, color in ZONES:
        svg += [rect(x, y, w, h, color, 'rx="0.75" opacity="0.82"'),
                label(x + 1, y + min(4, h - 1), name, 2.5, "#102425")]
        guide_box(name, x, y, w, h)
        guides.append(f'(gr_text "{name}" (at {x+w/2+20:.4f} {y+h/2+20:.4f}) (layer "Cmts.User") '
                      f'(uuid "{uid(name + "-label")}") (effects (font (size 1 1) (thickness 0.15))))')
    for index, (x, y) in enumerate(MOUNTS):
        svg.append(f'<circle cx="{x}" cy="{y}" r="1.1" fill="#101b22" stroke="#eef3e1" stroke-width="0.35"/>')
        guides.append(f'(gr_circle (center {x+20:.4f} {y+20:.4f}) (end {x+21.1:.4f} {y+20:.4f}) '
                      f'(stroke (width 0.15) (type solid)) (fill none) (layer "Cmts.User") (uuid "{uid(f"mount-{index}")}"))')
    for sw in switches:
        x, y = float(sw["x_mm"]), float(sw["y_mm"])
        w = float(sw["width_u"]) * 19.05
        svg += [rect(x - w/2 + .45, y - 9.075, w - .9, 18.15, "#245348", 'rx="1" stroke="#5d8b75" stroke-width="0.2"'),
                f'<circle cx="{x}" cy="{y}" r="0.8" fill="#e3bc79"/>',
                label(x - w/2 + 1.7, y - 3.4, sw["key"], 2.85),
                label(x - w/2 + 1.7, y + 6.6, sw["ref"], 2.2, "#9dbbbb")]
        if sw["key"] in {"Space", "Fn1"}:
            svg.append(label(x + 2, y + 6.6, "2u stab", 2.3, "#f6d176"))
    for x, y, w, h, name, color in ZONES:
        svg.append(rect(x, y, w, h, "none", f'stroke="{color}" stroke-width="0.55" stroke-dasharray="1.2,0.8"'))
    svg += [label(101.5, -5, "XIAO below", 2.7, "#66d4f2"),
            label(161, 57, "LiPo below", 2.7, "#f6d176")]
    svg += [label(-3, 89, "Gold dots = switch centers   |   White circles = M2 mount candidates", 3),
            label(-3, 94, "* RF and battery allocation are provisional. Battery is below the PCB.", 3),
            label(-3, 99, "Placement drawing only. No copper, holes or fabrication outline released.", 3), "</g></svg>"]
    (ROOT / "board-preview.svg").write_text("\n".join(svg) + "\n", encoding="utf-8")
    (ROOT / "board-placement-study.kicad_pcb").write_text(pcb + "\n".join(guides) + "\n)\n", encoding="utf-8")


if __name__ == "__main__":
    main()
