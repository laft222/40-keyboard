"""Compare the populated PCB signal terminals with KiCad's schematic netlist."""
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import pcbnew

pcb, netlist = map(Path, sys.argv[1:])
board = pcbnew.LoadBoard(str(pcb))
schematic = {}
for net in ET.parse(netlist).findall("./nets/net"):
    for node in net.findall("node"):
        ref = node.attrib["ref"]
        if ref.startswith(("SW", "D")) or ref == "J2":
            schematic[ref, node.attrib["pin"]] = net.attrib["name"].lstrip("/")

actual = {}
for footprint in board.GetFootprints():
    ref = footprint.GetReference()
    for pad in footprint.Pads():
        if not pad.GetNumber():
            continue
        terminal = ref, pad.GetNumber()
        net = pad.GetNetname().lstrip("/")
        # Both footprints for each socket variant use the same signal terminal.
        if terminal in actual and actual[terminal] != net:
            raise SystemExit(f"Different nets on the two variants of {terminal}")
        actual[terminal] = net

differences = {pin: (schematic.get(pin), actual.get(pin))
               for pin in schematic.keys() | actual.keys() if schematic.get(pin) != actual.get(pin)}
if differences:
    raise SystemExit(f"Schematic/PCB terminal mismatches: {differences}")
print(f"Verified {len(actual)} terminals in {len(set(actual.values()))} nets.")
