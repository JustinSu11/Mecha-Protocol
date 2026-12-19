"""Rockslide: the Colossus scattergun. A blunderbuss as wide as its block. Boulders are wedged into the shroud, and embers
glow in the seams between them."""

import math

from kit.kit import Part, box
from kit.scattergun import pivot, round_bores, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank, top, tube

GRADE = "Colossus"
GLOW = "#ff7a1c"


def build():
    p = Part("ColossusScattergun", (12, 24, 10), seed=157)
    spine(p, [(-10.4, -3.2), (3.6, -3.4), (3.6, 3.4), (-10.4, 3.2)])
    heavy = [(-4.8, -3.0), (-3.0, -4.8), (3.6, -4.8), (4.8, -3.6), (4.8, 3.6), (3.6, 4.8), (-3.0, 4.8), (-4.8, 3.0)]
    pivot(p, heavy, [(-a, b) for a, b in reversed(heavy)])
    for out, z in ((top, 3.2), (bottom, -3.2)):
        p.armor("Primary", out(z), box(-3.3, -4.6, 3.3, 3.4, 1.1), 1.2, layer="Primary", chips=1)

    # The bell in two thick steps, with a toothed lip.
    tube(p, "Primary", [(8.2, 3.9, 3.7), (9.2, 4.6, 4.1), (10.4, 5.4, 4.6), (11.6, 5.7, 4.8), (12, 5.5, 4.6), (12, 4.9, 4.05), (10.2, 4.0, 3.5), (8.4, 2.9, 2.8)], sides=40)
    tube(p, "Secondary", [(3.0, 3.0, 2.9), (8.8, 3.0, 2.9), (8.8, 2.7, 2.6), (7.4, 2.6, 2.5)], sides=40)
    round_bores(p, 8.2, 2.65)
    collar(p, "Accent", 8.0, 8.7, 3.6, 3.4, 0.5, sides=40)
    collar(p, "Accent", 3.2, 4.0, 3.6, 3.4, 0.9, sides=40)

    # The shroud: embers below, rocks jammed between six bars.
    tube(p, "Glow", [(4.0, 3.2, 3.1), (4.1, 3.55, 3.4), (7.9, 3.55, 3.4), (8.0, 3.2, 3.1)], sides=32)
    for row, y in enumerate((4.95, 6.9)):
        for i in range(12):
            a = math.pi * 2 * (i + row * 0.5) / 12
            big = p.random.uniform(0.88, 1.12)
            p.boulder("Hardware" if (i + row) % 3 else "Secondary", (math.cos(a) * 3.75, y + p.random.uniform(-0.15, 0.15), math.sin(a) * 3.5), (0.95 * big, 1.1 * big, 0.95 * big))
    for i in range(6):
        a = math.pi * 2 * (i + 0.5) / 6
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(c * 4.2, 3.6, s * 4.0), (c * 4.75, 4.6, s * 4.45), (c * 4.75, 7.4, s * 4.45), (c * 4.1, 8.4, s * 3.9)], [0.36, 0.3, 0.3, 0.36], 12)

    # The back half: stacked slabs like a cliff, each one a step lower.
    p.slab("Primary", cross(-4.9), p.chipped(box(-4.2, -4.3, 4.2, 4.3, 1.2), 2), 2.6, 0.4, both=True)
    p.slab("Secondary", cross(-7.4), box(-3.6, -3.6, 3.6, 3.6, 1.1), 0.7, 0.2, both=True)
    p.slab("Primary", cross(-8.0), p.chipped(box(-3.8, -3.8, 3.8, 3.8, 1.2), 2), 2.2, 0.4, both=True)
    for x in (-4.0, 4.0):
        for z in (-2.2, 2.2):
            p.piston((x, -10.0, z * 0.8), (x * 1.18, -4.4, z), 0.7, 0.3)
    flank(p, 4.1, box(-7.2, -2.4, -5.1, 2.4, 0.6), 0.6)
    breech_cap(p, -10.2, 2.4, 3.0, 10, -12)
    for i in range(5):
        p.boulder("Hardware", (p.random.uniform(-2.2, 2.2), -6.4 - i * 0.55, 4.0), (0.6, 0.7, 0.45))
    return p
