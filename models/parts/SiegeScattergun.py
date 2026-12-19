"""Grapeshot: the Siege scattergun. Eight thick barrels in one drum-sized mouth, and iron balls in a cage on the roof."""

import math

from kit.kit import Part, box
from kit.scattergun import pivot, round_bores, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank, left, right, top, tube

GRADE = "Siege"


def build():
    p = Part("SiegeScattergun", (12, 24, 10), seed=149)
    spine(p, [(-10.4, -3.0), (3.6, -3.4), (3.6, 3.2), (-4.4, 3.2), (-5.0, 1.0), (-10.4, 1.0)])
    pivot(p, box(-4.0, -4.7, 4.6, 4.6, 1.7), box(-4.6, -4.7, 4.0, 4.6, 1.7))
    p.armor("Primary", top(3.0), box(-3.3, -3.6, 3.3, 3.4, 1.0), 1.15, layer="Primary", chips=2)
    p.armor("Primary", bottom(-3.2), box(-3.3, -4.6, 3.3, 2.6, 1.0), 1.1, layer="Primary", chips=1)

    # The mouth: a cast ring as thick as a mortar's, with three hoops.
    tube(p, "Secondary", [(3.0, 4.2, 4.1), (11.2, 4.2, 4.1), (11.8, 4.5, 4.4), (12, 4.3, 4.2), (12, 3.6, 3.5), (9.0, 3.4, 3.3)], sides=40)
    collar(p, "Primary", 3.2, 5.0, 4.2, 4.1, 0.75, sides=40, chamfer=0.25)
    collar(p, "Accent", 6.0, 6.8, 4.2, 4.1, 0.4, sides=40)
    collar(p, "Primary", 8.2, 10.9, 4.2, 4.1, 0.65, sides=40, chamfer=0.25)
    round_bores(p, 9.6, 3.35)
    p.ring_of_bolts(cross(8.2), 4.5, 16, 0, 0.2)
    # Ribs between the hoops keep the ring from looking like a pipe.
    for i in range(12):
        a = math.pi * 2 * (i + 0.5) / 12
        c, s = math.cos(a), math.sin(a)
        p.turned("Hardware", (c * 4.35, 4.8, s * 4.25), (c * 4.35, 8.5, s * 4.25), [(0, 0.22), (0.1, 0.34), (0.35, 0.34), (0.4, 0.24), (0.9, 0.24), (1, 0.2)], 12)

    # The cage with spare shot.
    for x in (-1.45, 1.45):
        for k in range(2):
            p.ball("Hardware", (x, -9.1 + k * 2.6, 2.25), 1.3)
    p.ball("Hardware", (0, -7.8, 3.3), 1.25)
    for y in (-10.3, -7.8, -5.3):
        p.horn("Accent", [(-2.8, y, 0.8), (-3.1, y, 3.3), (-1.6, y, 4.5), (1.6, y, 4.5), (3.1, y, 3.3), (2.8, y, 0.8)], [0.22], 12)
    for x, z in ((-3.05, 3.0), (3.05, 3.0), (0, 4.6)):
        p.turned("Hardware", (x, -10.8, z), (x, -4.9, z), [(0, 0.14), (0.02, 0.26), (0.08, 0.26), (0.1, 0.16), (0.9, 0.16), (0.92, 0.26), (0.98, 0.26), (1, 0.14)], 12)

    p.slab("Primary", cross(-4.9), p.chipped(box(-3.7, -4.0, 3.7, 0.9, 1.0), 2), 5.8, 0.32, both=True)
    flank(p, 3.6, box(-10.5, -3.6, -5.0, 0.6, 1.0), 1.0, layer="Secondary", chips=1)
    for side, sign in ((right, 1), (left, -1)):
        mid = -7.75 * sign
        p.slab("Hardware", side(4.85 * sign), box(mid - 1.2, -2.3, mid + 1.2, -0.7, 0.3), 0.2, 0.06)
        for k in range(3):
            y = mid + (k - 1) * 0.75
            p.slab("Accent", side(5.0 * sign), [(y - 0.3, -2.0), (y + 0.0, -2.0), (y + 0.3, -1.0), (y - 0.0, -1.0)], 0.12, 0.03)
    breech_cap(p, -10.6, 1.7, 2.3, 8, -12, -1.6)
    for x in (-2.6, 2.6):
        p.caged_glow((x, -11.4, 0.1), (x, -10.5, 0.1), 0.45, 8)
        p.hose([(x, -10.9, -0.4), (x * 1.35, -11.3, -1.6), (x * 1.2, -11.2, -2.9), (x * 0.9, -10.5, -3.3)], 0.2)
    return p
