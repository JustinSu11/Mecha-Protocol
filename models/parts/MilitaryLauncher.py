"""Grenadier: a long slim tube out of a square breech, with a curved magazine on top and a long sight beside it."""

import math

from kit.kit import box
from kit.scatter import flank, pipe
from kit.splash import cone, jacket, shot, start, tube, wear, yoke

GRADE = "Military"
MUZZLE = (0, 13.9, -1.0)
COLORS = ("#59633f", "#8a8d86", "#cfc8ae", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = start("MilitaryLauncher", 5)
    z = -1.0
    with p.group("Long tube"):
        tube(p, "Hardware", -2.0, 13.9, 2.7, 2.1, z)
        pipe(p, "Accent", 2.6, 4.6, [(0, 3.6), (0.1, 3.8), (0.6, 3.8), (0.7, 3.2), (1, 2.9)], z=z)
    with p.group("Muzzle brake"):
        pipe(p, "Primary", 9.6, 13.4, [(0, 2.9), (0.08, 3.5), (0.28, 3.5), (0.32, 3.0), (0.42, 3.0), (0.46, 3.5), (0.62, 3.5), (0.66, 3.0), (0.76, 3.0), (0.8, 3.5), (0.95, 3.5), (1, 3.3), (1, 2.6), (0, 2.6)], z=z, sides=28)
    with p.group("Breech"):
        jacket(p, 5, [(-10.4, 3.6, z - 3.4, z + 3.0), (-8.6, 4.5, z - 4.4, z + 3.6), (1.0, 4.5, z - 4.4, z + 3.6), (2.8, 3.7, z - 3.5, z + 3.2)], 0.35)
    wear(p, 5)
    with p.group("Yoke"):
        yoke(p, 4.3, z, -2.6)
    with p.group("Blast cone"):
        cone(p, "Hardware", -14, -9.8, 3.5, 2.3, z)
    with p.group("Magazine"):
        for i in range(5):
            a = math.radians(14 + 27 * i)
            shot(p, 0, -8.6 + 4.9 * (1 - math.cos(a)), 1.5 + 4.05 * math.sin(a), 1.35, 5)
        arc = [math.radians(8 + 13.2 * i) for i in range(11)]
        for s in (1, -1):
            for a, b in zip(arc, arc[1:]):
                q = [(-8.6 + 4.9 - r * math.cos(t), 1.5 + r * 0.83 * math.sin(t)) for r, t in ((4.45, a), (4.45, b), (5.35, b), (5.35, a))]
                p.slab("Hardware", flank(s, 1.05, 0, 0), [(s * y, u) for y, u in (q if s < 0 else reversed(q))], 0.5, 0.04)
    with p.group("Sight"):
        pipe(p, "Hardware", -6.0, 6.4, [(0, 0.95), (0.06, 1.15), (0.3, 1.15), (0.34, 0.8), (0.7, 0.8), (0.76, 1.25), (0.99, 1.25), (1, 1.1)], 3.3, 4.6, sides=18)
        pipe(p, "Glow", 6.2, 6.5, [(0, 0.95), (1, 0.95)], 3.3, 4.6, sides=18)
        for y in (-3.6, 0.0):
            p.slab("Hardware", flank(1, 3.0, y, 3.1), box(-0.6, -1.1, 0.6, 1.1, 0.15), 0.6, 0.06)
    with p.group("Light"):
        for s in (1, -1):
            p.slab("Glow", flank(s, 4.3, -7.6, z + 0.4), box(-1.3, -0.2, 1.3, 0.2), 0.35, 0.04)
    return p
