"""Grenadier: the Military splash launcher. A long tube with a ladder sight, and a bandolier of round shells over the body."""

import math

from kit.kit import Part, box
from kit.launcher import fat_tube, pivot, plug, shell, spine
from kit.weapon import around, bottom, collar, cross, flank, left, right, top

GRADE = "Military"


def build():
    p = Part("MilitaryLauncher", (14, 28, 14), seed=227)
    spine(p, [(-12.2, -2.6), (-8.0, -4.4), (4.2, -5.0), (4.2, 4.6), (-9.0, 4.6), (-12.2, 2.6)])
    pivot(p, [(-5.4, -4.4), (-3.6, -6.2), (4.6, -6.2), (6.4, -4.0), (6.4, 3.6), (4.2, 6.0), (-5.4, 6.0)], [(-6.4, -4.0), (-4.6, -6.2), (3.6, -6.2), (5.4, -4.4), (5.4, 6.0), (-4.2, 6.0), (-6.4, 3.6)])
    p.armor("Primary", bottom(-4.7), box(-4.2, -5.0, 4.2, 3.8, 1.2), 1.15, layer="Primary", chips=2)

    # The long tube: a thick sleeve, then a finned jacket, then the bare muzzle.
    fat_tube(p, "Secondary", 3.6, 14.0, 3.6, 0.7, lip=0.45)
    collar(p, "Primary", 3.8, 6.8, 3.6, 3.6, 1.2, sides=40, chamfer=0.35)
    for k in range(5):
        collar(p, "Hardware", 7.1 + k * 0.62, 7.4 + k * 0.62, 3.6, 3.6, 0.75, sides=40, chamfer=0.06)
    collar(p, "Primary", 10.3, 11.6, 3.6, 3.6, 0.8, sides=40, chamfer=0.3)
    for k in range(8):
        p.bolt(around(math.pi * 2 * (k + 0.5) / 8, 4.8, 5.3), 0, 0, 0, 0.34)
    for x in (-1, 1):
        p.piston((x * 5.0, 3.4, -2.8), (x * 4.1, 11.0, -1.9), 0.62)
        p.slab("Primary", right(x * 4.3 - 0.6), box(10.3, -2.7, 11.6, -1.0, 0.3), 1.2, 0.14, both=True)

    # The ladder sight stands up in front of the roof plate.
    p.slab("Hardware", top(4.3), box(-2.2, 3.6, 2.2, 6.2, 0.4), 0.7, 0.16)
    for x in (-1.5, 1.1):
        p.slab("Accent", right(x), [(4.6, 4.8), (5.4, 4.8), (5.4, 6.8), (4.8, 6.8)], 0.4, 0.08, both=True)
    for z in (5.4, 6.0, 6.55):
        p.slab("Accent", cross(5.2, 0, z), box(-1.3, -0.1, 1.3, 0.1), 0.45, 0.04, both=True)
    p.slab("Accent", right(-0.25), [(10.5, 4.2), (11.4, 4.2), (11.1, 5.6), (10.8, 5.6)], 0.5, 0.1, both=True)

    # The bandolier: shells in cups on a belt that runs over the roof to the feed on the right.
    belt = []
    for i in range(7):
        a = math.pi * (0.06 + 0.88 * i / 6)
        belt.append((math.cos(a) * 5.3, math.sin(a) * 1.7 + 3.4))
    for y in (-3.2,):
        p.armor("Primary", top(4.3), box(-4.2, -4.8, 4.2, 3.2, 1.2), 0.95, chips=1)
    for i, (x, z) in enumerate(belt):
        for row in (-10.6, -7.6):
            if 0 < i < 6:
                p.turned("Hardware", (x, row, z - 0.9), (x, row, z - 0.2), [(0, 0.75), (0.2, 0.95), (0.8, 0.95), (1, 0.85)], 20)
                shell(p, "Accent" if (i + (row > -9)) % 2 else "Secondary", (x, row, z + 0.35), 0.95, (0, 0, 1))
    for y in (-9.1,):
        p.horn("Hardware", [(4.9, y, 2.2), (4.6, y, 3.9), (2.6, y, 4.9), (0, y, 5.2), (-2.6, y, 4.9), (-4.6, y, 3.9), (-4.9, y, 2.2)], [1.3], 8, 0.35, (0, 1, 0))

    p.slab("Primary", cross(-5.8), p.chipped(box(-4.4, -4.6, 4.4, 4.0, 1.3), 2), 6.2, 0.4, both=True)
    flank(p, 4.3, box(-11.6, -3.6, -6.2, 1.6, 1.0), 1.0, layer="Secondary", chips=1)
    for x, place in ((1, right(5.3, -8.9, -1.0)), (-1, left(-5.3, -8.9, -1.0))):
        p.vent(place, 2.4, 2.0, 4)
    plug(p, -12.0, 2.2, 2.9, 10, -0.4)
    p.caged_glow((-1.2, -12.6, 2.6), (1.2, -12.6, 2.6), 0.6, 10)
    for x in (-1.5, 1.2):
        p.slab("Accent", right(x), [(-13.4, 1.8), (-11.8, 1.8), (-11.8, 3.4), (-13.1, 3.4)], 0.3, 0.08, both=True)
    return p
