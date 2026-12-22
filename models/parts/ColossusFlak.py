"""Cloudbreaker: the Colossus flak gun. A suspension bridge spans the gun: two red towers, a deck and cables, and the rounds drive over it."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars, scars_on
from kit.flak import at, base, cartridge, guns
from kit.kit import Part, box
from kit.launcher import plate
from kit.weapon import SIDES, collar, cross, top

GRADE = "Colossus"
STYLE = "Flak"
GLOW = "#fff0c2"
#         bridge red, concrete, pale asphalt, black, cable gray
COLORS = ("#a8402c", "#a7a59c", "#5f676c", "#191a1c", "#8b9196")
FRONT, BACK = 7.6, -9.4


def build():
    p = Part("ColossusFlak", (12, 30, 14), seed=615)
    base(p, "Secondary", scratch="Hardware", back=-13.6)
    with p.group("Two towers"):
        for y in (FRONT, BACK):
            for _, s in SIDES:
                rings = []
                for z, w, d in ((-4.6, 0.75, 1.15), (0.4, 0.7, 1.05), (0.4, 0.6, 0.9), (4.0, 0.58, 0.88), (4.0, 0.5, 0.72), (6.5, 0.48, 0.7), (6.5, 0.6, 0.85), (6.95, 0.55, 0.8)):
                    rings.append([(s * 4.7 + a, y + b, z) for a, b in box(-w, -d, w, d, 0.15)])
                p.loft("Primary", FLAT, rings)
                for q in (-0.35, 0.35):
                    p.slab("Primary", top(-4.4, y + q * 2.0, s * 4.7), box(-0.85, -0.12, 0.85, 0.12), 10.6, 0.04)
            for z, h in ((2.75, 0.55), (5.7, 0.5)):
                p.slab("Primary", cross(y, 0, z), box(-4.4, -h, 4.4, h, 0.12), 1.1, 0.12, both=True)
                p.slab("Hardware", cross(y - 0.6, 0, z), box(-3.4, -h * 0.45, 3.4, h * 0.45, 0.1), 0.12, 0.02)
            p.slab("Primary", cross(y, 0, -3.6), box(-4.4, -0.6, 4.4, 0.6, 0.12), 1.1, 0.12, both=True)
            for _, s in SIDES:
                p.turned("Glow", (s * 4.7, y, 6.9), (s * 4.7, y, 7.0), [(0, 0.35), (1, 0.3)], 12)
    with p.group("Concrete piers"):
        for y in (FRONT, BACK):
            for _, s in SIDES:
                p.loft("Secondary", FLAT, [[(s * 4.7 + a, y + b, z) for a, b in box(-w, -d, w, d, 0.4)] for z, w, d in ((-6.6, 1.25, 1.9), (-5.2, 1.2, 1.8), (-4.8, 1.0, 1.5), (-4.4, 0.95, 1.4))])
    with p.group("Main cables"):
        for _, s in SIDES:
            x = s * 4.7
            span = [(x, FRONT + (BACK - FRONT) * k / 12, 4.75 + 1.95 * (2 * k / 12 - 1) ** 2) for k in range(13)]
            p.horn("Primary", span, [0.24] * 3, 8)
            p.horn("Primary", [(x, BACK, 6.7), (x, -12.0, 3.6), (x, -14.2, 1.6)], [0.24] * 3, 8)
            p.horn("Primary", [(x, FRONT, 6.7), (x, 9.8, 3.6), (x * 0.98, 11.6, 1.0)], [0.24] * 3, 8)
            p.slab("Secondary", cross(11.3, x, 0.6), box(-0.9, -0.9, 0.9, 0.9, 0.3), 1.2, 0.18, both=True)
            for k in range(1, 12):
                q = Vector(span[k])
                if q.z > 5.0:
                    p.turned("Detail", (q.x, q.y, 4.4), q, [(0, 0.09), (1, 0.09)], 5)
    with p.group("Road deck"):
        for s in (-1, 1):
            p.slab("Primary", top(3.9), box(min(s * 4.0, s * 4.9), -13.0, max(s * 4.0, s * 4.9), 6.6, 0.1), 0.6, 0.1)
        p.slab("Accent", top(3.95), box(-4.1, -13.0, 4.1, 6.6, 0.1), 0.85, 0.08)
        for k in range(6):
            p.slab("Detail", top(4.8), box(-0.13, -12.0 + 3.2 * k, 0.13, -10.4 + 3.2 * k), 0.06, 0.01)
        for y in (-11.4, -5.6, -0.2, 4.6):
            p.slab("Primary", cross(y, 0, 3.75), box(-4.6, -0.3, 4.6, 0.3, 0.08), 0.5, 0.08, both=True)
    with p.group("Rounds on the road"):
        for x, y in ((-1.9, 0.6), (1.9, -0.6), (-1.9, -7.4), (1.9, -8.0)):
            cartridge(p, "Secondary", x, 5.75, y - 2.8, y + 3.0, 0.82)
            for q in (-1.6, 0.6):
                p.slab("Hardware", cross(y + q, x, 5.05), box(-0.95, -0.35, 0.95, 0.3, 0.1), 0.7, 0.08, both=True)
    with p.group("Two barrels under the road"):
        places = guns(p, STYLE, ("Accent", [(4.8, 1.75), (5.2, 1.9), (9.4, 1.9), (9.7, 1.55), (12.4, 1.45), (12.6, 1.85), (14.6, 1.85), (15, 1.6)]), 11.0, 28)
        for x, z in places:
            with p.placed(at(x, z)):
                for y in (9.9, 10.7, 11.5):
                    collar(p, "Hardware", y, y + 0.45, 1.46, 1.46, 0.3, sides=28)
                collar(p, "Primary", 13.1, 14.1, 1.83, 1.83, 0.16, sides=28, chamfer=0.06)
                scars_on(p, round_face([(12.6, 1.87), (14.6, 1.87)]), (0, math.tau), (12.8, 14.4), 5, "Detail")
    with p.group("Anchor block"):
        plate(p, "Secondary", -15.0, -10.6, 5.3, 3.3, 1.0, 0.4)
        for z in (-1.4, 0.0, 1.4):
            p.slab("Hardware", cross(-14.9, 0, z), box(-3.4, -0.3, 3.4, 0.3, 0.1), 0.1, 0.02)
        scars(p, top(3.32, -12.6), 3.0, 0.8, 5, "Hardware")
    return p
