"""Sky Burial: the Extinction mortar. A nest of bones around the pipe, and a ring of pale feathers at its mouth."""

import math

from kit.kit import Part
from kit.mortar import DECK, base, deck, pipe
from kit.weapon import around, collar, front, top

GRADE = "Extinction"
GLOW = "#e4ddff"


def build():
    p = Part("ExtinctionMortar", (16, 20, 20), seed=457)
    hip = [(-5.0, -7.1), (5.0, -7.1), (3.6, -3.6), (4.2, 0.6), (2.6, 3.8), (-2.6, 3.8), (-4.2, 0.6), (-3.6, -3.6)]
    base(p, "Mortar", hip, 0)
    with p.placed(pipe("Mortar")):
        for i in range(14):
            a = math.pi * 2 * i / 14
            c, s = math.cos(a), math.sin(a)
            long = 0.0 if i % 2 else 0.35
            feather = [(c * 3.5, -3.4, s * 3.5), (c * 4.0, -2.2, s * 4.0), (c * 4.35, -1.0, s * 4.35), (c * 4.45, long - 0.2, s * 4.45)]
            p.horn("Glow", feather, [0.35, 0.72, 0.62, 0.05], 6, 0.16, (-s, 0, c))
            p.horn("Accent", [(c * 3.5, -3.6, s * 3.5), (c * 4.2, -2.0, s * 4.2), (c * 4.5, -0.8, s * 4.5)], [0.16, 0.13, 0.03], 8)
        collar(p, "Primary", -4.5, -3.0, 3.35, 3.35, 1.0, sides=24, chamfer=0.3)
        collar(p, "Primary", -1.5, -0.05, 3.35, 3.35, 0.35, sides=36)
        # Vertebrae up the back, with ribs that reach around the pipe.
        for k in range(5):
            y = -12.6 + k * 1.75
            p.slab("Primary", top(3.3), [(-1.1, y - 0.7), (1.1, y - 0.7), (0.8, y + 0.7), (-0.8, y + 0.7)], 1.1, 0.25)
            p.horn("Accent", [(0, y, 4.0), (0, y - 0.5, 5.0), (0, y - 1.5, 5.7)], [0.6, 0.45, 0.04], 6, 0.5, (0, 1, 0))
            for x in (-1, 1):
                rib = [(x * 0.8, y, 3.9), (x * 3.0, y + 0.1, 2.9), (x * 3.95, y + 0.3, 0.4), (x * 3.2, y + 0.6, -2.2), (x * 1.4, y + 0.9, -3.6)]
                p.horn("Accent", rib, [0.4, 0.42, 0.4, 0.34, 0.05], 8, 0.8)
    # Claws hold the base from below.
    for x in (-1, 1):
        for y in (-1, 1):
            p.turned("Primary", (x * 5.2, y * 6.2, -7.5), (x * 5.6, y * 6.8, -5.6), [(0, 1.5), (0.4, 1.5), (0.8, 1.2), (1, 0.8)], 12)
            p.bones("Primary", [(x * 5.4, y * 6.6, -6.3), (x * 6.4, y * 8.0, -5.6), (x * 6.7, y * 8.9, -7.4)], [0.9, 0.8, 0.6], "Accent")
            p.horn("Accent", [(x * 6.7, y * 8.8, -7.2), (x * 6.8, y * 9.3, -8.4), (x * 6.6, y * 9.2, -9.95)], [0.7, 0.55, 0.04], 8)
    # A bird's skull looks out over the front of the base.
    p.horn("Accent", [(0, 5.0, -4.8), (0, 6.6, -4.6), (0, 8.2, -5.4), (0, 9.7, -7.4)], [1.3, 1.5, 0.95, 0.05], 10, 0.8)
    p.slab("Primary", top(DECK - 0.05), [(-2.4, 4.8), (2.4, 4.8), (1.6, 7.6), (-1.6, 7.6)], 1.3, 0.3)
    for x in (-1, 1):
        p.turned("Primary", (x * 0.9, 6.9, -4.4), (x * 1.5, 7.1, -4.1), [(0, 0.5), (0.6, 0.55), (0.6, 0.35), (0.5, 0.2), (0.5, 0.05)], 14)
    deck(p, front=False)
    return p
