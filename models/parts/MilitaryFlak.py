"""Skywatch: the Military flak gun. The back half of an old bomber: a riveted hull, a tail, and a glass turret that looks up."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars_on, spot
from kit.flak import at, base, guns, ring_sight
from kit.kit import Part
from kit.launcher import barrel
from kit.weapon import SIDES, collar, right

GRADE = "Military"
STYLE = "High angle"
GLOW = "#9be8d0"
#         olive drab, bare aluminum, warning yellow, black, rivet steel
COLORS = ("#59603f", "#a9adab", "#cf9f2e", "#181a1a", "#83888a")
HULL = [(-14.9, 0.7), (-14.4, 1.3), (-12.4, 2.6), (-9.6, 3.6), (-7.0, 4.1), (-6.2, 4.1)]


def build():
    p = Part("MilitaryFlak", (12, 30, 14), seed=609)
    base(p, back=-8.0)
    with p.group("Round hull of the bomber"):
        p.turned("Primary", (0, -14.9, 0), (0, -6.2, 0), [((y + 14.9) / 8.7, r) for y, r in HULL], 32)
        face = round_face(HULL)
        for y in (-13.0, -11.2, -9.4, -7.6):
            r = (face(0, y) - Vector((0, y, 0))).length
            collar(p, "Primary", y, y + 0.3, r - 0.12, r - 0.12, 0.2, sides=32, chamfer=0.06)
            for k in range(20):
                a = math.tau * k / 20
                p.turned("Detail", spot(a, r - 0.1, y + 0.75), spot(a, r + 0.18, y + 0.75), [(0, 0.15), (1, 0.09)], 5)
        scars_on(p, face, (0, math.tau), (-12.8, -7.0), 18)
    with p.group("Yellow band"):
        r = 3.75
        collar(p, "Accent", -9.0, -8.2, r - 0.1, r + 0.02, 0.18, sides=32, chamfer=0.05)
    with p.group("Tail and fins"):
        fin = [(-14.8, 0.6), (-9.8, 2.8), (-11.6, 5.6), (-12.4, 6.6), (-14.2, 6.9), (-14.9, 6.2)]
        p.slab("Primary", right(-0.3), fin, 0.6, 0.18, both=True)
        p.slab("Accent", right(-0.36), [(-14.86, 5.0), (-11.3, 5.0), (-12.0, 6.1), (-14.86, 6.1)], 0.72, 0.1, both=True)
        for _, s in SIDES:
            wing = [[(s * x, y, z) for y, z in ((y0, -0.25), (y1, -0.12), (y1, 0.12), (y0, 0.25))] for x, y0, y1 in ((1.2, -14.8, -10.8), (4.6, -14.9, -12.4), (5.8, -14.6, -13.0))]
            p.loft("Primary", FLAT, wing)
    with p.group("Glass turret"):
        c = Vector((0, -2.0, 4.1))
        p.turned("Hardware", c, c + Vector((0, 0, 0.9)), [(0, 3.1), (0.7, 3.1), (1, 2.8)], 32)
        steps = [math.radians(8 + 82 * k / 6) for k in range(7)]
        p.turned("Glow", c + Vector((0, 0, 0.7)), c + Vector((0, 0, 2.55)), [((math.sin(e) - 0.139) / 0.861, max(math.cos(e) * 2.6, 0.2)) for e in steps], 28)
        for k in range(8):
            a = math.tau * k / 8
            d = Vector((math.cos(a), math.sin(a), 0))
            path = [c + d * math.cos(e) * 2.72 + Vector((0, 0, 0.5 + math.sin(e) * 2.1)) for e in steps]
            p.bent("Secondary", path, [0.34] * 6 + [0.2], 0.24, (-d.y, d.x, 0), 0.05)
        p.turned("Secondary", c + Vector((0, 0, 1.55)), c + Vector((0, 0, 1.85)), [(0, 2.45), (0.5, 2.5), (1, 2.35)], 28)
        p.turned("Secondary", c + Vector((0, 0, 2.4)), c + Vector((0, 0, 2.8)), [(0, 0.8), (0.6, 0.7), (1, 0.4)], 16)
    with p.group("Two long machine cannons"):
        places = guns(p, STYLE, ("Hardware", [(5.0, 0.95), (13.0, 0.9), (13.2, 1.15), (14.6, 1.15), (15, 0.9)]), 11.0, 20)
    with p.group("Cooling jackets"):
        for x, z in places:
            with p.placed(at(x, z)):
                barrel(p, "Primary", [(4.8, 1.6), (5.1, 1.75), (6.9, 1.75), (7.1, 1.45), (11.8, 1.45), (12.0, 1.2)], 0.4, 5.4, 20)
                for y in (7.8, 9.1, 10.4):
                    for k in range(8):
                        a = math.tau * (k + 0.5) / 8
                        p.turned("Hardware", spot(a, 1.2, y), spot(a, 1.5, y), [(0, 0.34), (1, 0.34)], 10)
                collar(p, "Secondary", 5.6, 6.3, 1.72, 1.72, 0.14, sides=20)
    with p.group("Ring sight"):
        ring_sight(p, "Secondary", 3.4, 5.75, 1.15)
    return p
