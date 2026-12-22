"""Fireworks Stand: the Salvage flak gun. A round fairground stall stands on the breech, with three fat fireworks in a row, the tallest in the middle."""

import math

from mathutils import Matrix, Vector

from kit.blend import round_face, scars_on
from kit.flak import at, base, guns
from kit.kit import Part
from kit.launcher import wrap
from kit.weapon import collar

GRADE = "Salvage"
STYLE = "Airburst"
#         faded cream, carousel red, old gold, black, bare tin
COLORS = ("#d5c7a3", "#a8392f", "#c08f34", "#1d1b1c", "#8d8f90")
MID = -9.2
ROW = ((-3.75, -2.2), (0, -0.6), (3.75, -2.2))  # where the big fireworks stand, and how high
TOPS = (4.6, 7.0, 4.6)


def build():
    p = Part("SalvageFlak", (12, 30, 14), seed=603)
    base(p, "Primary", "Detail", "Secondary", back=-8.2)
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
    with p.group("Striped skirt"):
        n = 24
        for k in range(n):
            a = math.tau * (k + 0.5) / n
            t = Vector((-math.sin(a), math.cos(a), 0))
            c = Vector((math.cos(a) * 5.32, MID + math.sin(a) * 5.32, -3.35))
            p.bent("Primary" if k % 2 else "Secondary", [c, c - Vector((0, 0, 0.7)), c - Vector((0, 0, 1.15))], [1.4, 1.25, 0.3], 0.24, t, 0.05)
    with p.group("Three steps"):
        for x, z in ROW:
            p.turned("Primary", (x, MID, -3.2), (x, MID, z), [(0, 2.0), (0.85, 2.0), (1, 1.85)], 8)
            p.turned("Accent", (x, MID, z - 0.45), (x, MID, z - 0.1), [(0, 2.0), (0.2, 2.12), (0.8, 2.12), (1, 2.0)], 8)
    with p.group("Three big fireworks in a row"):
        for i, (x, z) in enumerate(ROW):
            tall = TOPS[i] - z
            body, tip = ("Primary", "Secondary") if i == 1 else ("Secondary", "Primary")
            p.turned(body, (x, MID, z - 0.1), (x, MID, z + tall * 0.55), [(0, 1.3), (0.05, 1.5), (1, 1.5)], 24)
            p.turned(tip, (x, MID, z + tall * 0.53), (x, MID, z + tall), [(0, 1.6), (0.03, 1.95), (0.1, 1.95), (0.6, 0.85), (0.97, 0.12), (1, 0.05)], 24)
            for t in (0.08, 0.42):
                p.turned("Accent", (x, MID, z + tall * t), (x, MID, z + tall * t + 0.4), [(0, 1.5), (0.2, 1.62), (0.8, 1.62), (1, 1.5)], 24)
            with p.placed(Matrix.Translation((x, MID, z + tall * 0.25)) @ Matrix.Rotation(math.pi / 2, 4, "X")):
                for k in range(3):
                    wrap(p, tip, [-tall * 0.06 + tall * 0.034 * j for j in range(7)], lambda y, k=k: math.tau * k / 3 + y * 0.6, 0.9, lambda y: 1.5, 0.1, 4)
    with p.group("Small rockets on sticks"):
        for x, y, z in ((-2.0, 3.6, -0.6), (2.0, 3.6, -0.6), (-2.1, -3.4, 0.0), (2.1, -3.4, 0.0)):
            p.turned("Accent", (x, MID + y, -3.1), (x, MID + y, z), [(0, 0.2), (1, 0.2)], 8)
            p.turned("Secondary" if x > 0 else "Primary", (x, MID + y, z - 0.6), (x, MID + y, z + 2.0), [(0, 0.55), (0.06, 0.7), (0.62, 0.7), (0.64, 0.9), (0.7, 0.9), (1, 0.08)], 14)
    return p
