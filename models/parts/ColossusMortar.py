"""Skyfall: the Colossus mortar. A cliff with a well in it, and daylight at the bottom of the well."""

import math

from kit.kit import Part, box
from kit.mortar import base, pipe
from kit.weapon import around, collar, front, right

GRADE = "Colossus"
GLOW = "#8fd3ff"


def build():
    p = Part("ColossusMortar", (16, 20, 20), seed=443)
    base(p, "Mortar", box(-5.4, -7.1, 5.4, 3.9, 1.6), 2)
    with p.placed(pipe("Mortar")):
        # The sky stands deep in the bore, below the end of a shell, and it lights the wall up to the rim.
        p.turned("Glow", (0, -4.7, 0), (0, -1.0, 0), [(0, 2.7), (0.94, 2.7), (1, 2.6), (0.94, 2.5), (0.16, 2.3), (0.16, 0.05)], 36)
        # The rim: eight cast blocks around the mouth, none of them quite the same.
        for i in range(8):
            a = math.pi * 2 * i / 8
            reach = 1.45 + (i * 3 % 4) * 0.12
            q = around(a, 3.15, 0)
            p.slab("Primary", q, p.chipped([(-2.5, -1.5), (-0.35, -1.5), (-0.02, -1.1), (-0.02, 1.1), (-0.35, 1.5), (-2.5, 1.5)], 1 if i % 3 == 0 else 0, 0.5), reach, 0.28)
            p.bolt(q, -1.2, 0, reach, 0.32)
        collar(p, "Accent", -2.75, -2.45, 3.35, 3.35, 1.25, sides=36)
        for y0, y1, thick in ((-8.4, -4.7, 0.85), (-12.6, -9.0, 0.6)):
            collar(p, "Primary", y0, y1, 3.35, 3.35, thick, sides=8, chamfer=0.3)
            collar(p, "Accent", (y0 + y1) / 2 - 0.3, (y0 + y1) / 2 + 0.3, 3.35, 3.35, thick + 0.2, sides=8)
    # Buttresses like cliffs at the back, and boulders that fell on the base.
    for x in (-1, 1):
        rock = [(-9.2, -7.3), (-4.4, -7.3), (-4.4, -1.4), (-5.4, 0.8), (-7.0, 1.4), (-8.6, -1.6)]
        p.slab("Primary", right(x * 4.9 - 1.1), p.chipped(rock, 2, 0.9), 2.2, 0.4, both=True)
        p.slab("Primary", right(x * 2.4 - 0.9), p.chipped([(-9.0, -7.3), (-5.6, -7.3), (-5.6, -3.2), (-7.2, -1.8), (-8.6, -3.8)], 1, 0.8), 1.8, 0.35, both=True)
        p.slab("Accent", right(x * 4.9 - 1.3), box(-8.2, -5.2, -5.0, -4.2, 0.25), 2.6, 0.16, both=True)
        p.boulder("Primary", (x * 5.6, 7.0, -6.8), (1.3, 1.4, 1.0))
    p.slab("Primary", front(5.6), p.chipped(box(-1.6, -7.3, 1.6, -3.4, 0.6), 1), 2.4, 0.35)
    p.slab("Accent", front(7.9), box(-0.9, -6.2, 0.9, -4.4, 0.3), 0.35, 0.12)
    for x in (-1, 1):
        p.hose([(x * 3.6, -5.2, -5.6), (x * 3.8, -4.0, -3.0), (x * 3.0, -3.0, -1.4)], 0.32)
    return p
