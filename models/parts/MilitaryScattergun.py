"""Trench Broom: the Military scattergun. A choke: a long barrel under a heat shield full of slots, with a duckbill at the end."""

from kit.kit import Part, box
from kit.scattergun import bores, pivot, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank, flank_slab, right, left, top, tube

GRADE = "Military"


def build():
    p = Part("MilitaryScattergun", (12, 24, 10), seed=137)
    spine(p, [(-10.0, -2.4), (2.4, -3.0), (2.4, 3.0), (-7.4, 3.0), (-10.0, 1.6)])
    pivot(p, box(-3.0, -4.6, 5.6, 4.5, 1.8), box(-5.6, -4.5, 3.0, 4.5, 1.6))
    p.armor("Primary", top(2.8), box(-3.2, -4.8, 3.2, 2.4, 1.0), 1.1, layer="Primary", chips=2)
    p.armor("Primary", bottom(-2.8), box(-3.2, -4.8, 3.2, 2.4, 1.0), 1.1, layer="Primary", chips=1)
    p.slab("Primary", cross(4.0), p.chipped(box(-4.6, -4.1, 4.6, 4.1, 1.5), 1), 1.8, 0.35, both=True)

    # The barrel gets lower but stays wide, like a duckbill.
    tube(p, "Secondary", [(3.4, 3.3, 2.5), (8.6, 3.1, 2.3), (10.2, 3.2, 1.8, 0.7), (11.7, 3.4, 1.55, 0.6), (12, 3.2, 1.4, 0.6), (12, 2.8, 1.0, 0.4), (8.0, 2.5, 1.5, 0.5)])
    bores(p, 8.3, 2.4, 1.45)
    # The heat shield: ribs across the top and the sides with slots between them.
    for i in range(5):
        y = 4.3 + i * 0.98
        roof = [(-3.9, -0.6), (-3.4, -0.6), (-3.4, 2.1), (-2.5, 3.0), (2.5, 3.0), (3.4, 2.1), (3.4, -0.6), (3.9, -0.6), (3.9, 2.3), (2.75, 3.5), (-2.75, 3.5), (-3.9, 2.3)]
        p.slab("Primary", cross(y + 0.55), roof, 0.55, 0.06, both=True)
    flank_slab(p, "Primary", 3.3, box(4.0, -1.2, 9.2, -0.4, 0.2), 0.75, 0.12)
    for side, sign in ((right, 1), (left, -1)):
        for k in range(4):
            p.bolt(side(4.05 * sign), (4.7 + k * 1.25) * sign, -0.8, 0, 0.22)
    collar(p, "Accent", 9.1, 10.0, 3.15, 2.2, 0.5)
    collar(p, "Hardware", 11.0, 11.6, 3.35, 1.65, 0.35, 0.7)
    # The pump under the barrel, on two rods.
    for x in (-1.5, 1.5):
        p.turned("Detail", (x, 3.6, -3.0), (x, 10.4, -3.0), [(0, 0.3), (0.94, 0.3), (0.95, 0.5), (0.99, 0.5), (1, 0.36)], 14)
    p.slab("Accent", cross(8.6, 0, -3.1), box(-2.7, -1.2, 2.7, 1.0, 0.6), 3.4, 0.25, both=True)
    for k in range(5):
        p.slab("Hardware", cross(8.2 - k * 0.6, 0, -3.1), box(-2.85, -1.35, 2.85, 0.6, 0.6), 0.28, 0.06, both=True)

    # A side saddle with shells, and the amber light on the roof.
    flank(p, 2.9, box(-9.8, -2.2, -6.0, 2.2, 0.9), 1.0, layer="Secondary", chips=1)
    shell = [(0, 0.42), (0.04, 0.56), (0.14, 0.56), (0.16, 0.48), (0.9, 0.48), (1, 0.36)]
    for i in range(3):
        p.turned("Accent", (4.75, -9.1 + i * 1.15, -1.6), (4.75, -9.1 + i * 1.15, 1.7), shell, 16)
    p.slab("Hardware", right(4.0), box(-9.8, -0.35, -6.1, 0.35, 0.15), 1.35, 0.1)
    p.vent(left(-4.2, -7.9, 0), 2.2, 2.4, 4)
    p.slab("Primary", cross(-9.2), box(-3.0, -2.6, 3.0, 2.4, 0.9), 1.5, 0.3, both=True)
    breech_cap(p, -10.6, 1.6, 2.1, 8, -12)
    p.caged_glow((-0.8, -7.4, 3.4), (0.8, -7.4, 3.4), 0.6, 10)
    for x in (-1.1, 0.8):
        p.slab("Accent", right(x), [(-8.3, 2.8), (-6.5, 2.8), (-6.9, 4.1), (-7.9, 4.1)], 0.3, 0.08, both=True)
    for x in (-4.0, 4.0):
        p.piston((x, 4.0, -2.4), (x * 0.85, 9.4, -1.6), 0.5)
    return p
