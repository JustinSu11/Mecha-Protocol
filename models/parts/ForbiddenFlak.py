"""Icarus: the Forbidden flak gun. A raven with its wings folded back sits on the gun, and the sun has set its feathers on fire."""

import math

from mathutils import Vector

from kit.blend import FLAT, round_face, scars_on
from kit.flak import at, base, cartridge, guns
from kit.kit import Part
from kit.weapon import SIDES, collar, cross

GRADE = "Forbidden"
STYLE = "Airburst"
GLOW = "#ffa02e"
#         raven blue, violet sheen, old bronze, black, dark horn
COLORS = ("#2b3245", "#4b3a5e", "#8a6a3a", "#101116", "#5d5f69")


def feather(p, channel, a, b, wide, up, burnt=False):
    """A long feather from a to b, with a shaft. A burnt one glows at its tip."""
    a, b, up = Vector(a), Vector(b), Vector(up)
    way = b - a
    side = way.cross(up).normalized()
    p.bent(channel, [a, a + way * 0.35 + up * 0.12, a + way * 0.8 + up * 0.05, b], [wide * 0.7, wide, wide * 0.8, 0.12], 0.2, side, 0.05)
    if burnt:
        p.bent("Glow", [a + way * 0.78 + up * 0.08, a + way * 0.9 + up * 0.06, b + way.normalized() * 0.25], [wide * 0.86, wide * 0.6, 0.06], 0.26, side, 0.03)


def build():
    p = Part("ForbiddenFlak", (12, 30, 14), seed=623)
    base(p, scratch="Detail", back=-9.0)
    with p.group("Body of the raven"):
        rings = []
        for y, w, h, z in ((-13.0, 1.0, 0.7, 0.4), (-11.0, 2.4, 2.0, 0.3), (-8.4, 3.4, 3.4, 0.2), (-6.0, 3.5, 4.2, 0.2), (-4.4, 3.1, 4.6, 0.2)):
            rings.append([(math.cos(math.tau * k / 14) * w, y, z + math.sin(math.tau * k / 14) * h) for k in range(14)])
        p.loft("Primary", FLAT, rings)
    with p.group("Folded wings"):
        for _, s in SIDES:
            # Rows of feathers, the longest at the bottom. Each row lies on top of the one behind it.
            for row, (count, x0, y0, long, wide) in enumerate(((6, 3.7, -6.4, 7.6, 1.5), (6, 4.2, -5.9, 5.0, 1.4), (5, 4.65, -5.5, 2.9, 1.3))):
                for k in range(count):
                    t = k / (count - 1)
                    z = 3.9 - 6.0 * t + 0.35 * row
                    a = (s * (x0 + 0.5 * math.sin(math.pi * t)), y0, z)
                    b = (s * (x0 + 0.25 - 1.2 * t * (row == 0)), max(y0 - long * (1.0 + 0.12 * t), -14.7), z + 0.5 - 1.5 * t)
                    feather(p, ("Primary", "Secondary", "Primary")[row], a, b, wide, (s, 0, 0), burnt=row == 0 or (row == 1 and k % 2 == 0))
            x = sorted((s * 3.0, s * 4.9))
            p.loft("Primary", FLAT, [[(q, y, z) for y, z in ((-7.2, -2.0), (-4.9, -2.4), (-4.9, 4.2), (-7.0, 4.4))] for q in x])
            shoulder = [(s * 3.4, -5.0, 4.4), (s * 4.7, -5.6, 3.2), (s * 5.2, -5.7, 0.6), (s * 4.6, -5.5, -2.4)]
            p.horn("Primary", shoulder, [0.75, 0.85, 0.5], 10)
    with p.group("Tail"):
        for k in range(5):
            t = k / 2 - 1
            feather(p, "Hardware", (t * 1.0, -11.4, 0.7 - abs(t) * 0.2), (t * 2.4, -14.6, 0.2 - abs(t) * 0.3), 1.3, (0, 0, 1), burnt=k % 2 == 1)
    with p.group("Raven's head"):
        rings = []
        for y, w, h, z in ((-2.6, 2.3, 1.2, 4.6), (-0.8, 2.0, 1.45, 5.0), (1.0, 1.75, 1.6, 5.3), (2.6, 1.5, 1.4, 5.3), (3.8, 0.95, 0.85, 5.05)):
            rings.append([(math.cos(math.tau * k / 12) * w, y, z + math.sin(math.tau * k / 12) * h) for k in range(12)])
        p.loft("Primary", FLAT, rings)
        for up, tip in ((1, 4.1), (-1, 4.2)):
            beak = []
            for y, w, z0, z1 in (((3.2, 0.95, 5.0, 5.95), (5.0, 0.75, 5.0, 5.9), (6.8, 0.45, 4.75, 5.4), (8.0, 0.1, 4.2, 4.5)) if up > 0 else ((3.2, 0.85, 4.2, 4.8), (5.0, 0.6, 3.95, 4.4), (6.9, 0.12, 3.75, 3.95))):
                beak.append([(-w, y, z0), (w, y, z0), (w * 0.8, y, (z0 + z1) / 2 + 0.1), (0, y, z1), (-w * 0.8, y, (z0 + z1) / 2 + 0.1)] if up > 0 else [(-w, y, z1), (-w * 0.7, y, z0), (w * 0.7, y, z0), (w, y, z1)])
            p.loft("Hardware", FLAT, beak)
        for _, s in SIDES:
            p.turned("Accent", (s * 1.2, 2.2, 5.6), (s * 1.62, 2.3, 5.68), [(0, 0.5), (1, 0.42)], 14)
            p.turned("Glow", (s * 1.25, 2.2, 5.6), (s * 1.75, 2.32, 5.7), [(0, 0.32), (1, 0.18)], 12)
            for k in range(4):
                feather(p, "Secondary", (s * (0.6 + 0.35 * k), 0.9 - 0.5 * k, 6.6 - 0.42 * k), (s * (0.9 + 0.5 * k), -2.6 - 0.3 * k, 6.1 - 0.5 * k), 0.8, (s * 0.4, 0, 1))
    with p.group("Two fat barrels"):
        places = guns(p, STYLE, ("Hardware", [(4.8, 1.9), (5.2, 2.05), (6.6, 2.05), (6.8, 1.7), (12.2, 1.65), (12.5, 2.2), (14.5, 2.3), (15, 2.0)]), 11.0, 28)
        for x, z in places:
            with p.placed(at(x, z)):
                for y in (7.4, 9.4, 11.4):
                    collar(p, "Accent", y, y + 0.5, 1.68, 1.68, 0.24, sides=28)
                collar(p, "Glow", 13.2, 13.5, 2.22, 2.22, 0.12, sides=28, chamfer=0.03)
                scars_on(p, round_face([(5.2, 2.07), (6.6, 2.07)]), (0, math.tau), (5.5, 6.4), 5, "Detail")
    with p.group("Claws on the barrels"):
        for x, z in places:
            for k in (-1, 0, 1):
                y = 9.0 + k * 1.5
                p.horn("Detail", [(x * 0.5, 5.2, 2.6), (x + k * 0.1, 7.0 + k * 0.6, 2.7), (x + 0.2 * k, y, 2.4), (x * 1.3, y + 0.6, 1.9)], [0.42, 0.36, 0.08], 8)
    with p.group("Two fat rounds on each side"):
        for _, s in SIDES:
            for z in (-3.9,):
                cartridge(p, "Accent", s * 2.4, z, -11.6, -5.0, 0.95)
            p.slab("Hardware", cross(-7.4, s * 2.4, -3.6), [(-1.1, -0.6), (1.1, -0.6), (1.1, 1.6), (-1.1, 1.6)], 0.9, 0.12, both=True)
    return p
