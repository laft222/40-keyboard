"""Write a KiCad schematic for the 44-key matrix topology review."""
import csv
import re
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

from controller_interface import HARNESS, SIGNALS

ROOT = Path(__file__).resolve().parent
LIB = Path("/usr/share/kicad/symbols")


def uid(name):
    return str(uuid5(NAMESPACE_URL, "keyboard40/matrix-study/" + name))


def stock_symbol(library, name):
    source = (LIB / (library + ".kicad_sym")).read_text(encoding="utf-8")
    start = source.index(f'\n\t(symbol "{name}"') + 2
    end = source.index("\n\t)", start) + 3
    return source[start:end].replace(f'(symbol "{name}"', f'(symbol "{library}:{name}"', 1)



def module_pins():
    # Seeed Plus pinout. Coordinates are local to the schematic symbol.
    for i, signal in enumerate(SIGNALS):
        yield f"D{i}", 12.70, 17.78 - 2.54*i, 180, signal
    yield "BAT+", -12.70, 12.70, 0, "BAT_1S"
    yield "BAT-", -12.70, 10.16, 0, "GND"
    yield "GND", -12.70, 7.62, 0, "GND"


def module_symbol():
    sections = [
        '(symbol "Keyboard40:XIAO_nRF52840_Plus" (pin_names (offset 0.5)) '
        '(in_bom yes) (on_board yes) '
        '(property "Reference" "U" (at 0 22.86 0) (effects (font (size 1.27 1.27)))) '
        '(property "Value" "XIAO nRF52840 Plus" (at 0 -19.05 0) (effects (font (size 1.27 1.27)))) '
        '(symbol "XIAO_nRF52840_Plus_0_1" (rectangle (start -10.16 20.32) (end 10.16 -17.78) '
        '(stroke (width 0) (type default)) (fill (type background)))) '
        '(symbol "XIAO_nRF52840_Plus_1_1"'
    ]
    for name, x, y, angle, _ in module_pins():
        sections.append(f'(pin passive line (at {x:.2f} {y:.2f} {angle}) (length 2.54) '
                        f'(name "{name}" (effects (font (size 1 1)))) '
                        f'(number "{name}" (effects (font (size 0.85 0.85)))))')
    return "\n".join(sections) + "))"


def power_and_controller(page, project, effect):
    x, y = 388.62, 73.66
    xj, yj = 345.44, 43.18
    parts = [
        f'(symbol (lib_id "Keyboard40:XIAO_nRF52840_Plus") (at {x} {y} 0) (unit 1) '
        f'(in_bom yes) (on_board no) (dnp no) (uuid "{uid("U1")}") '
        f'(property "Reference" "U1" (at {x} {y-22.86:.2f} 0) {effect}) '
        f'(property "Value" "XIAO nRF52840 Plus" (at {x} {y+19.05:.2f} 0) {effect}) '
        f'(instances (project "{project}" (path "/{page}" (reference "U1") (unit 1)))))',
        f'(symbol (lib_id "Connector_Generic:Conn_01x02") (at {xj} {yj} 0) (unit 1) '
        f'(in_bom yes) (on_board no) (dnp no) (uuid "{uid("J1")}") '
        f'(property "Reference" "J1" (at {xj} {yj-5.08:.2f} 0) {effect}) '
        f'(property "Value" "503048 PCM 1S battery interface" (at {xj+17.78:.2f} {yj-9:.2f} 0) {effect}) '
        f'(instances (project "{project}" (path "/{page}" (reference "J1") (unit 1)))))'
    ]
    for name, dx, dy, _, net in module_pins():
        p, py = x+dx, y-dy
        end = p+5.08 if dx > 0 else p-5.08
        parts.append(f'(wire (pts (xy {p:.2f} {py:.2f}) (xy {end:.2f} {py:.2f})) '
                     f'(stroke (width 0) (type default)) (uuid "{uid("Uwire"+name)}"))')
        parts.append(f'(label "{net}" (at {end:.2f} {py:.2f} 0) {effect} (uuid "{uid("Ulabel"+name)}"))')
    for i, net in enumerate(("BAT_1S", "GND")):
        py = yj+2.54*i
        parts.append(f'(wire (pts (xy {xj-5.08:.2f} {py:.2f}) (xy {xj-10.16:.2f} {py:.2f})) '
                     f'(stroke (width 0) (type default)) (uuid "{uid("Jwire"+net)}"))')
        parts.append(f'(label "{net}" (at {xj-10.16:.2f} {py:.2f} 0) {effect} (uuid "{uid("Jlabel"+net)}"))')
    xp, yp = 388.62, 139.70
    parts.append(
        f'(symbol (lib_id "Connector_Generic:Conn_01x15") (at {xp} {yp} 0) (unit 1) '
        f'(in_bom no) (on_board yes) (dnp no) (uuid "{uid("J2")}") '
        f'(property "Reference" "J2" (at {xp} {yp-22.86:.2f} 0) {effect}) '
        f'(property "Value" "Matrix solder pads" (at {xp} {yp+22.86:.2f} 0) {effect}) '
        f'(instances (project "{project}" (path "/{page}" (reference "J2") (unit 1)))))'
    )
    for i, net in enumerate(HARNESS):
        py = yp-17.78+2.54*i
        parts.append(f'(wire (pts (xy {xp-5.08:.2f} {py:.2f}) (xy {xp-10.16:.2f} {py:.2f})) '
                     f'(stroke (width 0) (type default)) (uuid "{uid("J2wire"+net)}"))')
        parts.append(f'(label "{net}" (at {xp-10.16:.2f} {py:.2f} 0) {effect} (uuid "{uid("J2label"+net)}"))')
    return parts

def main():
    entries = list(csv.DictReader((ROOT / "switch-centers.csv").open(encoding="utf-8")))
    project = "matrix-study"
    page = uid("root")
    content = [
        f'(kicad_sch (version 20250114) (generator "keyboard40") (uuid "{page}") (paper "A2")',
        '(title_block (title "Keyboard40 / provisional 6 x 8 matrix") (rev "A-study"))',
        '(lib_symbols ' + stock_symbol("Switch", "SW_Push") + stock_symbol("Device", "D") + stock_symbol("Connector_Generic", "Conn_01x02") + stock_symbol("Connector_Generic", "Conn_01x15") + module_symbol() + ')',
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
    content.extend(power_and_controller(page, project, effect))
    content.append(f'(sheet_instances (path "/" (page "1")))')
    library = ROOT / "symbols"
    library.mkdir(exist_ok=True)
    symbol = module_symbol().replace('symbol "Keyboard40:', 'symbol "', 1)
    (library / "Keyboard40.kicad_sym").write_text(
        '(kicad_symbol_lib (version 20231120) (generator "keyboard40")\n' + symbol + '\n)\n',
        encoding="utf-8",
    )
    (ROOT / f"{project}.kicad_sch").write_text("\n".join(content) + "\n)\n", encoding="utf-8")


if __name__ == "__main__":
    main()
