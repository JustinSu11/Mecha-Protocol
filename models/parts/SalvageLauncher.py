"""Popcorn Maker: the Salvage splash launcher. A rapid one, so it has a revolving cylinder. An old kettle on top feeds it."""

import math

from kit.kit import Part, box
from kit.launcher import cylinder, fat_tube, pivot, plug, spine
from kit.weapon import bottom, collar, cross, flank, right, top

GRADE = "Salvage"


def build():
    p = Part("SalvageLauncher", (14, 28, 14), seed=203)
    spine(p, [(-11.4, -4.4), (-5.0, -5.0), (4.8, -5.0), (4.8, 5.0), (-5.0, 5.0), (-11.4, 3.6)])
    pivot(p, box(-5.5, -6.2, 5.6, 6.2, 2.0), box(-5.6, -6.2, 5.5, 6.2, 2.0))
    p.armor("Primary", top(4.8), box(-4.2, -2.0, 4.2, 4.4, 1.2), 1.15, layer="Primary", chips=1)
    p.armor("Primary", bottom(-4.8), box(-4.2, -5.0, 4.2, 4.2, 1.2), 1.15, layer="Primary", chips=1)

    cylinder(p, 5.0, 9.6, -1.2, 5.6, 6, 1.35)
    fat_tube(p, "Primary", 9.2, 14.0, 3.6, 0.75, 1.0)
    collar(p, "Accent", 9.6, 10.6, 3.6, 3.6, 0.45, z=1.0, sides=40)
    # The frame that carries the barrel around the cylinder.
    for x in (-1, 1):
        p.slab("Primary", right(x * 5.9 - 0.45), [(3.8, 3.8), (4.8, 2.6), (9.6, 2.6), (10.8, 1.4), (11.6, 1.6), (11.6, 3.0), (10.2, 4.6), (4.8, 5.4)], 0.9, 0.2, both=True)
        p.piston((x * 6.2, 4.2, -4.6), (x * 4.2, 11.0, -1.0), 0.6)
        p.turned("Hardware", (x * 3.0, 11.2, 2.2), (x * 6.4, 11.2, 2.2), [(0, 0.6), (0.85, 0.6), (0.88, 0.85), (0.97, 0.85), (1, 0.6)], 18)
    p.slab("Primary", top(5.0), box(-5.4, 4.2, 5.4, 6.6, 0.6), 0.9, 0.22)

    # The kettle: hammered, with a lid that popped open and corn in it.
    pot = [(0, 1.7), (0.08, 2.6), (0.3, 3.35), (0.6, 3.5), (0.82, 3.2), (0.86, 3.5), (0.94, 3.5), (0.96, 3.1), (0.9, 2.9), (0.7, 2.8), (0.7, 0.05)]
    p.turned("Accent", (0, -8.2, 1.8), (0, -8.2, 6.0), pot, 36)
    for i in range(19):
        a, r = i * 2.4, 2.5 * math.sqrt(i / 19)
        p.boulder("Secondary", (math.cos(a) * r, -8.2 + math.sin(a) * r, 5.2 + 0.5 * p.random.random()), (0.62, 0.62, 0.5))
    lid = [(0, 3.2), (0.3, 3.3), (0.6, 2.6), (0.75, 1.2), (0.8, 0.5), (1, 0.6), (1.15, 0.35)]
    p.turned("Hardware", (0, -11.9, 3.4), (0, -13.0, 3.7), lid, 36)
    p.joint((-1.0, -11.5, 5.0), (1.0, -11.5, 5.0), 0.5)
    p.turned("Hardware", (3.2, -8.2, 4.4), (6.6, -8.2, 4.9), [(0, 0.4), (0.3, 0.3), (0.4, 0.5), (0.95, 0.55), (1, 0.4)], 14)

    p.slab("Primary", cross(-6.0), p.chipped(box(-4.6, -4.8, 4.6, 2.6, 1.2), 2), 5.6, 0.38, both=True)
    for y in (-11.0, -7.2):
        p.slab("Accent", cross(y + 0.5), box(-4.95, -5.15, 4.95, 2.2, 1.3), 0.9, 0.16, both=True)
    flank(p, 4.5, box(-10.6, -3.8, -7.5, 1.4, 0.8), 0.6)
    plug(p, -11.5, 2.2, 3.0, 8, -1.2)
    p.hose([(3.4, -11.4, 1.0), (5.0, -10.8, 2.8), (5.4, -7.6, 3.0), (4.8, -5.0, 3.6)], 0.3)
    return p
