"""Tribute: the Warlord mortar. The crown jewels of everyone who lost: a chest of gold with cut stones, and a crown on each pipe."""

import math

from mathutils import Vector

from kit.blend import FLAT, spot
from kit.kit import Part, box, frame
from kit.mortar import DECK, TUBES, base, gun, pipe
from kit.weapon import SIDES, collar, cross, front

GRADE = "Warlord"
STYLE = "Carpet"
GLOW = "#ff3d57"
#         crimson velvet, old gold, emerald, black, pearl
COLORS = ("#741f2c", "#c59a3a", "#1f7f5f", "#18171a", "#d9d2c0")


def gem(p, channel, place, w, h, deep=0.4):
    """A cut stone in a gold setting."""
    p.slab("Secondary", place, box(-w - 0.22, -h - 0.22, w + 0.22, h + 0.22, min(w, h) * 0.6), 0.25, 0.08)
    p.slab(channel, place, box(-w, -h, w, h, min(w, h) * 0.6), 0.2 + deep, deep * 0.8)


def build():
    p = Part("WarlordMortar", (16, 20, 20), seed=513)
    base(p, STYLE)
    with p.group("Gold bands with stones"):
        for y in (-5.4, 0, 5.4):
            for _, s in SIDES:
                path = [(s * 7.68, y, -8.7), (s * 7.72, y, -7.6)]
                p.bent("Secondary", path, [1.5, 1.5], 0.3, (0, 1, 0), 0.08)
                gem(p, "Glow" if y == 0 else "Accent", frame((s * 7.45, y, -5.6), (0, s, 0), (0, 0, 1)), 0.7, 0.3, 0.2)
        for x in (-3.6, 0, 3.6):
            gem(p, "Glow" if x == 0 else "Accent", front(8.75, x, -5.65), 0.95, 0.42)
    with p.group("Great cross with stones"):
        place = frame((0, 7.0, -1.9), (-1, 0, 0), (0, 0.12, 1))
        for k in range(4):
            a = math.tau * k / 4
            u, v = Vector((math.cos(a), math.sin(a))), Vector((-math.sin(a), math.cos(a)))
            arm = [(0.3, -0.55), (2.0, -0.6), (2.5, -1.15), (3.05, -0.75), (3.2, 0), (3.05, 0.75), (2.5, 1.15), (2.0, 0.6), (0.3, 0.55)]
            p.slab("Secondary", place, [tuple(u * x + v * y) for x, y in arm], 0.9, 0.2, both=True)
            q = u * 2.45
            p.slab("Accent" if k % 2 else "Glow", place, [(q.x + x, q.y + y) for x, y in box(-0.55, -0.55, 0.55, 0.55, 0.28)], 0.95, 0.25)
            q = u * 1.25
            p.slab("Detail", place, [(q.x + x, q.y + y) for x, y in box(-0.3, -0.3, 0.3, 0.3, 0.14)], 0.8, 0.18)
        p.slab("Primary", place, box(-0.9, -0.9, 0.9, 0.9, 0.4), 1.1, 0.3)
    with p.group("Three gold pipes"):
        for x in TUBES:
            with p.placed(pipe(STYLE, x)):
                gun(p, STYLE, "Secondary", [(-14.2, 1.4), (-13.8, 1.66), (-9.0, 1.66), (-8.8, 1.55), (-1.8, 1.55), (-1.6, 1.64), (-0.1, 1.64), (0, 1.55)], "Primary", 28)
                for y in (-10.2, -6.4, -4.4):
                    collar(p, "Primary", y, y + 0.9, 1.54, 1.54, 0.16, sides=28, chamfer=0.05)
    with p.group("Crown on each pipe"):
        for x in TUBES:
            with p.placed(pipe(STYLE, x)):
                for k in range(6):
                    a = math.tau * (k + 0.5) / 6
                    t = (-math.sin(a), 0, math.cos(a))
                    p.bent("Secondary", [spot(a, 1.6, -2.3), spot(a, 1.68, -1.2), spot(a, 1.72, -0.3)], [1.6, 1.1, 0.16], 0.2, t, 0.05)
                    p.turned("Detail", spot(a, 1.62, -0.42), spot(a, 1.98 if abs(math.cos(a)) > 0.9 else 2.0, -0.42), [(0, 0.24), (0.5, 0.26), (1, 0.12)], 8)
                    p.turned("Glow" if k % 3 == 0 else "Accent", spot(a, 1.6, -1.75), spot(a, 1.95, -1.75), [(0, 0.34), (0.5, 0.34), (1, 0.16)], 8)
    with p.group("Frame around the pipes"), p.placed(pipe(STYLE)):
        for y in (-3.4, -8.4):
            for s in (1, -1):
                bar = [(-5.6, 1.4 * s), (5.6, 1.4 * s), (5.6, 1.8 * s), (5.0, 2.3 * s), (-5.0, 2.3 * s), (-5.6, 1.8 * s)]
                p.slab("Hardware", cross(y), bar[::s], 1.0, 0.14, both=True)
    with p.group("Chest of coins"):
        p.loft("Primary", FLAT, [[(x, y - 6.4, z) for x, y in box(-w, -d, w, d, 0.4)] for z, w, d in ((DECK - 0.3, 5.6, 1.7), (-1.6, 6.0, 2.1), (-1.6, 5.4, 1.6), (-2.4, 5.4, 1.6))])
        for x in (-4.0, 0, 4.0):
            p.bent("Secondary", [(x, -8.25, DECK), (x, -8.6, -1.5), (x, -8.0, -1.2)], [0.9] * 3, 0.3, (1, 0, 0), 0.08)
        p.turned("Secondary", (0, -8.4, -3.0), (0, -9.0, -3.0), [(0, 0.9), (0.6, 0.9), (1, 0.6)], 16)
        for i in range(46):
            x, y = p.random.uniform(-4.9, 4.9), -6.4 + p.random.uniform(-1.3, 1.3)
            z = -1.9 + 1.5 * (1 - (x / 5.4) ** 2) + p.random.uniform(-0.1, 0.1)
            n = Vector((p.random.uniform(-0.5, 0.5), p.random.uniform(-0.6, 0.6), 1)).normalized() * 0.14
            p.turned("Secondary", Vector((x, y, z)) - n, Vector((x, y, z)) + n, [(0, 0.62), (0.5, 0.68), (1, 0.62)], 10)
        p.loft("Secondary", FLAT, [[(x * k, y * k - 6.4, z) for x, y in box(-5.3, -1.5, 5.3, 1.5, 0.5)] for z, k in ((-2.3, 1), (-1.5, 0.85), (-0.7, 0.45))])
    with p.group("Gold chain"):
        for s in (-1, 1):
            for i in range(9):
                t = i / 8
                c = Vector((s * (5.4 - 3.0 * t), 5.0 + 1.6 * math.sin(math.pi * t) + 1.2 * t, DECK + 0.25))
                w = Vector((0.2, 0.3, 1)).normalized() if i % 2 else Vector((0, 1, 0.25)).normalized()
                p.turned("Secondary", c - w * 0.16, c + w * 0.16, [(0, 0.42), (0.5, 0.52), (1, 0.42)], 10)
    return p
