"""Blacksmith: the Siege repair beam. A forge with a brick mouth full of fire, and big leather bellows behind that keep it hot."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT, scars, spot
from kit.kit import Part, box
from kit.mender import coil, ingot, trumpet
from kit.seeker import base
from kit.weapon import SIDES, right, top

GRADE = "Siege"
GLOW = "#ff9330"
#         forge brick, black iron, bellows leather, soot, bare steel
COLORS = ("#8d5140", "#565b61", "#8f6338", "#1b1918", "#b5b3ac")


def build():
    p = Part("SiegeRepairBeam", (8, 20, 8), seed=603)
    base(p, "Secondary", scratch="Detail", cuts=(), back=-6.0)
    with p.group("Three iron hoops"):
        coil(p, "Secondary", 4.2, 6.7, 2.7, 3, 1.8, 32)
    with p.group("Brick mouth"):
        for row, (y, r, deep) in enumerate(((6.7, 2.9, 1.0), (7.75, 3.35, 1.0), (8.8, 3.75, 1.2))):
            n = 10
            for i in range(n):
                a0, a1 = (math.tau * (i + k + row * 0.5) / n for k in (0.03, 0.97))
                a = (a0 + a1) / 2
                bump = 0.0 if (i * 7 + row * 3) % 5 else 0.12
                rings = []
                for y1, d in ((y, 0.06), (y + 0.08, 0), (y + deep - 0.08, 0), (y + deep, 0.06)):
                    R, q = r - bump - d, r - 1.0
                    rings.append([tuple(spot(t, R, y1)) for t in (a0 + d * 0.1, a, a1 - d * 0.1)] + [tuple(spot(t, q, y1)) for t in (a1, a, a0)])
                p.loft("Primary", FLAT, rings)
    with p.group("Iron liner"):
        trumpet(p, "Hardware", [(6.5, 2.2), (7.6, 2.55), (8.7, 3.0), (9.75, 3.35)], 0.5, 7.4, 2.0)
    with p.group("Fire and coals"):
        p.turned("Glow", (0, 6.7, 0), (0, 7.8, 0), [(0, 2.3), (0.7, 2.5), (1, 1.6)], 24)
        for i in range(9):
            a = math.tau * i / 9
            c = spot(a, 1.75 if i % 2 else 0.9, 7.9 + p.random.uniform(0, 0.3))
            p.boulder("Hardware", c, (0.62, 0.55, 0.6))
        p.horn("Glow", [(0.3, 7.6, 0.2), (0.1, 8.6, 0.5), (-0.1, 9.3, 0.3), (0.1, 9.9, 0.6)], [0.6, 0.55, 0.32, 0.04], 8)
        p.horn("Glow", [(-0.9, 7.6, -0.6), (-0.8, 8.5, -0.5), (-0.9, 9.2, -0.8)], [0.5, 0.36, 0.04], 8)
    with p.group("Iron grate"):
        for x in (-1.5, 0, 1.5):
            h = math.sqrt(3.0**2 - x * x)
            p.turned("Hardware", (x, 9.5, -h), (x, 9.5, h), [(0, 0.17), (1, 0.17)], 8)
        p.turned("Hardware", (-3.0, 9.45, -1.2), (3.0, 9.45, -1.2), [(0, 0.17), (1, 0.17)], 8)

    def drop(w):
        return [(-w * 0.35, -4.4), (-w * 0.9, -5.6), (-w, -7.2), (-w * 0.75, -8.8), (-w * 0.2, -9.6), (w * 0.2, -9.6), (w * 0.75, -8.8), (w, -7.2), (w * 0.9, -5.6), (w * 0.35, -4.4)]

    with p.group("Pleated leather"):
        rings = []
        for k in range(11):
            t = k / 10
            z = -2.6 + 5.2 * t
            w = 3.45 if k % 2 == 0 else 2.75
            rings.append([(x, max(y, -9.3) if k % 2 == 0 else -4.6 + (y + 4.6) * 0.9, z * (0.55 + 0.45 * min(1, (-y - 4.0) / 3.2))) for x, y in drop(w)])
        p.loft("Accent", FLAT, rings)
    with p.group("Two oak boards with handles"):
        for s in (1, -1):
            tilt = Matrix.Translation((0, -4.4, s * 1.75)) @ Matrix.Rotation(-s * 0.27, 4, "X") @ Matrix.Translation((0, 4.4, 0))
            outline = [(x, y * 0.97 - 0.1) for x, y in drop(3.7)]
            p.slab("Primary", tilt @ top(0), outline, 0.5, 0.12, both=True)
            p.slab("Secondary", tilt @ top(0.25 * s), box(-2.6, -6.4, 2.6, -5.8, 0.1), 0.42, 0.05, both=True)
            p.slab("Secondary", tilt @ top(0.25 * s), box(-2.9, -8.2, 2.9, -7.6, 0.1), 0.42, 0.05, both=True)
            p.horn("Secondary", [tilt @ Vector((0, -8.9, 0.1 * s)), tilt @ Vector((0, -9.5, 0.1 * s)), tilt @ Vector((0, -9.6, -0.6 * s))], [0.42, 0.36, 0.3], 8)
    with p.group("Air pipe into the fire"):
        for _, s in SIDES:
            p.turned("Secondary", (s * 0.9, -4.8, 0), (s * 0.9, -3.8, 0), [(0, 0.9), (0.4, 0.75), (1, 0.7)], 14)
    with p.group("Anvil on the roof"):
        ingot(p, "Hardware", [(-2.7, 0.8, 3.2, 3.52), (-0.7, 0.8, 3.2, 3.52)], 0.1)
        ingot(p, "Hardware", [(-2.2, 0.45, 3.4, 3.75), (-1.1, 0.45, 3.4, 3.75)], 0.1)
        ingot(p, "Detail", [(-2.95, 0.62, 3.68, 3.95), (-0.5, 0.62, 3.68, 3.95), (0.2, 0.4, 3.75, 3.95), (0.9, 0.08, 3.87, 3.95)], 0.06)
    with p.group("Hammer"):
        p.turned("Accent", (-0.7, 1.0, 3.62), (0.4, 3.6, 3.55), [(0, 0.17), (0.6, 0.22), (1, 0.2)], 10)
        q = Matrix.Translation((0.34, 3.3, 3.45)) @ Matrix.Rotation(-0.3, 4, "Z")
        p.slab("Detail", q, box(-0.95, -0.36, 0.95, 0.36, 0.14), 0.48, 0.08, both=True)
    scars(p, right(1.62, 4.2, 1.6), 0.1, 0.5, 2, "Detail")
    return p
