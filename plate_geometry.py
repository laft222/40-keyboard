"""Choc V2 OEM 2u screw-in stabilizer PCB features for evaluation."""


import math
from uuid import NAMESPACE_URL, uuid5

RADIUS = 0.60
OFFSET = 30.0

def uid(name):
    return uuid5(NAMESPACE_URL, "keyboard40/plate-study/" + name)


def point(xy):
    return " ".join(f"{value + OFFSET:.5f}" for value in xy)


def round_opening(ref, x, y, opening, height=None, radius=RADIUS):
    d = opening / 2
    h = (height if height is not None else opening) / 2
    r = radius
    k = r / math.sqrt(2)
    corners = [
        ((x+d-r,y-h), (x+d-r+k,y-h+r-k), (x+d,y-h+r)),
        ((x+d,y+h-r), (x+d-r+k,y+h-r+k), (x+d-r,y+h)),
        ((x-d+r,y+h), (x-d+r-k,y+h-r+k), (x-d,y+h-r)),
        ((x-d,y-h+r), (x-d+r-k,y-h+r-k), (x-d+r,y-h)),
    ]
    for i, (start, mid, end) in enumerate(corners):
        yield f'(gr_arc (start {point(start)}) (mid {point(mid)}) (end {point(end)}) (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{uid(ref + f"-arc{i}")}"))'
        yield f'(gr_line (start {point(end)}) (end {point(corners[(i+1)%4][0])}) (stroke (width 0.05) (type solid)) (layer "Edge.Cuts") (uuid "{uid(ref + f"-line{i}")}"))'


def stabilizer_pcb(ref, x, y, uid, reference):
    # The Choc OEM screw-in reference uses an 11.9 mm half span. Rotate the
    # stabilizer 180° to leave room for the wire at the compact front edge.
    for side in (-1, 1):
        name = f"ST{ref[2:]}{'L' if side < 0 else 'R'}"
        a = x + side * 11.9
        footprint = [reference(name, a, y, "Choc2u_stabilizer")]
        for i, (dy, w, h) in enumerate(((-8.24, 3, 4), (6.2, 3.2, 3.4))):
            footprint.append(f'(pad "" np_thru_hole oval (at 0 {dy}) (size {w} {h}) '
                             f'(drill oval {w} {h}) (layers "*.Cu" "*.Mask") (uuid "{uid(name,i)}"))')
        yield "\n".join(footprint) + ")"
        # Housing passage in FR-4, distinct from the two mechanical holes.
        yield from round_opening(name, a-30, y-30, 6, 7.5, 0.6)
