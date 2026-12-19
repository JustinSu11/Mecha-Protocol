"""Shrapnel Storm: the Cataclysm scattergun. An auto whose barrel has burst open. Red-hot splinters stick in the shroud, and
the feed core in the drum lies bare."""

import math

from kit.kit import Part, box
from kit.scattergun import drum, pivot, round_bores, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank_slab, front, top, tube

GRADE = "Cataclysm"
GLOW = "#ff3b1f"


def build():
    p = Part("CataclysmScattergun", (12, 24, 10), seed=163)
    z = 0.7
    spine(p, [(-10.0, -2.0), (-4.2, -3.2), (3.6, -3.2), (3.6, 3.2), (-8.4, 3.2), (-10.0, 1.8)])
    torn = [(-4.6, -3.4), (-2.2, -4.7), (3.0, -4.3), (5.0, -2.2), (4.4, 0.6), (5.4, 2.8), (3.0, 4.6), (-3.4, 4.3)]
    pivot(p, torn, [(-5.2, -2.6), (-2.6, -4.6), (2.6, -4.6), (4.6, -2.4), (4.0, 3.6), (1.6, 4.6), (-3.2, 4.0)], chips=(2, 2))
    p.armor("Primary", top(3.0), [(-3.2, -4.6), (3.2, -4.6), (3.2, 1.0), (1.4, 3.4), (-1.8, 2.4), (-3.2, 0.6)], 1.1, layer="Primary", chips=2)
    p.armor("Primary", bottom(-3.0), box(-3.2, -4.4, 3.2, 2.0, 1.0), 1.1, chips=2)

    tube(p, "Secondary", [(3.0, 2.7, 2.7), (11.4, 2.7, 2.7), (12, 2.5, 2.5), (12, 2.2, 2.2), (8.6, 2.15, 2.15)], z, sides=36)
    round_bores(p, 9.2, 2.15, z)
    collar(p, "Accent", 10.5, 11.3, 2.7, 2.7, 0.45, z=z, sides=36)
    collar(p, "Accent", 3.4, 4.3, 2.7, 2.7, 0.8, z=z, sides=36)
    # The shroud burst into staves that peel away from the barrel.
    for i in range(9):
        a = math.pi * 2 * i / 9 + 0.17
        if -2.3 < a - 2 * math.pi < -0.85 or 3.98 < a < 5.45:
            continue  # The drum is there.
        c, s = math.cos(a), math.sin(a)
        reach = p.random.uniform(3.9, 4.6)
        tip = min(reach, (4.8 - z) / max(s, 0.01)) if s > 0 else reach
        p.horn("Primary", [(c * 3.2, 3.8, s * 3.2 + z), (c * 3.3, 6.4, s * 3.3 + z), (c * 3.6, 8.6, s * 3.5 + z), (c * tip, 10.6, s * tip * 0.95 + z)], [0.95, 1.1, 0.9, 0.1], 6, 0.3, (-s, 0, c))
    # Splinters.
    for i in range(22):
        a = -0.5 + (math.pi + 1.0) * i / 21
        c, s = math.cos(a), math.sin(a)
        y = 4.9 + (i * 2.7) % 5.2
        out = p.random.uniform(4.4, 5.3)
        out = min(out, (4.9 - z) / s) if s > 0.1 else out
        lean = p.random.uniform(-0.2, 1.1)
        p.horn("Glow", [(c * 2.5, y - 0.4, s * 2.5 + z), (c * 3.2, y, s * 3.2 + z), (c * out, y + lean, s * out + z)], [0.5, 0.45, 0.03], 5, 0.55)

    # The drum is cracked: a slice is missing and the hot spindle shows.
    drum(p, 3.9, 5.7, -2.45, 2.45)
    drum(p, 7.1, 8.7, -2.45, 2.45)
    p.turned("Glow", (0, 5.5, -2.45), (0, 7.3, -2.45), [(0, 1.2), (1, 1.2)], 24)
    for i in range(10):
        a = math.pi * 2 * i / 10
        c, s = math.cos(a), math.sin(a)
        p.turned("Hardware", (c * 2.0, 5.5, s * 2.0 - 2.45), (c * 2.0, 7.3, s * 2.0 - 2.45), [(0, 0.2), (0.2, 0.27), (0.8, 0.27), (1, 0.2)], 10)
    p.ring_of_bolts(front(8.45, 0, -2.45), 1.9, 8, 0, 0.22)
    p.turned("Accent", (0, 8.5, -2.45), (0, 9.5, -2.45), [(0, 1.2), (0.35, 1.2), (0.45, 0.8), (0.8, 0.8), (1, 0.5)], 20)
    flank_slab(p, "Accent", 2.3, [(4.4, -3.0), (5.4, -3.0), (5.4, 0.2), (4.0, 0.2)], 0.7)

    # Broken plates around an open generator.
    p.slab("Primary", cross(-4.8), p.chipped(box(-3.4, -3.2, 3.4, 3.3, 1.1), 2), 1.6, 0.32, both=True)
    p.turned("Hardware", (0, -10.0, 0), (0, -6.2, 0), [(0, 2.2), (0.06, 2.6), (0.2, 2.6), (0.24, 2.1), (0.4, 2.1), (0.44, 2.6), (0.6, 2.6), (0.64, 2.1), (0.8, 2.1), (0.84, 2.6), (1, 2.6)], 32)
    for k, (a, l) in enumerate(((0.4, 4.2), (1.3, 5.2), (2.2, 4.4), (3.5, 4.8), (4.7, 3.8), (5.6, 4.9))):
        c, s = math.cos(a), math.sin(a)
        p.horn("Primary", [(c * 3.0, -6.0, s * 2.9), (c * 3.6, -7.6, s * 3.3), (c * 4.1, -6.4 - l * 0.7, s * 3.7), (c * 4.0, -6.2 - l, s * 4.2)], [1.35, 1.4, 1.0, 0.08], 6, 0.26, (-s, 0, c))
    breech_cap(p, -10.0, 1.7, 2.2, 8, -12)
    p.hose([(2.4, -5.2, -3.0), (3.0, -2.6, -4.5), (2.6, 2.4, -4.3), (1.6, 4.3, -3.2)], 0.24)
    return p
