"""Verify a connected, closed shell and the rear-wall opening geometry."""
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

path = Path(sys.argv[1])
vertices = [tuple(float(n) for n in line.split())
            for line in re.findall(r"vertex ([^\n]+)", path.read_text())]
assert vertices and len(vertices) % 3 == 0
triangles = list(zip(vertices[0::3], vertices[1::3], vertices[2::3]))
edges = Counter()
neighbors = defaultdict(set)
for a, b, c in triangles:
    for u, v in ((a, b), (b, c), (c, a)):
        edges[tuple(sorted((u, v)))] += 1
        neighbors[u].add(v)
        neighbors[v].add(u)
queue = [vertices[0]]
seen = set()
while queue:
    v = queue.pop()
    if v not in seen:
        seen.add(v)
        queue.extend(neighbors[v] - seen)
assert len(seen) == len(neighbors)
assert all(count == 2 for count in edges.values())
lo = tuple(min(v[i] for v in vertices) for i in range(3))
hi = tuple(max(v[i] for v in vertices) for i in range(3))
assert abs(lo[2]) < 1e-4 and abs(hi[2] - 21.8) < 1e-4


def rear_crossings(x, z, source=triangles, limit=None):
    if limit is None:
        limit = lo[1]+4.25
    hits = []
    for a, b, c in source:
        ux, uz = b[0]-a[0], b[2]-a[2]
        vx, vz = c[0]-a[0], c[2]-a[2]
        det = ux*vz-uz*vx
        if abs(det) < 1e-10:
            continue
        s = ((x-a[0])*vz-(z-a[2])*vx)/det
        t = (ux*(z-a[2])-uz*(x-a[0]))/det
        if min(s,t,1-s-t) >= -1e-8:
            y = a[1]+s*(b[1]-a[1])+t*(c[1]-a[1])
            if y < limit:
                hits.append(y)
    return sorted(hits)


# Away from the USB opening at both its height and the old switch height.
for x in (24.27, 204.83, 219.11):
    for z in (8.51, 16.21):
        walls = rear_crossings(x, z)
        assert walls and abs(walls[0]-lo[1]) < 1e-3, (x,z,walls)
# At slot center the rear wall is absent. The perimeter test also rejects a
# second, large visible pocket outside the USB-C outline.
assert not rear_crossings(114.33, 7.83)
for x in (108.2, 120.6):
    wall = rear_crossings(x, 7.81)
    assert wall and abs(wall[0]-lo[1]) < 1e-3, wall
# At 5.05 mm from the axis the outer chamfer is open, but the throat is closed.
chamfer_hits = rear_crossings(119.35, 7.8)
assert chamfer_hits and 0 < chamfer_hits[0]-lo[1] < 0.45, chamfer_hits
assert rear_crossings(114.33, 10.5)
# Reuse the ray test with axes remapped and a local ray to verify that the
# new floor has a continuous bottom face.
floor_triangles = [tuple((x, z-30.0, y) for x, y, z in t) for t in triangles]
floor_hits = rear_crossings(83.03, 10.52, floor_triangles, limit=-24)
assert floor_hits and abs(floor_hits[0]+30.0) < 1e-3, floor_hits
print(f"{len(triangles)} triangles, one closed shell, rear USB throat and chamfer, former switch area, and flat bottom verified.")
print(f"Bounds: {tuple(round(hi[i]-lo[i], 2) for i in range(3))} mm")
