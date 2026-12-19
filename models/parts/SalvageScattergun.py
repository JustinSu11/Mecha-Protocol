"""Hail Mary: the Salvage scattergun. A blunderbuss with a hammered bell, hooped like a barrel."""

from kit.kit import Part, box
from kit.scattergun import bores, pivot, spine
from kit.weapon import bottom, breech_cap, collar, flank, right, left, top, tube

GRADE = "Salvage"


def build():
    p = Part("SalvageScattergun", (12, 24, 10), seed=113)
    spine(p, [(-9.4, -2.4), (-4.6, -3.2), (3.4, -3.2), (3.4, 3.2), (-4.6, 3.2), (-9.4, 2.0)])
    pivot(p, box(-4.6, -4.5, 4.8, 4.5, 1.5), box(-4.8, -4.5, 3.4, 4.5, 1.5))
    for out, z in ((top, 3.0), (bottom, -3.0)):
        p.armor("Primary", out(z), box(-3.3, -4.3, 3.3, 2.8, 1.0), 1.15, layer="Primary", chips=1)

    # The bell. It starts narrow and opens to the full size of the block.
    bell = [(2.6, 3.0, 2.8), (5.2, 2.7, 2.5), (7.4, 2.8, 2.55), (9.2, 3.5, 3.05), (10.6, 4.7, 3.95), (11.5, 5.75, 4.75), (11.8, 5.95, 4.92)]
    bell += [(12, 5.8, 4.8), (11.9, 5.5, 4.5), (10.8, 4.35, 3.6), (9.2, 3.1, 2.7), (6.2, 2.4, 2.15)]
    tube(p, "Accent", bell, sides=40)
    collar(p, "Primary", 2.9, 4.4, 2.85, 2.65, 0.75, sides=32)
    collar(p, "Hardware", 6.3, 7.0, 2.75, 2.5, 0.35, sides=32)
    collar(p, "Hardware", 8.5, 9.1, 3.3, 2.9, 0.35, sides=32)
    bores(p, 6.5, 2.3, 2.0, channel="Hardware")
    # Rods along the barrel hold the hoops.
    for x, z in ((2.35, 2.25), (-2.35, 2.25), (2.35, -2.25), (-2.35, -2.25)):
        p.turned("Detail", (x, 3.6, z), (x * 1.2, 9.2, z * 1.18), [(0, 0.2), (0.04, 0.34), (0.12, 0.34), (0.14, 0.18), (0.86, 0.18), (0.88, 0.34), (0.96, 0.34), (1, 0.2)], 12)
    for x in (-3.9, 3.9):
        p.piston((x, 3.0, 0), (x * 1.02, 8.5, 0), 0.66)
        p.slab("Primary", right(3.35 if x > 0 else -4.75), box(7.9, -0.7, 8.9, 0.7, 0.25), 1.4, 0.14, both=True)

    # The breech: a pressure tank between two straps, with a big striker on top.
    tank = [(0, 1.6), (0.1, 2.5), (0.2, 2.95), (0.86, 2.95), (0.96, 2.6), (1, 2.3)]
    p.turned("Primary", (0, -10.6, -0.4), (0, -4.2, -0.4), tank, 32)
    for y in (-8.9, -6.0):
        collar(p, "Accent", y, y + 0.9, 2.95, 2.95, 0.42, z=-0.4, sides=32)
        for side, sign in ((right, 1), (left, -1)):
            p.bolt(side(3.35 * sign), (y + 0.45) * sign, -0.4, 0, 0.36)
    lock = [(-9.4, 2.6), (-5.0, 2.6), (-5.0, 3.5), (-6.4, 3.9), (-7.6, 4.8), (-8.6, 4.8), (-9.4, 4.0)]
    p.slab("Hardware", right(-0.7), lock, 1.4, 0.2, both=True)
    p.joint((-1.1, -8.2, 3.7), (1.1, -8.2, 3.7), 0.7, "Accent")
    breech_cap(p, -10.3, 1.5, 2.0, 6, -12, -0.4)
    flank(p, 3.0, box(-8.0, -3.6, -4.9, 2.6, 0.9), 0.8, chips=1)
    p.hose([(2.6, -9.7, 1.2), (4.2, -8.6, 2.4), (4.4, -6.2, 2.8), (3.8, -4.4, 2.6)], 0.25)
    return p
