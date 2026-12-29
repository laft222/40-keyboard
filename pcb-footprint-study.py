"""Overlay reference Choc V2 socket geometry for clearance review only."""
import csv
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent
LAYER = "Eco1.User"
STUDY = (
    ("boss", 0, 0, 5.0),
    ("contact1", 5, 3.75, 3.0),
    ("contact2", 0, 5.95, 3.0),
    ("locating", -5, -5.15, 1.6),
)
PADS = (("socket1", 8.245, 3.75, 2.65, 2.60),
        ("socket2", -3.245, 5.95, 2.65, 2.60),
        ("diode-reserve", 0, -7.3, 4.4, 2.4))


def uid(name):
    return uuid5(NAMESPACE_URL, "keyboard40/pcb-footprint-study/" + name)


def main():
    with (ROOT / "switch-centers.csv").open(encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    board = (ROOT / "board-placement-study.kicad_pcb").read_text(encoding="utf-8").rstrip()
    board = board[:-1].replace('(44 "Edge.Cuts" user)', '(42 "Eco1.User" user "User.Eco1") (44 "Edge.Cuts" user)')
    graphics = []
    for row in rows:
        x, y = float(row["x_mm"]) + 20, float(row["y_mm"]) + 20
        for name, dx, dy, diameter in STUDY:
            cx, cy = x + dx, y + dy
            graphics.append(f'(gr_circle (center {cx:.4f} {cy:.4f}) (end {cx+diameter/2:.4f} {cy:.4f}) '
                            f'(stroke (width 0.15) (type solid)) (fill none) (layer "{LAYER}") (uuid "{uid(row["ref"]+name)}"))')
        for name, dx, dy, width, height in PADS:
            cx, cy = x + dx, y + dy
            graphics.append(f'(gr_rect (start {cx-width/2:.4f} {cy-height/2:.4f}) (end {cx+width/2:.4f} {cy+height/2:.4f}) '
                            f'(stroke (width 0.15) (type dash)) (fill none) (layer "{LAYER}") (uuid "{uid(row["ref"]+name)}"))')
    assert len(graphics) == 44 * (len(STUDY) + len(PADS))
    (ROOT / "pcb-footprint-study.kicad_pcb").write_text(board + "\n".join(graphics) + "\n)\n", encoding="utf-8")


if __name__ == "__main__":
    main()
