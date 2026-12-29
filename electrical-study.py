"""Write a KiCad schematic for the 44-key matrix topology review."""
import csv
import re
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

ROOT = Path(__file__).resolve().parent
LIB = Path("/usr/share/kicad/symbols")


def uid(name):
    return str(uuid5(NAMESPACE_URL, "keyboard40/matrix-study/" + name))


def stock_symbol(library, name):
    source = (LIB / (library + ".kicad_sym")).read_text(encoding="utf-8")
    start = source.index(f'\n\t(symbol "{name}"') + 2
    end = source.index("\n\t)", start) + 3
    return source[start:end].replace(f'(symbol "{name}"', f'(symbol "{library}:{name}"', 1)


def main():
    entries = list(csv.DictReader((ROOT / "switch-centers.csv").open(encoding="utf-8")))
    project = "matrix-study"
    page = uid("root")
    content = [
        f'(kicad_sch (version 20250114) (generator "keyboard40") (uuid "{page}") (paper "A3")',
        '(title_block (title "Keyboard40 / provisional 6 x 8 matrix") (rev "A-study"))',
        '(lib_symbols ' + stock_symbol("Switch", "SW_Push") + stock_symbol("Device", "D") + ')',
    ]
    effect = '(effects (font (size 1.27 1.27)))'
    for i, entry in enumerate(entries):
        x = 35.56 + 91.44 * (i % 4)
        y = 25.4 + 22.86 * (i // 4)
        sw = entry["ref"]
        diode = f"D{i + 1}"
        labels = [(f'R{entry["candidate_matrix_row"]}', x - 15.24),
                  (f'C{entry["candidate_matrix_col"]}', x + 29.21)]
        for label, label_x in labels:
            content.append(f'(label "{label}" (at {label_x:.2f} {y:.2f} 0) {effect} (uuid "{uid(sw + label)}"))')
        for n, (a, b) in enumerate(((x-15.24, x-5.08), (x+5.08, x+11.43), (x+19.05, x+29.21))):
            content.append(f'(wire (pts (xy {a:.2f} {y:.2f}) (xy {b:.2f} {y:.2f})) '
                           f'(stroke (width 0) (type default)) (uuid "{uid(sw + "wire" + str(n))}"))')
        for ref, value, lib_id, px, angle in ((sw, entry["key"], "Switch:SW_Push", x, 0),
                                              (diode, "B5819W?", "Device:D", x+15.24, 180)):
            assert re.fullmatch(r"[A-Za-z0-9?]+", value)
            content.append(
                f'(symbol (lib_id "{lib_id}") (at {px:.2f} {y:.2f} {angle}) (unit 1) '
                f'(in_bom yes) (on_board yes) (dnp no) (uuid "{uid(ref)}") '
                f'(property "Reference" "{ref}" (at {px:.2f} {y-5.08:.2f} 0) {effect}) '
                f'(property "Value" "{value}" (at {px:.2f} {y+3.81:.2f} 0) {effect}) '
                f'(instances (project "{project}" (path "/{page}" (reference "{ref}") (unit 1)))))'
            )
    content.append(f'(sheet_instances (path "/" (page "1")))')
    (ROOT / f"{project}.kicad_sch").write_text("\n".join(content) + "\n)\n", encoding="utf-8")


if __name__ == "__main__":
    main()
