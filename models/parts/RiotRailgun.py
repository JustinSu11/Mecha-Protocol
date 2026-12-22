"""Curfew: the Riot railgun. A town siren: two stacked white saucers with one light between them, and long thin rails under a
scope."""

import math

from mathutils import Vector

from kit.kit import Part
from kit.railgun import KEEL, cuff, gun, scope
from kit.shell import CHIPS, chips
from kit.weapon import right

GRADE = "Riot"
MUZZLE = (0, 23.0, 0)
GLOW = "#6fb4ff"
#         siren white, steel blue, signal orange, black, gray steel
COLORS = ("#d3d5d1", "#4f6377", "#c8431f", "#1b1c1f", "#8d9296")

SPINE = [(0, -15.4, 2.0), (0, -6, 2.0), (0, 4, 1.95), (0, 12, 1.85), (0, 23.6, 1.6)]
WIDTHS = [(1.6, 1.5), (2.2, 1.8), (1.7, 1.6), (1.25, 1.2), (0.8, 0.75)]
LOW = [(1.1, 1.1), (2.0, 1.9), (1.2, 1.3), (0.8, 0.8)]


def build():
    p = Part("RiotRailgun", (10, 48, 10), seed=229)
    gun(p, 4, SPINE, WIDTHS, KEEL, LOW, back=-17)
    with p.group("Two siren saucers"):
        c = Vector((0, -19.1, 0))
        steps = [(0.0, 4.2), (0.1, 4.78), (0.36, 4.85), (0.4, 4.72), (0.46, 4.72), (0.5, 4.85), (0.62, 4.75), (0.86, 3.4), (1, 2.6)]
        for s in (1, -1):
            a, b = c + Vector((0, 0, 0.95 * s)), c + Vector((0, 0, 4.35 * s))
            p.turned("Primary", a, b, steps, 40)
            p.turned("Secondary", b - Vector((0, 0, 0.1 * s)), c + Vector((0, 0, 4.95 * s)), [(0, 1.9), (0.6, 1.9), (1, 1.5)], 24)
            for i in range(8):
                t = math.tau * (i + 0.5) / 8
                q = c + Vector((math.cos(t) * 3.9, math.sin(t) * 3.9, 3.2 * s))
                p.turned("Hardware", q, q + Vector((math.cos(t) * 0.15, math.sin(t) * 0.15, 0.6 * s)), [(0, 0.24), (1, 0.2)], 6)
    with p.group("Light between the saucers"):
        p.turned("Hardware", c - Vector((0, 0, 1.1)), c + Vector((0, 0, 1.1)), [(0, 2.6), (1, 2.6)], 28)
        p.turned("Glow", c - Vector((0, 0, 0.45)), c + Vector((0, 0, 0.45)), [(0, 3.7), (1, 3.7)], 32)
        for i in range(14):
            t = math.tau * i / 14
            q = c + Vector((math.cos(t) * 3.85, math.sin(t) * 3.85, 0))
            p.turned("Hardware", q - Vector((0, 0, 1.2)), q + Vector((0, 0, 1.2)), [(0, 0.22), (1, 0.22)], 6)
    with p.group("Warning bands"):
        for y, s, half, high in ((19.4, 1, 1.1, 2.65), (17.2, 1, 1.15, 2.75), (16.4, -1, 1.1, 2.7), (14.2, -1, 1.2, 2.8)):
            cuff(p, y, s, half, high)
    with p.group("Scope"):
        scope(p, 4.05, channel="Hardware")
        for y in (-10.6, -4.6):
            p.slab("Secondary", right(-0.7), [(y - 1.0, 2.9), (y + 1.0, 2.9), (y + 0.5, 3.4), (y + 0.5, 4.5), (y - 0.5, 4.5), (y - 0.5, 3.4)], 1.4, 0.12, both=True)
    chips(p, CHIPS[3], 5)
    return p
