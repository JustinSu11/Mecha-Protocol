"""Cloudbreaker: the Colossus flak gun. Two barrels in cast blocks, with a wedge of white light that splits the sky
between them."""

import math

from kit.flak import at, base
from kit.kit import Part, box
from kit.weapon import around, collar, cross, flank, front, right, top

GRADE = "Colossus"
GLOW = "#f2f9ff"


def build():
    p = Part("ColossusFlak", (12, 30, 14), seed=547)
    base(p, "Flak", box(-5.3, -5.4, 5.3, 5.2, 1.8), box(-5.3, -5.4, 5.3, 5.2, 1.8), (3, 2))
    # The wedge stands between the barrels and shows above and below them.
    p.slab("Glow", right(-0.3), [(5.2, -3.0), (9.6, -2.7), (14.2, 0), (9.6, 2.7), (5.2, 3.0)], 0.6, 0.2, both=True)
    for z in (1, -1):
        keel = [(5.0, 2.7), (9.8, 2.35), (13.2, 0.75), (13.4, 1.3), (10.0, 3.3), (5.0, 3.9)]
        p.slab("Accent", right(-0.42), [(a, b * z) for a, b in keel[::z]], 0.84, 0.12, both=True)
    for s in (1, -1):
        with p.placed(at(s * 2.3)):
            for y0, y1, w in ((5.4, 7.6, 0.75), (9.6, 11.4, 0.6)):
                collar(p, "Primary", y0, y1, 1.2, 1.2, w, sides=8, chamfer=0.25)
            for y in (6.5, 10.5):
                for a in (0.25, 0.75):
                    b = math.pi * a if s > 0 else math.pi * (a + 1)
                    p.bolt(around(b, 1.95 if y < 8 else 1.8, y), 0, 0, 0, 0.26)
    # Cast blocks like cliffs around the body.
    p.slab("Primary", front(4.6), p.chipped([(-3.6, 1.7), (3.6, 1.7), (3.9, 2.6), (2.8, 4.8), (-2.8, 4.8), (-3.9, 2.6)], 2, 0.7), 1.6, 0.35)
    p.slab("Primary", front(4.6), p.chipped([(-3.9, -2.6), (-2.8, -4.4), (2.8, -4.4), (3.9, -2.6), (3.6, -1.7), (-3.6, -1.7)], 1, 0.7), 1.6, 0.35)
    flank(p, 3.0, box(-12.2, -3.8, -5.8, 3.6, 1.2), 1.5, layer="Primary", chips=2)
    for s in (1, -1):
        for y, tall in ((-11.4, 5.6), (-8.6, 4.6)):
            rock = [(y - 0.9, -2.4), (y + 1.1, -2.4), (y + 1.2, tall - 1.6), (y + 0.2, tall), (y - 0.8, tall - 1.2)]
            p.slab("Primary", right(s * 5.0 - 0.75), p.chipped(rock, 1, 0.6), 1.5, 0.35, both=True)
            p.slab("Accent", right(s * 5.05 - 0.8), box(y - 0.55, -0.6, y + 0.75, 0.4, 0.2), 1.6, 0.1, both=True)
    p.armor("Primary", top(4.0), box(-3.1, -3.4, 3.1, 4.0, 1.2), 1.1, layer="Primary", chips=2)
    p.slab("Accent", top(5.3), box(-1.2, -1.6, 1.2, 1.6, 0.4), 0.35, 0.12)
    p.slab("Primary", cross(-11.8), p.chipped(box(-3.4, -3.7, 3.4, 3.7, 1.2), 2), 1.6, 0.4, both=True)
    for x in (-1, 1):
        p.hose([(x * 2.4, -12.0, -3.0), (x * 3.0, -12.4, -4.6), (x * 2.6, -8.4, -5.2), (x * 1.8, -6.0, -4.0)], 0.34)
    return p
