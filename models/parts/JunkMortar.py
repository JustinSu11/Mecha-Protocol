"""Stovepipe: the Junk mortar. A wood stove that somebody bolted to a turntable, and its chimney is the barrel."""

import math

from kit.blend import FLAT, round_face, scars_on, spot
from kit.kit import Part, box
from kit.mortar import DECK, base, gun, pipe
from kit.weapon import collar, right, top, front

GRADE = "Junk"
STYLE = "Mortar"
#         cast iron, chipped enamel, rust, soot black, bare tin
COLORS = ("#4d4a47", "#d2c8ac", "#a5562c", "#1b1a1a", "#8f8b83")


def build():
    p = Part("JunkMortar", (16, 20, 20), seed=501)
    base(p, STYLE, strip="Secondary")
    with p.group("Stove front with its door"):
        p.loft("Primary", FLAT, [[(x, y, z) for x, z in box(-w, -5.6, w, h, 0.8)] for y, w, h in ((3.0, 4.6, -0.6), (8.2, 4.6, -0.6), (8.6, 4.2, -1.0))])
        p.slab("Hardware", front(8.5, 0, -3.0), box(-3.3, -1.9, 3.3, 1.6, 0.5), 0.5, 0.14)
        p.slab("Accent", front(8.9, 0, -3.0), box(-2.5, -1.2, 2.5, 0.95, 0.4), 0.25, 0.06)
        for x in (-1.2, 0, 1.2):
            p.slab("Hardware", front(9.0, x, -3.0), box(-0.16, -1.3, 0.16, 1.05), 0.3, 0.04)
        for z in (-4.0, -2.2):
            p.turned("Detail", (-3.5, 8.95, z - 0.45), (-3.5, 8.95, z + 0.45), [(0, 0.25), (1, 0.25)], 10)
        p.horn("Detail", [(3.0, 8.9, -3.6), (3.2, 9.6, -3.2), (3.2, 9.6, -2.6), (3.0, 8.9, -2.2)], [0.2] * 3, 8)
        p.slab("Hardware", top(-6.3), box(-3.8, 8.3, 3.8, 9.9, 0.4), 0.5, 0.12)
    with p.group("Chimney pipe in odd sheets"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Primary", [(-13.4, 2.8), (-13.0, 3.4), (-0.8, 3.4), (-0.6, 3.75), (-0.15, 3.75), (0, 3.5)])
        for y0, y1, c in ((-4.6, -1.6, "Accent"), (-8.6, -5.4, "Secondary")):
            collar(p, c, y0, y1, 3.38, 3.38, 0.2, sides=36, chamfer=0.06)
        for y in (-5.3, -1.5):
            for k in range(3):
                collar(p, "Primary", y + k * 0.28, y + k * 0.28 + 0.2, 3.36, 3.36, 0.34, sides=36, chamfer=0.06)
        scars_on(p, round_face([(-5, 3.6), (-1.6, 3.6)]), (0, math.tau), (-4.4, -1.9), 8, "Hardware")
        scars_on(p, round_face([(-9, 3.6), (-5, 3.6)]), (0, math.tau), (-8.3, -5.7), 10, "Accent")
    with p.group("Torn rain cap"), p.placed(pipe(STYLE)):
        for k in range(9):
            if k == 6:
                continue
            a = math.tau * k / 9 + 0.2
            p.bent("Accent", [spot(a, 3.6, -1.2), spot(a, 4.0, -0.5), spot(a, 4.75, 0.0 - 0.3 * (k % 2))], [2.5, 2.7, 1.5], 0.24, (-math.sin(a), 0, math.cos(a)), 0.07)
    with p.group("Kettle on the hot plate"):
        p.slab("Hardware", top(DECK - 0.1, -6.3), box(-6.2, -1.6, 6.2, 2.0, 0.6), 0.6, 0.15)
        c = (3.0, -6.3)
        p.turned("Secondary", (*c, DECK + 0.4), (*c, DECK + 5.2), [(0, 1.75), (0.06, 1.95), (0.5, 1.8), (0.8, 1.45), (0.82, 1.6), (0.88, 1.6), (0.97, 0.9), (1, 0.4)], 24)
        p.turned("Hardware", (*c, DECK + 5.1), (*c, DECK + 5.8), [(0, 0.3), (0.4, 0.45), (1, 0.3)], 10)
        p.horn("Secondary", [(4.5, -6.3, DECK + 2.0), (5.8, -6.3, DECK + 2.8), (6.6, -6.3, DECK + 4.2)], [0.65, 0.45, 0.35], 10)
        p.horn("Hardware", [(1.6, -6.3, DECK + 4.0), (0.4, -6.3, DECK + 3.6), (0.2, -6.3, DECK + 2.0), (1.4, -6.3, DECK + 1.2)], [0.25] * 3, 8)
    with p.group("Firewood"):
        for x, z in ((-5.0, 1.2), (-3.2, 1.2), (-1.4, 1.2), (-4.1, 2.75), (-2.3, 2.75)):
            p.turned("Accent", (x, -8.6, DECK + z), (x, -4.6, DECK + z), [(0, 0.8), (0.04, 0.92), (0.5, 0.86), (0.96, 0.94), (1, 0.8)], 9)
            p.turned("Secondary", (x, -8.55, DECK + z), (x, -8.72, DECK + z), [(0, 0.74), (1, 0.7)], 9)
        p.slab("Hardware", right(-6.15), [(-8.3, DECK), (-4.9, DECK), (-4.9, DECK + 3.6), (-8.3, DECK + 3.6)], 0.3, 0.08, both=True)
    return p
