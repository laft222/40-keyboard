"""Generate the mechanical switch-center draft and provisional matrix map."""
import csv
from decimal import Decimal
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

PITCH = Decimal("19.05")
ROWS = (
    tuple((key, "1") for key in "Esc Q W E R T Y U I O P BS".split()),
    (("Tab", "1.25"),) + tuple((key, "1") for key in "A S D F G H J K L".split())
    + (("Enter", "1.75"),),
    (("LShift", "1.75"),) + tuple((key, "1") for key in "Z X C V B N M".split())
    + (("RShift", "1.25"), ("Up", "1"), ("Fn2", "1")),
    tuple((key, "1") for key in ("Ctrl", "Win", "Alt", "Muhenkan"))
    + (("Space", "2"), ("Fn1", "2"))
    + tuple((key, "1") for key in ("Henkan", "Left", "Down", "Right")),
)


def uid(name):
    return uuid5(NAMESPACE_URL, "keyboard40/layout-draft/" + name)


def main():
    out = Path(__file__).resolve().parent
    records = []
    drawings = []
    for row_index, row in enumerate(ROWS):
        x = Decimal(0)
        half_slots = [0, 0]
        for key, width in row:
            units = Decimal(width)
            ref = f"SW{len(records) + 1}"
            mx = (x + units / 2) * PITCH
            my = (Decimal(row_index) + Decimal("0.5")) * PITCH
            half = int(mx >= 6 * PITCH)
            matrix_row = half_slots[half]
            matrix_col = 2 * row_index + half
            half_slots[half] += 1
            records.append((ref, key, row_index + 1, width, mx, my, matrix_row, matrix_col))
            # Offset the drawing on the canvas. CSV remains relative to the key field.
            dx, dy = mx + 20, my + 20
            left = x * PITCH + 20
            top = row_index * PITCH + 20
            drawings.append(
                f'(gr_rect (start {left + Decimal("0.3")} {top + Decimal("0.3")}) '
                f'(end {left + units * PITCH - Decimal("0.3")} {top + PITCH - Decimal("0.3")}) '
                f'(stroke (width 0.15) (type solid)) (fill none) (layer "Dwgs.User") (uuid "{uid(ref + "-cell")}"))'
            )
            for label, label_x, label_y in ((key, dx, dy - 3), ("+", dx, dy)):
                drawings.append(
                    f'(gr_text "{label}" (at {label_x} {label_y}) (layer "Dwgs.User") '
                    f'(uuid "{uid(ref + label)}") (effects (font (size 1.2 1.2) (thickness 0.18))))'
                )
            x += units
        assert x == 12
        assert max(half_slots) <= 6
    assert len(records) == 44
    assert len({record[-2:] for record in records}) == 44
    assert next(r[4] for r in records if r[1] == "Up") == next(r[4] for r in records if r[1] == "Down")
    with (out / "switch-centers.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(("ref", "key", "physical_row", "width_u", "x_mm", "y_mm", "candidate_matrix_row", "candidate_matrix_col"))
        writer.writerows(records)
    board = '''(kicad_pcb (version 20241229) (generator "keyboard40_layout")
  (general (thickness 1.6))
  (paper "A4")
  (layers (0 "F.Cu" signal) (31 "B.Cu" signal) (40 "Dwgs.User" user "User.Drawings") (44 "Edge.Cuts" user))
  (setup (pad_to_mask_clearance 0))
'''
    (out / "switch-layout-draft.kicad_pcb").write_text(board + "\n".join(drawings) + "\n)\n", encoding="utf-8")


if __name__ == "__main__":
    main()
