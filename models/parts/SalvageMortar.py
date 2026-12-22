"""Trash Chute: the Salvage mortar. A dumpster with fork pockets and its lid thrown open, and three rubble chutes stick out of it."""

import math

from mathutils import Vector

from kit.blend import round_face, scars, scars_on
from kit.kit import Part, box, frame
from kit.mortar import DECK, TUBES, base, gun, pipe
from kit.weapon import SIDES, collar, cross

GRADE = "Salvage"
STYLE = "Carpet"
#         dumpster green, dirty spray paint, chute yellow, black bags, bare steel
COLORS = ("#33694a", "#c4c0ae", "#c9982b", "#1c1d1e", "#83878a")


def build():
    p = Part("SalvageMortar", (16, 20, 20), seed=503)
    base(p, STYLE, strip="Secondary")
    with p.group("Dumpster front"):
        front = frame((0, 5.2, DECK), (-1, 0, 0), (0, 0.34, 1))
        p.slab("Primary", front, [(-6.6, -0.3), (6.6, -0.3), (6.6, 4.4), (-6.6, 4.4)], 0.8, 0.2, both=True)
        for x in (-5.6, -2.8, 0, 2.8, 5.6):
            p.slab("Primary", front, box(x - 0.42, -0.2, x + 0.42, 4.2, 0.1), 1.25, 0.2)
        p.slab("Hardware", front, box(-6.95, 3.9, 6.95, 4.9, 0.25), 1.3, 0.2, both=True)
        scars(p, frame((0, 6.0, DECK + 0.02), (-1, 0, 0), (0, 0.34, 1)), 5.2, 1.4, 10)
    with p.group("Sprayed arrow"):
        mark = frame((0, 6.05, DECK), (-1, 0, 0), (0, 0.34, 1))
        for x in (-4.2, 1.4):
            for points in ([(x, 0.8), (x + 1.4, 3.3)], [(x + 1.4, 3.3), (x + 2.8, 0.8)]):
                p.bent("Secondary", [mark @ Vector((a, b, 0.5)) for a, b in points], [0.55, 0.45], 0.1, (1, 0, 0), 0.02)
    with p.group("Fork pockets"):
        for _, s in SIDES:
            x = s * 7.15
            p.slab("Primary", cross(8.0, x * 0.93, -3.3), box(-1.0, -1.1, 1.0, 1.1, 0.25), 11.0, 0.2, both=True)
            p.slab("Hardware", cross(8.05, x * 0.93, -3.3), box(-0.65, -0.72, 0.65, 0.72, 0.15), 11.2, 0.1, both=True)
    with p.group("Lid, thrown open"):
        lid = frame((0, -6.6, DECK + 2.6), (1, 0, 0), (0, -0.42, 1))
        p.slab("Primary", lid, p.chipped([(-6.6, -2.8), (6.6, -2.8), (6.6, 1.0), (4.9, 6.0), (4.3, 6.6), (-4.3, 6.6), (-4.9, 6.0), (-6.6, 1.0)], 3), 0.6, 0.2, both=True)
        for x in (-4.4, 0, 4.4):
            p.slab("Primary", lid, box(x - 0.5, -1.0, x + 0.5, 6.0, 0.2), 0.95, 0.2, both=True)
        for x in (-5.4, 5.4):
            p.turned("Hardware", (x - 0.8, -6.5, DECK + 0.6), (x + 0.8, -6.5, DECK + 0.6), [(0, 0.7), (1, 0.7)], 14)
    with p.group("Three rubble chutes"):
        for x in TUBES:
            with p.placed(pipe(STYLE, x)):
                gun(p, STYLE, "Accent", [(-14.2, 1.5), (-13.8, 1.6), (-0.9, 1.6), (-0.7, 1.66), (-0.1, 1.66), (0, 1.6)], "Secondary", 28)
                for k in range(4):
                    y = -1.5 - 2.6 * k
                    p.turned("Accent", (0, y - 2.1, 0), (0, y, 0), [(0, 1.5), (0.03, 1.64), (0.8, 1.72), (1, 1.72), (1, 1.5)], 28)
                collar(p, "Hardware", -0.95, -0.1, 1.6, 1.6, 0.13, sides=28, chamfer=0.05)
                scars_on(p, round_face([(-9, 1.66), (-1.5, 1.7)]), (0, math.tau), (-6.0, -1.8), 4, "Hardware")
    with p.group("Chains between the chutes"), p.placed(pipe(STYLE)):
        for y in (-1.6, -6.8):
            for s in (1, -1):
                p.slab("Hardware", cross(y, 0, s * 1.75), box(-5.0, -0.3, 5.0, 0.3, 0.12), 0.7, 0.1, both=True)
    with p.group("Bags and scrap"):
        for x, y, z, r in ((-4.6, 2.6, 1.2, 1.7), (4.7, 2.4, 1.0, 1.6), (-1.7, 3.4, 0.7, 1.3), (1.9, 3.3, 0.8, 1.3), (-4.4, -4.0, 1.0, 1.8), (4.2, -4.0, 1.2, 1.7)):
            p.boulder("Hardware", (x, y, DECK + z), (r, r * 0.8, r * 0.95))
        p.turned("Detail", (2.8, -4.6, DECK + 1.0), (6.0, -4.8, DECK + 5.2), [(0, 0.3), (1, 0.3)], 8)
    return p
