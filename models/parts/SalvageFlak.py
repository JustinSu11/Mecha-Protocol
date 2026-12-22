"""Fireworks Stand: the Salvage flak gun. A fairground carousel stands on the breech, and fat fireworks ride on it instead of horses."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars_on
from kit.flak import at, base, guns
from kit.kit import Part
from kit.launcher import wrap
from kit.weapon import collar

GRADE = "Salvage"
STYLE = "Airburst"
#         faded cream, carousel red, old gold, black, bare tin
COLORS = ("#d5c7a3", "#a8392f", "#c08f34", "#1d1b1c", "#8d8f90")
MID = -9.2


def build():
    p = Part("SalvageFlak", (12, 30, 14), seed=603)
    base(p, "Primary", "Detail", "Secondary", back=-11.0)
    with p.group("Two fat striped barrels"):
        places = guns(p, STYLE, ("Primary", [(4.8, 1.9), (5.2, 2.15), (6.4, 2.15), (6.6, 1.75), (12.0, 1.75), (12.3, 2.3), (14.5, 2.45), (15, 2.2)]), 11.0, 28)
        for x, z in places:
            with p.placed(at(x, z)):
                for k in range(3):
                    wrap(p, "Secondary", [6.7 + 0.44 * i for i in range(13)], lambda y, k=k: math.tau * k / 3 + (y - 6.7) * 0.55, 0.95, lambda y: 1.75, 0.13, 4)
                for y in (12.6, 13.9):
                    collar(p, "Accent", y, y + 0.45, 2.3, 2.3, 0.14, sides=28, chamfer=0.05)
                scars_on(p, round_face([(5.2, 2.17), (6.4, 2.17)]), (0, math.tau), (5.5, 6.2), 5, "Detail")
    with p.group("Round deck"):
        p.turned("Secondary", (0, MID, -4.9), (0, MID, -3.0), [(0, 4.6), (0.15, 5.0), (0.55, 5.0), (0.6, 5.3), (0.95, 5.3), (1, 5.1)], 40)
        p.turned("Hardware", (0, MID, -6.4), (0, MID, -4.8), [(0, 3.0), (0.3, 3.4), (1, 3.4)], 32)
        for k in range(16):
            a = math.tau * k / 16
            d = Vector((math.cos(a), math.sin(a), 0))
            c = Vector((0, MID, -4.2)) + d * 4.9
            p.turned("Accent", c, c + d * 0.42, [(0, 0.36), (0.6, 0.36), (1, 0.18)], 8)
    with p.group("Column with mirrors"):
        p.turned("Primary", (0, MID, -3.1), (0, MID, 4.4), [(0, 2.6), (0.08, 2.6), (0.12, 2.1), (0.88, 2.1), (0.92, 2.6), (1, 2.6)], 8)
        for k in range(8):
            a = math.tau * (k + 0.5) / 8
            d, t = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            c = Vector((0, MID, 0.6)) + d * 1.92
            p.bent("Detail", [c - Vector((0, 0, 2.2)), c, c + Vector((0, 0, 2.4))], [0.9, 1.1, 0.7], 0.2, t, 0.05)
    with p.group("Fireworks on their poles"):
        for k in range(6):
            a = math.tau * (k + 0.5) / 6
            x, y = math.cos(a) * 4.15, MID + math.sin(a) * 4.15
            z = 0.2 + (0.9 if k % 2 else -0.5)
            p.turned("Accent", (x, y, -3.1), (x, y, 4.6), [(0, 0.2), (1, 0.2)], 8)
            steps = [(0, 0.55), (0.06, 0.95), (0.62, 0.95), (0.64, 1.12), (0.7, 1.12), (1, 0.12)]
            p.turned("Secondary" if k % 2 else "Primary", (x, y, z - 1.7), (x, y, z + 2.0), steps, 16)
            p.turned("Hardware", (x, y, z - 0.7), (x, y, z - 0.1), [(0, 1.0), (1, 1.0)], 16)
    with p.group("Striped canopy"):
        n = 16
        for k in range(n):
            a0, a1 = math.tau * k / n, math.tau * (k + 1) / n
            rings = []
            for r, z in ((5.45, 4.5), (4.0, 5.35), (2.2, 6.0), (0.5, 6.5)):
                row = [(math.cos(a) * r * (1.0 if a != (a0 + a1) / 2 else 0.99), MID + math.sin(a) * r, z) for a in (a0, (a0 + a1) / 2, a1)]
                rings.append(row + [(x, y, q - 0.45) for x, y, q in reversed(row)])
            p.loft("Secondary" if k % 2 else "Primary", FLAT, rings)
            m, w = (a0 + a1) / 2, math.pi / n
            t = Vector((-math.sin(m), math.cos(m), 0))
            c = Vector((math.cos(m) * 5.42, MID + math.sin(m) * 5.42, 4.7))
            p.bent("Primary" if k % 2 else "Secondary", [c, c - Vector((0, 0, 0.8)), c - Vector((0, 0, 1.3))], [5.4 * w * 2, 5.4 * w * 1.8, 0.4], 0.2, t, 0.04)
            q = Vector((math.cos(a0) * 5.5, MID + math.sin(a0) * 5.5, 4.45))
            p.turned("Accent", q - Vector((0, 0, 0.3)), q + Vector((0, 0, 0.35)), [(0, 0.18), (0.5, 0.32), (1, 0.14)], 8)
        p.turned("Accent", (0, MID, 6.0), (0, MID, 7.0), [(0, 0.75), (0.3, 0.75), (0.4, 0.3), (0.7, 0.42), (1, 0.08)], 14)
    return p
