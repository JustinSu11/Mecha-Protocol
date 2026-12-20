"""Zero Hour: the Forbidden scattergun. A choke that closes like a fist of black blades, and one red lamp that never blinks
behind a cracked dome."""

import math

from kit.kit import Part, box
from kit.scattergun import bores, pivot, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank, top, tube

GRADE = "Forbidden"
GLOW = "#ff1226"


def build():
    p = Part("ForbiddenScattergun", (12, 24, 10), seed=179)
    spine(p, [(-10.2, -2.0), (-4.2, -3.2), (3.6, -3.2), (3.6, 2.8), (-10.2, 2.0)])
    shard = [(-5.6, -1.2), (-3.4, -4.2), (0.6, -4.8), (5.0, -3.4), (3.8, -0.4), (5.6, 2.2), (2.6, 4.4), (-2.8, 4.6)]
    pivot(p, shard, [(-5.4, 1.8), (-4.0, -3.6), (-0.8, -4.8), (3.4, -4.0), (5.2, -1.0), (3.6, 3.8), (-1.2, 4.6)], chips=(1, 1))
    p.armor("Primary", bottom(-3.0), [(-3.0, -4.6), (3.0, -4.6), (3.2, 0.2), (1.2, 4.2), (-1.2, 4.2), (-3.2, 0.2)], 1.1, layer="Secondary")

    # The choke.
    tube(p, "Secondary", [(3.0, 3.9, 3.2), (6.2, 3.3, 2.7), (9.2, 2.6, 1.95), (11.4, 2.3, 1.6, 0.6), (11.6, 2.1, 1.4, 0.6), (11.6, 1.9, 1.2, 0.5), (8.0, 2.0, 1.4, 0.5)])
    bores(p, 8.4, 2.0, 1.4, channel="Hardware")
    collar(p, "Hardware", 3.6, 4.5, 3.75, 3.05, 0.6)
    # Black blades close over it, none of them the same length.
    blades = [(2.9, 3.0, 12.0), (0.1, 3.5, 10.6), (-2.8, 3.1, 11.2), (4.2, 0.7, 10.8), (-4.2, 0.9, 12.0), (3.6, -2.3, 11.6), (-3.4, -2.4, 10.4), (0.3, -3.4, 11.8)]
    for x, z, reach in blades:
        near = 0.62 if reach > 11 else 0.74
        p.horn("Primary", [(x * 1.08, 2.9, z * 1.08), (x * 1.18, 5.4, z * 1.14), (x * 0.98, 8.2, z * 0.95), (x * near, reach, z * near)], [0.95, 1.25, 0.85, 0.04], 6, 0.4, (-z, 0, x))
        p.horn("Accent", [(x * 1.3, 4.0, z * 1.25), (x * 1.3, 5.6, z * 1.24), (x * 1.08, 8.2, z * 1.05)], [0.08, 0.16, 0.04], 8)

    # The lamp on the drum, inside a dome that broke.
    c = (0, -6.9, 2.4)
    p.turned("Hardware", (0, -6.9, 0.4), (0, -6.9, 2.6), [(0, 3.1), (0.15, 3.35), (0.4, 3.35), (0.45, 3.05), (0.6, 3.05), (0.65, 3.35), (0.9, 3.35), (1, 2.9)], 36)
    p.ball("Glow", (0, -6.9, 2.95), 1.15, 24)
    p.turned("Accent", (0, -6.9, 2.5), (0, -6.9, 2.95), [(0, 1.7), (0.5, 1.7), (1, 1.3)], 24)
    for i in range(9):
        a = math.pi * 2 * i / 9
        top_z = (4.9, 4.4, 4.9, 3.7, 4.9, 4.9, 4.1, 4.9, 3.5)[i]
        lean = (top_z - 2.5) / 2.45
        r0, r1 = 2.6, 2.6 - 1.9 * lean**1.6
        mid = 2.6 - 0.35 * lean
        p.horn("Hardware", [(math.cos(a) * r0, c[1] + math.sin(a) * r0, 2.5), (math.cos(a) * mid, c[1] + math.sin(a) * mid, 2.5 + (top_z - 2.5) * 0.55), (math.cos(a + 0.12) * r1, c[1] + math.sin(a + 0.12) * r1, top_z - 0.1)], [0.5, 0.42, 0.05], 6, 0.4, (-math.sin(a), math.cos(a), 0))
    p.ring_of_bolts(top(2.5, -6.9), 3.0, 12, 0.0, 0.2, 0.2)

    p.slab("Primary", cross(-4.7), p.chipped(box(-3.3, -3.0, 3.3, 1.6, 0.9), 1), 5.6, 0.3, both=True)
    flank(p, 3.2, [(-10.6, 0.2), (-9.0, -2.6), (-5.0, -3.0), (-5.0, 0.6), (-8.0, 1.2)], 1.1, layer="Secondary")
    for x, l in ((1, 11.9), (-1, 11.2)):
        p.horn("Primary", [(x * 3.6, -7.2, -1.6), (x * 5.0, -8.8, -2.4), (x * 5.2, -10.4, -3.4), (x * 4.4, -l, -4.4)], [0.9, 0.75, 0.45, 0.04], 6, 0.5)
    for k in range(4):
        x = (-2.2, -0.8, 0.9, 2.3)[k]
        p.hose([(x, -9.9, 0.6), (x * 1.1, -11.0, 0.2), (x * 0.9, -11.3, -1.2 - k % 2 * 0.5), (x * 0.5, -10.6, -2.4)], 0.22)
    breech_cap(p, -10.2, 1.4, 1.9, 6, -12, -0.8)
    return p
