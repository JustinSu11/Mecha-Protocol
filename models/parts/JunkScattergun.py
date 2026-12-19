"""Bucket of Bolts: the Junk scattergun. A wide mouth welded from scrap plates, and a bucket of bolts on top that feeds it."""

import math

from kit.kit import Part, bite, box
from kit.scattergun import bores, pivot, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank, left, right, top, tube

GRADE = "Junk"


def build():
    p = Part("JunkScattergun", (12, 24, 10), seed=101)
    spine(p, [(-10.6, -3.2), (4.0, -3.2), (4.0, 3.2), (-3.8, 3.2), (-4.6, 1.5), (-10.6, 1.5)])
    pivot(
        p,
        bite([(-4.4, -3.4), (-3.2, -4.6), (4.6, -4.6), (5.2, -3.8), (5.2, 3.0), (3.6, 4.5), (-4.4, 4.5)], 1, 0.6, 1.8, 0.5),
        [(-4.8, -4.4), (3.4, -4.4), (4.4, -3.2), (4.4, 4.4), (-3.4, 4.4), (-4.8, 3.0)],
    )
    for out, z in ((top, 3.0), (bottom, -3.0)):
        p.armor("Primary", out(z), box(-3.3, -3.6, 3.3, 3.4, 1.0), 1.15, layer="Primary", chips=2)

    # The mouth: an old dumper chute with a welded rim.
    tube(p, "Primary", [(3.2, 3.9, 3.3), (4.6, 4.0, 3.4), (7.0, 5.1, 4.0), (11.6, 5.3, 4.1), (12, 5.1, 3.9), (12, 4.7, 3.5), (6.4, 4.2, 3.0)])
    collar(p, "Accent", 10.6, 11.7, 5.25, 4.1, 0.5)
    collar(p, "Secondary", 7.2, 7.9, 5.05, 4.0, 0.45)
    bores(p, 6.7, 4.1, 2.9)
    for side, sign in ((right, 1), (left, -1)):
        p.patch("Secondary", side(5.2 * sign), 9.2 * sign, 0.6, 2.2, 3.4, 0.07)
        p.patch("Hardware", side(5.2 * sign), 9.6 * sign, -2.3, 1.7, 1.5, -0.12, welded=True)
    for i in range(3):
        p.bolt(top(4.08), -2.6 + i * 2.6, 9.2, 0, 0.42)
    p.patch("Accent", bottom(-4.05), 0.8, 9.2, 4.2, 1.9, 0.05)

    # The bucket, full of bolts.
    wall = [(0, 2.3), (0.04, 2.55), (0.3, 2.68), (0.33, 2.82), (0.4, 2.82), (0.43, 2.72), (0.86, 2.95), (0.88, 3.15), (1, 3.15), (1, 2.85), (0.4, 2.5), (0.4, 0.05)]
    p.turned("Hardware", (0, -7.6, 1.5), (0, -7.6, 4.95), wall, 28)
    for i in range(14):
        a, r = i * 2.4, 0.5 + 1.9 * math.sqrt(i / 14)
        tilt = cross(0).copy()
        tilt.translation = (math.cos(a) * r, -7.6 + math.sin(a) * r, 3.35 + 0.35 * p.random.random())
        p.bolt(tilt, 0, 0, 0, 0.5, "Accent" if i % 3 else "Hardware")
    p.hose([(2.9, -7.6, 4.2), (3.25, -8.9, 3.4), (3.1, -10.3, 2.9), (0, -10.95, 2.7), (-3.1, -10.3, 2.9), (-3.25, -8.9, 3.4), (-2.9, -7.6, 4.2)], 0.15)

    # The feed box under it, from plates that don't match.
    p.slab("Primary", cross(-5.0), p.chipped(box(-3.6, -3.7, 3.6, 1.7, 0.9), 2), 5.6, 0.28, both=True)
    flank(p, 3.5, box(-10.2, -3.0, -5.4, 0.9, 0.9), 0.75, chips=1)
    p.vent(right(4.2, -7.8, -1.05), 2.6, 1.7, 4)
    p.patch("Secondary", left(-4.2), 7.8, -1.0, 2.6, 1.8, 0.1)
    breech_cap(p, -10.4, 1.7, 2.35, 6, -12, -1.0)
    p.hose([(4.2, -9.6, 0.9), (5.2, -7.6, 2.2), (5.0, -5.6, 2.6), (3.9, -4.2, 2.0)], 0.26)
    p.hose([(-3.6, -10.2, 0.6), (-4.6, -8.0, 1.8), (-4.3, -6.2, 2.2), (-3.6, -4.8, 1.8)], 0.22)
    return p
