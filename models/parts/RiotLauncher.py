"""Tear Gasser: the Riot splash launcher. A long tube with a sight, fed by gas canisters and breathing through two filters."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, box
from kit.launcher import fat_tube, pivot, plug, spine
from kit.weapon import around, bottom, collar, cross, flank, left, right, top

GRADE = "Riot"


def build():
    p = Part("RiotLauncher", (14, 28, 14), seed=223)
    spine(p, [(-12.0, -3.2), (-5.0, -5.0), (4.4, -5.0), (4.4, 4.6), (-12.0, 4.0)])
    pivot(p, box(-5.5, -6.1, 5.5, 6.0, 1.9), box(-5.5, -6.1, 5.5, 6.0, 1.9), chips=(1, 1))
    p.armor("Primary", top(4.5), box(-4.2, -10.6, 4.2, 4.0, 1.2), 1.1, layer="Primary", chips=1)
    p.armor("Primary", bottom(-4.8), box(-4.2, -4.8, 4.2, 4.0, 1.2), 1.1, chips=1)

    # A slimmer, longer tube than on any other launcher, in a jacket with slots.
    fat_tube(p, "Secondary", 3.6, 14.0, 3.5, 0.7)
    collar(p, "Primary", 3.8, 6.4, 3.5, 3.5, 1.1, sides=8, chamfer=0.3)
    for i in range(8):
        a = math.pi * 2 * (i + 0.5) / 8
        p.slab("Primary", around(a, 3.45, 9.2), box(-2.5, -0.95, 2.5, 0.95, 0.4), 0.75, 0.16)
    for y in (6.4, 11.4):
        collar(p, "Accent", y, y + 0.7, 3.5, 3.5, 1.0, sides=8)

    # The gas canisters hang in a row under the tube.
    can = [(0, 0.8), (0.04, 1.05), (0.12, 1.05), (0.15, 0.95), (0.75, 0.95), (0.85, 0.7), (0.87, 0.45), (0.94, 0.5), (1, 0.35)]
    for x in (-3.4, -1.15, 1.15, 3.4):
        p.turned("Hardware" if abs(x) > 2 else "Accent", (x, 4.2, -5.3), (x, 11.2, -5.3), can, 20)
    for y in (5.6, 8.6):
        p.slab("Primary", cross(y + 0.4, 0, -5.3), box(-4.7, -1.25, 4.7, 1.25, 0.6), 0.8, 0.14, both=True)
    for x in (-2.3, 2.3):
        p.slab("Hardware", right(x - 0.35), [(5.2, -4.4), (9.0, -4.4), (8.4, -2.6), (5.8, -2.6)], 0.7, 0.12, both=True)

    # The sight on its rail.
    p.slab("Hardware", top(4.2), box(-0.8, 3.0, 0.8, 11.8, 0.3), 0.7, 0.14)
    p.slab("Hardware", right(-0.5), [(5.6, 4.6), (7.0, 4.6), (7.0, 5.6), (5.6, 5.6)], 1.0, 0.12, both=True)
    p.turned("Primary", (0, 4.2, 5.95), (0, 9.0, 5.95), [(0, 0.75), (0.05, 0.95), (0.2, 0.95), (0.25, 0.7), (0.7, 0.7), (0.78, 1.0), (1, 1.0), (1, 0.75), (0.9, 0.7), (0.9, 0.05)], 24)
    p.slab("Accent", right(-0.3), [(10.4, 4.8), (11.6, 4.8), (11.2, 6.2), (10.8, 6.2)], 0.6, 0.1, both=True)

    # Two filters like on a gas mask, and the lights behind bars.
    flank(p, 3.6, [(-11.8, -2.4), (-10.2, -4.4), (-5.8, -4.4), (-5.8, 3.4), (-10.2, 3.4), (-11.8, 1.8)], 1.1, chips=1)
    disk = [(0, 1.9), (0.2, 2.1), (0.45, 2.1), (0.5, 1.85), (0.6, 1.85), (0.65, 2.05), (0.9, 2.05), (1, 1.8), (1, 1.45), (0.85, 1.4)]
    for x in (-1, 1):
        p.turned("Hardware", (x * 4.5, -8.4, -1.6), (x * 6.6, -8.4, -1.6), disk, 32)
        place = right(6.35, -8.4, -1.6) if x > 0 else left(-6.35, -8.4, -1.6)
        for k in range(6):
            p.slab("Accent", place @ Matrix.Rotation(math.pi / 3 * k, 4, "Z"), box(0.35, -0.16, 1.5, 0.16, 0.08), 0.28, 0.05)
        p.turned("Accent", place @ Vector((0, 0, -0.1)), place @ Vector((0, 0, 0.4)), [(0, 0.5), (0.6, 0.5), (1, 0.3)], 12)
        side = right(4.65) if x > 0 else left(-4.65)
        mid = -8.4 * x
        p.slab("Glow", side, box(mid - 1.6, 1.7, mid + 1.6, 2.1), 0.25, 0.04)
        for k in range(7):
            at = mid - 1.5 + k * 0.5
            p.slab("Hardware", side, box(at - 0.1, 1.4, at + 0.1, 2.4), 0.4, 0.04)
        p.hose([(x * 5.4, -6.6, -2.6), (x * 5.8, -4.8, -5.2), (x * 5.0, 0.0, -6.4), (x * 4.0, 4.4, -5.6)], 0.34)
    p.slab("Primary", cross(-11.4), box(-3.6, -3.2, 3.6, 3.6, 1.2), 1.3, 0.35, both=True)
    plug(p, -12.5, 2.0, 2.7, 8)
    return p
