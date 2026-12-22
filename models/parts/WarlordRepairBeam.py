"""Lifeline: the Warlord repair beam. Three lifebuoys around a long rod, and the winch behind lets out a rope that glows."""

import math

from mathutils import Vector

from kit.blend import FLAT, coil, scars_on, spot
from kit.kit import Part
from kit.mender import HOOPS, rod
from kit.seeker import base, block
from kit.weapon import SIDES, right

GRADE = "Warlord"
GLOW = "#35c46a"
#         signal red, chalk white, hemp rope, black iron, brass
COLORS = ("#b23a2c", "#dcd5c4", "#ab8a55", "#1a1a1c", "#c39a4a")


def buoy(p, y, r, thick):
    """A lifebuoy around the rod: four red and four white pieces, and a rope that hangs along its edge."""
    n = 8
    for i in range(n):
        rings = []
        for k in range(6):
            a = math.tau * (i + k / 5) / n
            c, out = spot(a, r, y), spot(a, 1, 0)
            rings.append([tuple(c + out * math.cos(t) * thick + Vector((0, math.sin(t) * thick, 0))) for t in (math.tau * j / 14 for j in range(14))])
        p.loft("Primary" if i % 2 else "Secondary", FLAT, rings)
    for i in range(4):
        a0 = math.tau * (2 * i + 0.5) / 8
        far = r + thick * 0.95
        p.horn("Accent", [spot(a0, far, y), spot(a0 + 0.4, far + 0.12, y - 0.25), spot(a0 + 0.8, far - 0.02, y - 0.38), spot(a0 + 1.2, far + 0.12, y - 0.25), spot(a0 + math.pi / 2, far, y)], [0.1] * 3, 6)


def build():
    p = Part("WarlordRepairBeam", (8, 20, 8), seed=703)
    base(p, scratch="Detail", back=-5.0)
    with p.group("Long rod"):
        rod(p, "Detail", 0.45)
    with p.group("Three lifebuoys"):
        for y, r, thick in zip(HOOPS, (2.95, 2.2, 1.5), (0.8, 0.66, 0.52)):
            buoy(p, y, r, thick)
        scars_on(p, lambda u, v: spot(u, 2.95 + 0.8 * math.cos(v), 5.3 + 0.8 * math.sin(v)), (0.1, 1.2), (0.3, 1.0), 5, "Hardware")
    with p.group("Spokes"):
        for y, r in zip(HOOPS, (2.95, 2.2, 1.5)):
            for i in range(3):
                a = math.tau * i / 3 + math.pi / 2
                p.turned("Hardware", spot(a, 0.25, y), spot(a, r - 0.3, y), [(0, 0.2), (1, 0.16)], 8)
    with p.group("Rope that glows"):
        coil(p, "Glow", 5.0, 9.2, 0.62, 5, 0.19)
    with p.group("Winch drum full of rope"):
        c = Vector((0, -6.9, 0.1))
        p.turned("Hardware", c - Vector((3.5, 0, 0)), c + Vector((3.5, 0, 0)), [(0, 0.8), (1, 0.8)], 16)
        steps = [(0, 1.0)]
        for k in range(9):
            t = (k + 0.5) / 9
            steps += [(t - 0.05, 2.35), (t - 0.02, 2.6), (t + 0.02, 2.6), (t + 0.05, 2.35)]
        p.turned("Accent", c - Vector((2.45, 0, 0)), c + Vector((2.45, 0, 0)), steps + [(1, 1.0)], 28)
        p.bent("Glow", [c + Vector((1.1, math.sin(t) * 2.66, math.cos(t) * 2.66)) for t in (math.tau * i / 24 for i in range(25))], [0.42] * 25, 0.2, (1, 0, 0), 0.05)
    with p.group("Red drum cheeks"):
        for _, s in SIDES:
            a, b = c + Vector((s * 2.4, 0, 0)), c + Vector((s * 3.05, 0, 0))
            p.turned("Primary", a, b, [(0, 2.8), (0.2, 3.05), (0.8, 3.05), (1, 2.8)], 32)
            for i in range(6):
                t = math.tau * i / 6
                q = b + Vector((0, math.cos(t) * 1.9, math.sin(t) * 1.9))
                p.turned("Hardware", q - Vector((s * 0.1, 0, 0)), q + Vector((s * 0.08, 0, 0)), [(0, 0.5), (1, 0.45)], 14)
    with p.group("Winch frame"):
        for _, s in SIDES:
            p.slab("Secondary", right(s * 3.35 - 0.2), [(-9.0, -3.9), (-4.9, -3.9), (-4.4, -3.2), (-6.1, 0.9), (-7.7, 0.9), (-9.4, -3.2)], 0.45, 0.1)
        block(p, "Secondary", -9.0, -4.6, 3.1, -3.95, -3.3, 0.15, 0.12)
    with p.group("Crank"):
        p.turned("Detail", (3.2, -6.9, 0.1), (3.85, -6.9, 0.1), [(0, 0.8), (0.5, 0.8), (1, 0.55)], 14)
        p.horn("Hardware", [(3.7, -6.9, 0.1), (3.72, -8.1, 1.2), (3.72, -9.0, 2.1)], [0.3, 0.26, 0.26], 8)
        p.turned("Detail", (3.2, -9.0, 2.1), (3.95, -9.0, 2.1), [(0, 0.4), (0.2, 0.46), (0.8, 0.46), (1, 0.38)], 12)
    with p.group("Grappling hook on the roof"):
        p.turned("Hardware", (0, -4.2, 3.55), (0, 1.6, 3.55), [(0, 0.24), (1, 0.28)], 10)
        for s in (-1, 1):
            p.horn("Hardware", [(0, 1.4, 3.55), (s * 0.8, 2.5, 3.6), (s * 1.35, 1.7, 3.6), (s * 1.4, 0.7, 3.62)], [0.28, 0.26, 0.2, 0.04], 8)
        p.horn("Accent", [(0, -4.1, 3.55), (0.4, -4.9, 3.3), (0.6, -5.9, 2.7)], [0.26] * 3, 8)
    return p
