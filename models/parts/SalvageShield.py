"""Satellite Dish: the Salvage shield. A dish of eight leaves from a roof. One is gone, one is from another dish, and the feed is a tin can."""

import math

from mathutils import Vector

from kit.block import TOP, on
from kit.dish import aim, base, leaf, rib, spot, strut
from kit.kit import Part, box

GRADE = "Salvage"


def bowl(r):
    return 0.07 * r * r


def build():
    p = Part("SalvageShield", (14, 14, 14), seed=902)
    base(p)
    at = aim((0, -0.7, 1.6), 0.42)
    # Seven leaves, with gaps between them.
    for i in range(8):
        if i == 1:
            continue
        a = math.pi * i / 4 + 0.06
        leaf(p, "Accent" if i == 4 else "Primary", at, 1.6, 4.8 if i != 3 else 4.2, a, a + math.pi / 4 - 0.12, bowl)
    for i in range(8):
        rib(p, "Accent", at, math.pi * i / 4, 1.0, 4.9, bowl, 0.34, 0.18, 0.75)
    # A hoop holds the ribs together. It is broken at the hole.
    hoop = [at @ spot(3.5, math.pi * (i + 4.2) / 8, bowl(3.5) - 0.75) for i in range(14)]
    p.horn("Accent", hoop, [0.26], 10)
    p.turned("Primary", at @ Vector((0, 0, -1.2)), at @ Vector((0, 0, 0.6)), [(0, 1.5), (0.3, 1.9), (0.8, 1.9), (1, 1.4)], 20)
    # The feed on three legs: a can with a lid.
    for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        p.hose([at @ spot(4.0, a, bowl(4.0)), at @ spot(2.6, a, 3.2), at @ spot(0.6, a, 4.3)], 0.2, "Accent")
    can = [(0, 0.5), (0.1, 0.95), (0.25, 0.95), (0.28, 0.85), (0.5, 0.85), (0.53, 0.95), (0.6, 0.95), (0.63, 0.85), (0.9, 0.85), (0.93, 1.0), (1, 1.0)]
    p.turned("Primary", at @ Vector((0, 0, 3.1)), at @ Vector((0, 0, 5.0)), can, 18)
    # The yoke: two arms of square pipe and an axle.
    for s in (1, -1):
        arm = on(TOP, -3.0, 0, s * 1.9, -1.2)
        p.slab("Primary", arm, box(-0.45, -1.1, 0.45, 1.1, 0.2), 4.0, 0.2, both=True)
        p.bolt(arm, 0, 0, 4.0, 0.35)
    axle = [(0, 0.5), (0.05, 0.8), (0.12, 0.8), (0.14, 0.5), (0.86, 0.5), (0.88, 0.8), (0.95, 0.8), (1, 0.5)]
    p.turned("Accent", (-2.9, -1.4, 0.2), (2.9, -1.4, 0.2), axle, 16)
    p.slab("Primary", on(TOP, -2.9), box(-2.7, -3.3, 2.7, 1.6, 0.6), 0.9, 0.2, both=True)
    strut(p, (0, -2.4, -2.4), at @ Vector((0, -2.9, bowl(2.9) - 0.6)), 0.6)
    # The receiver box, with a strap around it.
    p.slab("Primary", on(TOP, -2.2, 0, 0, -4.1), box(-2.0, -1.3, 2.0, 1.3, 0.35), 3.0, 0.25, both=True)
    p.slab("Accent", on(TOP, -1.2, 0, 0, -4.1), box(-2.15, -1.45, 2.15, 1.45, 0.4), 0.5, 0.12, both=True)
    p.hose([(1.2, -4.2, 0.6), (1.6, -3.9, 2.2), (0.8, -3.0, 2.4), at @ Vector((0.4, 0.4, -1.0))], 0.26)
    p.hose([(-1.2, -4.2, 0.6), (-2.2, -4.2, 1.6), (-3.2, -3.0, 0.2), (-3.0, -1.4, -2.6)], 0.26)
    return p
