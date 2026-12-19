"""Dispersal Order: the Riot scattergun. An auto, so a drum hangs under the barrel. Riot shields cover the sides."""

from kit.kit import Part, box
from kit.scattergun import bores, drum, pivot, spine
from kit.weapon import bottom, breech_cap, collar, cross, flank, flank_slab, front, right, left, top, tube

GRADE = "Riot"


def build():
    p = Part("RiotScattergun", (12, 24, 10), seed=131)
    spine(p, [(-10.2, -2.2), (-4.0, -3.2), (3.6, -3.2), (3.6, 3.4), (-7.0, 3.4), (-10.2, 2.2)])
    pivot(p, box(-4.6, -4.5, 4.6, 4.5, 1.6), box(-4.6, -4.5, 3.6, 4.5, 1.6), chips=(1, 1))
    p.armor("Primary", top(3.2), box(-3.3, -4.4, 3.3, 3.4, 1.0), 1.1, layer="Primary", chips=1)
    p.armor("Primary", bottom(-3.0), box(-3.2, -4.4, 3.2, 2.2, 1.0), 1.1, chips=1)

    # A square barrel, raised to leave room for the drum.
    z = 1.2
    tube(p, "Secondary", [(3.0, 3.9, 2.5), (11.0, 3.9, 2.5), (11.4, 4.2, 2.75), (12, 4.0, 2.55), (12, 3.5, 2.05, 0.6), (7.4, 3.4, 2.0, 0.6)], z)
    p.armor("Primary", top(z + 2.4), box(-3.2, 4.2, 3.2, 9.4, 0.9), 0.75, layer="Secondary", chips=1)
    flank(p, 3.7, box(4.4, -0.6, 10.2, 3.0, 0.9), 0.75, chips=1)
    for side, sign in ((right, 1), (left, -1)):
        p.vent(side(4.5 * sign, 7.3 * sign, 1.2), 3.6, 1.5, 4)
    collar(p, "Accent", 10.4, 11.2, 3.95, 2.55, 0.42, z=z)
    bores(p, 7.6, 3.3, 1.95, z)

    # The drum on its hanger.
    drum(p, 3.9, 7.5, -2.5, 2.4)
    p.ring_of_bolts(front(7.25, 0, -2.5), 1.8, 8, 0, 0.26)
    p.turned("Accent", (0, 7.3, -2.5), (0, 8.5, -2.5), [(0, 1.15), (0.35, 1.15), (0.45, 1.0), (0.8, 1.0), (1, 0.7)], 24)
    hanger = [(4.6, -2.8), (7.0, -2.8), (7.0, -0.4), (4.6, -0.4)]
    flank_slab(p, "Accent", 2.2, hanger, 1.0)
    for side, sign in ((right, 1), (left, -1)):
        for y in (5.2, 6.4):
            p.bolt(side(3.2 * sign), y * sign, -1.9, 0, 0.28)

    # Shields on the back half, with a small light behind bars.
    flank(p, 2.9, [(-10.4, -1.8), (-9.2, -3.2), (-5.0, -3.2), (-5.0, 3.2), (-9.2, 3.2), (-10.4, 2.0)], 1.25, layer="Primary", chips=1)
    for side, sign in ((right, 1), (left, -1)):
        mid = -7.4 * sign
        p.slab("Glow", side(4.3 * sign), box(mid - 1.1, -0.2, mid + 1.1, 0.15), 0.2, 0.03)
        for k in range(5):
            p.slab("Hardware", side(4.3 * sign), box(mid - 1.1 + k * 0.55 - 0.09, -0.45, mid - 1.1 + k * 0.55 + 0.09, 0.4), 0.36, 0.04)
    p.fins("Hardware", top(2.5, -7.4), 4.2, 1.75, 4.4, 7)
    p.slab("Primary", cross(-9.6), box(-2.9, -2.7, 2.9, 2.7, 0.9), 1.3, 0.3, both=True)
    breech_cap(p, -10.8, 1.6, 2.15, 6, -12)
    p.hose([(2.4, -4.8, -3.3), (2.6, -2.0, -4.6), (2.2, 2.2, -4.5), (1.6, 4.4, -3.4)], 0.24)
    p.hose([(-2.4, -4.8, -3.3), (-2.6, -2.0, -4.6), (-2.2, 2.2, -4.5), (-1.6, 4.4, -3.4)], 0.24)
    return p
