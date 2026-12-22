"""Overwatch: the Military railgun. Clean olive steel with a big searchlight in its yoke at the back, fed by a row of batteries on
each side."""

import math

from kit.kit import Part, box
from kit.railgun import KEEL, KEEL_WIDTHS, WIDTHS, cuff, gun
from kit.shell import CHIPS, chips
from kit.weapon import SIDES, right, top

GRADE = "Military"
MUZZLE = (0, 23.0, 0)
GLOW = "#ffe27a"
#         olive drab, dark olive, dirty white, black, bare steel
COLORS = ("#6c7a45", "#424b2e", "#d8d2bd", "#1b1c1a", "#878a85")

SPINE = [(0, -14.6, 2.9), (0, -10, 2.75), (0, -3, 2.45), (0, 8, 2.2), (0, 23.2, 1.75)]


def build():
    p = Part("MilitaryRailgun", (10, 48, 10), seed=233)
    gun(p, 5, SPINE, [(1.8, 1.9), *WIDTHS[1:]], KEEL, KEEL_WIDTHS, back=-15)
    with p.group("Sand bands"):
        cuff(p, 18.6, 1, 1.4, 3.2)
        cuff(p, 16.4, -1, 1.3, 3.1)
    with p.group("Rows of batteries"):
        for x in (-3.35, 3.35):
            for i in range(3):
                y = -5.6 - 2.6 * i
                p.turned("Hardware", (x, y, -2.6), (x, y, 2.6), [(0, 1.0), (0.03, 1.15), (0.14, 1.15), (0.16, 1.0), (0.84, 1.0), (0.86, 1.15), (0.97, 1.15), (1, 0.9)], 16)
                p.turned("Accent", (x, y, 2.55), (x, y, 3.2), [(0, 0.6), (0.6, 0.6), (0.65, 0.35), (1, 0.35)], 10)
            p.slab("Secondary", right(x - 0.4 if x > 0 else x - 1.5), box(-12.4, -1.1, -4.0, 1.1, 0.4), 1.9, 0.18, both=True)
    drum = [(-13.6, 2.6), (-14.4, 3.9), (-15.0, 4.25), (-20.6, 4.25), (-20.8, 4.62), (-21.9, 4.62), (-22.0, 4.4)]
    with p.group("Searchlight drum"):
        a, b = drum[0][0], drum[-1][0]
        inside = [(-22.0, 3.95), (-21.0, 3.9), (-20.6, 3.0)]
        steps = [((y - a) / (b - a), r) for y, r in drum + inside]
        p.turned("Primary", (0, a, 0), (0, b, 0), steps, 36)
        for y in (-16.2, -17.4, -18.6):
            p.slab("Hardware", top(4.2, y), box(-1.5, -0.36, 1.5, 0.36, 0.12), 0.2, 0.04)
    with p.group("Lens and shutter"):
        p.turned("Glow", (0, -21.0, 0), (0, -21.5, 0), [(0, 3.92), (0.4, 3.92), (1, 3.2)], 32)
        for i in range(-2, 3):
            w = math.sqrt(4.0**2 - (i * 1.4) ** 2)
            p.slab("Hardware", right(i * 1.4 - 0.11), box(-22.3, -w, -21.2, w, 0.1), 0.22, 0.05, both=True)
        p.turned("Hardware", (0, -21.6, 0), (0, -22.9, 0), [(0, 0.9), (0.6, 0.9), (1, 0.5)], 12)
    with p.group("Yoke"):
        for side, s in SIDES:
            arm = [(-12.6 * s, -4.5), (-12.6 * s, -3.4), (-16.6 * s, 1.3), (-18.6 * s, 1.3), (-19.6 * s, -0.4), (-18.2 * s, -4.5)][:: -s]
            p.slab("Secondary", side(4.15 * s), arm, 0.6, 0.12)
            p.turned("Hardware", (4.0 * s, -17.6, 0), (4.95 * s, -17.6, 0), [(0, 1.1), (0.7, 1.1), (1, 0.7)], 12)
        p.slab("Secondary", top(-4.85, -15.2), box(-4.6, -2.9, 4.6, 2.5, 0.5), 0.7, 0.14, both=True)
        p.slab("Hardware", right(-1.6), [(-15.0, -4.4), (-8.0, -4.0), (-8.0, -3.0), (-13.2, -2.0)], 3.2, 0.12, both=True)
    chips(p, CHIPS[4], 5)
    return p
