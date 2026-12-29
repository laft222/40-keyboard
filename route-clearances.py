"""Add machining margins to the KiCad DSN before review routing.

The fabrication outline and drill dimensions remain unchanged in the PCB.
"""

import math
import re
import sys
from pathlib import Path

source, target = map(Path, sys.argv[1:])
dsn = source.read_text(encoding="utf-8")

# FreeRouting clears the default 200 µm beyond these obstacles. Add 350 µm
# to exceed the KiCad 500 µm edge rule with margin for its curve approximation.
margin = 350
dsn = re.sub(
    r'(\(keepout "" \(circle [FB]\.Cu )(\d+)',
    lambda match: match[1] + str(int(match[2]) + 2 * margin),
    dsn,
)

def expand_slot(match):
    block = re.sub(
        r"(\(shape \(path [FB]\.Cu )(\d+)",
        lambda shape: shape[1] + str(int(shape[2]) + 2 * margin),
        match[0],
    )
    return block

dsn = re.sub(r"\(padstack Oval\[A\]Pad_[\s\S]*?\(attach off\)\s*\)", expand_slot, dsn)

def expand_cutout(match):
    nums = [float(n) for n in re.findall(r"-?[\d.]+", match[1])]
    points = list(zip(nums[::2], nums[1::2]))
    # Rounded rectangles exported by KiCad can be conservatively bounded
    # with an offset convex hull, including the starts of the rounded corners.
    expanded = sorted({(round(x + (margin+15) * math.cos(i * math.tau/12), 1),
                        round(y + (margin+15) * math.sin(i * math.tau/12), 1))
                       for x, y in points for i in range(12)})

    def half_hull(vertices):
        half = []
        for x, y in vertices:
            while len(half) >= 2:
                (a, b), (c, d) = half[-2:]
                if (c-a)*(y-b) - (d-b)*(x-a) > 0:
                    break
                half.pop()
            half.append((x, y))
        return half[:-1]

    hull = half_hull(expanded) + half_hull(reversed(expanded))
    coords = " ".join(f"{x:g} {y:g}" for x, y in hull)
    return f'(keepout "" (polygon signal 0 {coords}))'

dsn = re.sub(r'\(keepout "" \(polygon signal 0\s+([\d.\s-]+)\)\)', expand_cutout, dsn)
dsn = dsn.replace(
    "259600 -107200  29000 -107200  29000 -29000  259600 -29000\n            259600 -107200",
    "259200 -106800  29400 -106800  29400 -29400  259200 -29400\n            259200 -106800",
)
target.write_text(dsn, encoding="utf-8")
