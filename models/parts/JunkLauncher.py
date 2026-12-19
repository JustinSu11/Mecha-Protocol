"""Paint Can: the Junk splash launcher. The tube is three old paint drums welded end to end, and more cans wait in a rack."""

import math

from kit.kit import Part, box
from kit.launcher import fat_tube, pivot, plug, spine
from kit.weapon import around, bottom, collar, cross, flank, left, right, top

GRADE = "Junk"


def build():
    p = Part("JunkLauncher", (14, 28, 14), seed=201)
    spine(p, [(-12.4, -4.6), (4.6, -5.0), (4.6, 5.0), (-5.0, 5.0), (-5.8, 2.2), (-12.4, 2.2)])
    pivot(p, [(-5.4, -4.8), (-4.0, -6.2), (5.6, -6.2), (6.2, -5.0), (6.2, 4.4), (4.4, 6.0), (-5.4, 6.0)], [(-5.6, -6.0), (4.2, -6.0), (5.5, -4.6), (5.5, 6.0), (-4.2, 6.0), (-5.6, 4.4)])
    p.armor("Primary", top(4.8), box(-4.2, -4.6, 4.2, 4.2, 1.2), 1.15, layer="Primary", chips=2)
    p.armor("Primary", bottom(-4.8), box(-4.2, -5.0, 4.2, 4.0, 1.2), 1.15, layer="Secondary", chips=1)

    # Three drums. Each has its own dents, rims and bands.
    fat_tube(p, "Primary", 4.0, 14.0, 5.2, 0.9)
    for y, channel in ((4.6, "Hardware"), (7.4, "Accent"), (10.4, "Hardware"), (12.3, "Accent")):
        collar(p, channel, y, y + 0.7, 5.2, 5.2, 0.5, sides=40)
    for y in (8.6, 9.4):
        collar(p, "Primary", y, y + 0.35, 5.2, 5.2, 0.22, sides=40, chamfer=0.1)
    for a, y, w in ((0.35, 9.2, 2.0), (2.5, 6.2, 1.5), (3.6, 11.5, 1.2), (5.4, 6.3, 1.5)):
        p.patch("Secondary", around(a, 5.12, y), 0, 0, w, 2.2, 0.06, welded=a > 3)
    # Paint that ran over the rim and dried.
    for i, long in enumerate((2.2, 1.2, 3.0, 1.6, 2.5, 1.0, 1.8)):
        a = math.pi * (0.12 + 0.76 * i / 6)
        x, z = math.cos(a), math.sin(a)
        p.horn("Accent", [(x * 5.0, 13.5, z * 5.0), (x * 5.55, 13.2, z * 5.55), (x * 5.62, 12.6, z * 5.62), (x * 5.35, 13.0 - long, z * 5.35)], [0.45, 0.5, 0.4, 0.42], 12, 0.6)

    # The rack: four cans on their side behind the pivot, held by two straps of scrap.
    p.slab("Primary", cross(-5.8), p.chipped(box(-4.6, -5.2, 4.6, 2.4, 1.0), 2), 6.8, 0.35, both=True)
    can = [(0, 1.3), (0.03, 1.5), (0.1, 1.5), (0.12, 1.36), (0.45, 1.36), (0.47, 1.44), (0.53, 1.44), (0.55, 1.36), (0.88, 1.36), (0.9, 1.5), (0.97, 1.5), (1, 1.3), (1, 1.1), (0.97, 1.05)]
    for k, (y, z) in enumerate(((-11.0, 3.7), (-7.9, 3.7), (-9.4, 5.1))):
        p.turned("Hardware" if k != 1 else "Accent", (-3.9, y, z), (3.9, y, z), can, 28)
    for x in (-2.2, 2.2):
        p.horn("Accent", [(x, -12.7, 2.0), (x, -12.6, 4.2), (x, -11.0, 5.9), (x, -9.4, 6.6), (x, -7.8, 5.9), (x, -6.3, 4.2), (x, -6.2, 2.0)], [0.34], 8, 0.6, (1, 0, 0))
    flank(p, 4.5, box(-12.2, -4.6, -6.4, 1.4, 1.0), 0.85, chips=1)
    p.vent(right(5.3, -9.3, -1.6), 3.4, 2.6, 5)
    p.patch("Secondary", left(-5.3), 9.4, -1.6, 3.2, 2.2, 0.09)
    plug(p, -12.5, 2.3, 3.1, 8, -1.4)
    p.hose([(5.0, -11.6, 1.2), (6.2, -9.0, 2.6), (6.0, -6.8, 3.2), (4.7, -5.0, 2.6)], 0.32)
    p.hose([(-4.6, -11.8, 0.8), (-5.9, -9.6, 2.2), (-5.6, -7.2, 2.8), (-4.6, -5.4, 2.4)], 0.28)
    return p
