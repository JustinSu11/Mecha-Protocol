"""Warlord's Welcome: the Warlord splash launcher. Crimson banners of light hang in a wreath around the tube, and the rack
behind it is full of round shells."""

import math

from kit.kit import Part, box
from kit.launcher import fat_tube, pivot, plug, shell, spine
from kit.weapon import around, bottom, collar, cross, flank, right, top

GRADE = "Warlord"
GLOW = "#ff2440"


def build():
    p = Part("WarlordLauncher", (14, 28, 14), seed=233)
    spine(p, [(-12.0, -3.6), (-5.0, -5.0), (4.4, -5.0), (4.4, 5.0), (-5.0, 5.0), (-6.0, 2.0), (-12.0, 2.0)])
    shield = [(-5.4, -4.6), (-3.2, -6.2), (4.4, -6.2), (6.6, -2.4), (6.6, 2.4), (4.4, 6.2), (-3.2, 6.2), (-5.4, 4.6)]
    pivot(p, [(-a, b) for a, b in reversed(shield)], shield, chips=(1, 1))
    for out, z in ((top, 4.8), (bottom, -4.8)):
        p.armor("Primary", out(z), [(-4.1, -4.8), (4.1, -4.8), (4.1, 1.4), (1.6, 4.4), (-1.6, 4.4), (-4.1, 1.4)], 1.15, layer="Primary")

    fat_tube(p, "Primary", 4.0, 14.0, 4.7, 0.95, lip=0.3)
    # The wreath: a ring with ten hooks, and a banner with a swallow tail on each.
    collar(p, "Accent", 5.0, 6.2, 4.7, 4.7, 1.2, sides=40, chamfer=0.3)
    collar(p, "Accent", 12.4, 13.3, 4.75, 4.75, 0.5, sides=40)
    for i in range(10):
        a = math.pi * 2 * (i + 0.5) / 10
        place = around(a, 5.15, 0)
        long = (11.9, 11.0)[i % 2]
        p.slab("Glow", place, [(6.1, -1.15), (long, -1.25), (long - 1.2, 0), (long, 1.25), (6.1, 1.15)], 0.3, 0.08)
        p.slab("Hardware", place, [(6.1, -0.14), (long - 1.5, -0.14), (long - 1.5, 0.14), (6.1, 0.14)], 0.48, 0.06)
        p.slab("Accent", place, box(5.9, -1.4, 6.6, 1.4, 0.2), 0.8, 0.12)
        p.bolt(around(a, 5.9, 5.6), 0, 0, 0, 0.28)
        p.slab("Hardware", around(a + math.pi / 10, 4.65, 0), box(6.1, -0.2, 12.5, 0.2, 0.1), 0.55, 0.08)

    # The rack of shells, with two horns that keep them in place.
    for k in range(3):
        for x in (-2.3, 2.3):
            shell(p, "Accent" if (k + (x > 0)) % 2 else "Secondary", (x, -11.6 + k * 2.75, 3.7), 1.5 if k else 1.35, (0, 0, 1))
    p.slab("Primary", cross(-5.8), box(-4.4, -4.4, 4.4, 2.6, 1.2), 6.6, 0.4, both=True)
    for x in (-1, 1):
        p.slab("Primary", right(x * 4.4 - 0.4), [(-12.2, 1.6), (-5.6, 1.6), (-5.6, 5.2), (-8.0, 4.4), (-12.2, 3.6)], 0.8, 0.2, both=True)
        p.horn("Accent", [(x * 5.4, -6.4, 0.6), (x * 6.0, -8.6, 2.2), (x * 6.0, -11.2, 4.2), (x * 5.0, -13.4, 6.4)], [1.05, 0.9, 0.55, 0.05], 8)
        p.turned("Hardware", (x * 5.2, -5.8, 0.2), (x * 5.85, -7.5, 1.4), [(0, 1.0), (0.3, 1.35), (0.7, 1.35), (1, 1.1)], 16)
        p.hose([(x * 4.2, -8.0, -4.2), (x * 5.2, -4.4, -6.0), (x * 4.6, 2.0, -6.2), (x * 3.6, 4.8, -4.6)], 0.3)
    flank(p, 4.3, [(-12.0, -0.6), (-10.4, -4.0), (-6.4, -4.0), (-6.4, 0.6), (-10.4, 0.6)], 1.0, layer="Secondary")
    plug(p, -12.2, 2.2, 2.9, 10, -0.9)
    return p
