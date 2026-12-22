"""Continent Splitter: the Forbidden ram plate. An old globe, split open by the blade that sits in it, and it is still hot inside."""

import math

from mathutils import Vector

from kit.armor import at, bow, crust, sphere, stack, tube
from kit.block import FRONT, on, shock
from kit.kit import Part, box
from kit.ram import carrier

GRADE = "Forbidden"
GLOW = "#ff5638"
#         ink blue, map parchment, dark brass, black, pale brass
COLORS = ("#2b3444", "#a18a62", "#8a6a3a", "#121316", "#c5a56a")

R, DEEP, GAP = 7.6, 0.42, 1.7

# Land on each half: rows of (up, from, to) as angles. The coasts are ours, not a real map.
LAND = {
    -1: ([(1.15, 0.55, 1.1), (0.95, 0.35, 1.2), (0.75, 0.25, 0.95), (0.55, 0.45, 1.0), (0.4, 0.6, 0.85)], [(0.05, 0.3, 0.75), (-0.15, 0.2, 0.95), (-0.4, 0.3, 0.85), (-0.65, 0.35, 0.65), (-0.85, 0.4, 0.55)]),
    1: ([(1.05, 0.3, 0.9), (0.85, 0.2, 1.25), (0.6, 0.35, 1.3), (0.4, 0.3, 0.8), (0.25, 0.55, 0.7)], [(0.1, 0.95, 1.25), (-0.1, 0.45, 1.3), (-0.35, 0.3, 1.0), (-0.6, 0.35, 0.75)], [(-0.85, 0.5, 1.1), (-1.0, 0.45, 1.0)]),
}


def ball(s, a, b, out=0.0):
    """A point on one half. The half is pushed to its side, and a is 0 at the split."""
    v = sphere((0, 0, -0.6), R + out, a, b, 1.0, DEEP)
    return Vector((s * (abs(v.x) + GAP), v.y - 0.1, v.z))


def build():
    p = Part("ForbiddenRamPlate", (24, 8, 16), seed=88)
    carrier(p)
    p.shared = set()
    with p.group("Black core"):
        p.slab("Hardware", on(FRONT, -0.9), box(-11.0, -5.2, 11.0, 5.2, 1.0), 1.0, 0.15, both=True)
    with p.group("Two halves of the globe"):
        for s in (1, -1):
            rings = []
            for i in range(13):
                b = -1.5 + 3.0 * i / 12
                front = [ball(s, math.pi / 2 * k / 10, b) for k in range(11)]
                rings.append([tuple(v) for v in front] + [(s * (abs(front[-1].x)), front[-1].y, -0.8), (s * GAP, front[0].y, -0.8)])
            p.loft("Primary", FRONT, rings)
    with p.group("Continents of parchment"):
        for s, lands in LAND.items():
            for rows in lands:
                crust(p, "Secondary", lambda a, b, out, s=s: ball(s, a, b, out), rows, 0.28)
    with p.group("Molten inside"):
        for s in (1, -1):
            wall = [(math.sin(b) * (R - 0.35), math.cos(b) * (R - 0.35) * DEEP - 0.6) for b in (-1.35 + 2.7 * i / 12 for i in range(13))]
            ring = [(y - 0.1, z) for y, z in wall] + [(wall[-1][0], -0.4), (wall[0][0], -0.4)]
            p.loft("Glow", FRONT, [[(s * x, y, z) for y, z in ring] for x in (GAP - 0.18, GAP + 0.3)])
    with p.group("Blade in the split"):
        edge = [(-7.9, 0.4), (-6.0, 2.6), (-2.0, 3.75), (2.5, 3.75), (6.0, 2.9), (7.9, 1.0)]
        for w, off in ((0.95, -0.9), (0.45, 0.0)):
            rings = []
            for y, z in edge:
                rings.append([(-w, y, -0.8), (w, y, -0.8), (w, y, z + off), (w * 0.1, y, z + off * 0.4 + 0.15), (-w * 0.1, y, z + off * 0.4 + 0.15), (-w, y, z + off)])
            p.loft("Hardware" if off else "Detail", FRONT, rings)
    with p.group("Brass meridian on each side"):
        for s in (1, -1):
            path = [(s * (GAP + 0.6 + math.cos(b) * (R + 0.55)), math.sin(b) * (R - 0.25) - 0.1, -0.1) for b in (-1.35 + 2.7 * i / 12 for i in range(13))]
            p.bent("Accent", [at(*v) for v in path], [0.9] * len(path), 0.5, FRONT.to_3x3() @ Vector((0, 0, 1)), 0.1)
            for i in range(1, 12, 2):
                x, y, z = path[i]
                p.turned("Detail", at(x, y, z), at(x, y, z + 0.62), [(0, 0.2), (0.8, 0.2), (1, 0.12)], 8)
    with p.group("Four shock absorbers push the halves apart"):
        for s in (1, -1):
            for y in (-6.4, 6.4):
                shock(p, (-s * 3.4, 0.0, y), (-s * 11.0, 0.0, y * 0.86), 0.8, 7)
            p.slab("Accent", on(FRONT, -0.8), box(s * 10.9 - 0.9, -6.6, s * 10.9 + 0.9, 6.6, 0.5), 1.4, 0.3, both=True)
    with p.group("Cracks that run from the split"):
        for s, b, pts in ((1, 0.12, (0.0, 0.2, 0.32, 0.5)), (-1, 0.18, (0.0, 0.16, 0.34, 0.55)), (1, -0.72, (0.0, 0.2, 0.32)), (-1, -0.95, (0.0, 0.22, 0.36))):
            path = [ball(s, a, b + 0.09 * (-1) ** i, 0.05) for i, a in enumerate(pts)]
            tube(p, "Glow", path, [0.24, 0.17, 0.05], 6)
    return p
