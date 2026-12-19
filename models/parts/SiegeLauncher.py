"""Powder Keg: the Siege splash launcher. A wide burst: the tube is a giant keg held by hoops, and two small kegs ride on it."""

import math

from kit.kit import Part, box
from kit.launcher import pivot, plug, shell, spine
from kit.weapon import around, bottom, collar, cross, flank, right, top, tube

GRADE = "Siege"


def keg(p, channel, a, b, r, hoop="Hardware"):
    """Staves that bulge in the middle, and four hoops."""
    steps = [(0, r * 0.72), (0.03, r * 0.8), (0.25, r * 0.94), (0.5, r), (0.75, r * 0.94), (0.97, r * 0.8), (1, r * 0.72)]
    p.turned(channel, a, b, steps, 24)
    for t, k in ((0.1, 0.86), (0.32, 0.97), (0.68, 0.97), (0.9, 0.86)):
        q = [a[i] + (b[i] - a[i]) * (t - 0.04) for i in range(3)], [a[i] + (b[i] - a[i]) * (t + 0.04) for i in range(3)]
        p.turned(hoop, *q, [(0, r * k), (0.2, r * k * 1.07), (0.8, r * k * 1.07), (1, r * k)], 24)


def build():
    p = Part("SiegeLauncher", (14, 28, 14), seed=229)
    spine(p, [(-12.0, -4.6), (4.4, -5.0), (4.4, 5.0), (-5.0, 5.0), (-5.6, 1.6), (-12.0, 1.6)])
    pivot(p, box(-5.6, -6.2, 5.6, 6.2, 1.8), box(-5.6, -6.2, 5.6, 6.2, 1.8))
    p.armor("Primary", top(4.9), box(-4.2, -4.8, 4.2, 4.0, 1.2), 1.15, layer="Primary", chips=2)
    p.armor("Primary", bottom(-4.9), box(-4.2, -4.8, 4.2, 4.0, 1.2), 1.15, layer="Primary", chips=1)

    # The keg. Twelve staves with gaps, four hoops, and a mouth as wide as the block allows.
    wall = [(4.0, 4.9, 4.9), (6.0, 5.7, 5.7), (9.0, 6.15, 6.15), (12.0, 5.85, 5.85), (13.4, 5.6, 5.6), (14, 5.4, 5.4), (14, 4.7, 4.7), (9.5, 4.7, 4.7)]
    tube(p, "Secondary", wall, sides=48)
    for i in range(12):
        a = math.pi * 2 * i / 12
        c, s = math.cos(a), math.sin(a)
        p.horn("Primary", [(c * 5.1, 4.3, s * 5.1), (c * 5.8, 6.2, s * 5.8), (c * 6.2, 9.0, s * 6.2), (c * 5.95, 11.8, s * 5.95), (c * 5.6, 13.6, s * 5.6)], [1.25, 1.35, 1.45, 1.4, 1.25], 6, 0.3, (-s, 0, c))
    for y, r in ((4.6, 5.3), (7.0, 6.05), (10.4, 6.15), (12.7, 5.85)):
        collar(p, "Accent" if y in (7.0, 10.4) else "Hardware", y, y + 0.8, r, r, 0.55, sides=48, chamfer=0.14)
        for k in range(8):
            p.bolt(around(math.pi * 2 * (k + 0.5) / 8, r + 0.5, y + 0.4), 0, 0, 0, 0.26)
    shell(p, "Accent", (0, 9.3, 0), 3.9, (0, 1, 0))

    # Two kegs in saddles, with their fuses twisted together.
    for x in (-2.25, 2.25):
        keg(p, "Primary", (x, -12.2, 4.0), (x, -6.2, 4.0), 2.15, "Accent")
        p.turned("Hardware", (x, -12.6, 4.0), (x, -12.1, 4.0), [(0, 0.5), (0.3, 0.7), (1, 0.8)], 14)
        p.hose([(x, -12.6, 4.0), (x * 0.8, -13.4, 3.4), (x * 0.4, -13.5, 2.2), (0, -13.0, 1.2)], 0.24)
    for y in (-11.0, -8.0):
        p.slab("Hardware", cross(y + 0.5), [(-4.6, 1.2), (4.6, 1.2), (4.6, 3.4), (3.9, 2.4), (2.2, 1.9), (0.6, 2.6), (0, 3.6), (-0.6, 2.6), (-2.2, 1.9), (-3.9, 2.4), (-4.6, 3.4)], 1.0, 0.12, both=True)

    p.slab("Primary", cross(-5.8), p.chipped(box(-4.7, -5.4, 4.7, 1.7, 1.2), 2), 6.4, 0.4, both=True)
    flank(p, 4.6, box(-11.9, -4.8, -6.2, 1.0, 1.1), 1.1, layer="Secondary", chips=1)
    for x in (-1, 1):
        p.slab("Hardware", right(5.9) if x > 0 else right(-6.2), box(-10.4, -2.9, -7.7, -0.9, 0.3), 0.3, 0.08, both=True)
        p.caged_glow((x * 6.35, -9.9, -1.9), (x * 6.35, -8.2, -1.9), 0.45, 10)
    plug(p, -12.2, 2.3, 3.1, 10, -1.8)
    return p
