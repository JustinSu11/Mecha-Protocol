"""Judgment Bolt: the God railgun. A repeater with a golden scale on each side. Both pans glow."""

import math

from kit.kit import Part, box
from kit.railgun import RAILS, base, mantlet, shoe
from kit.weapon import SIDES, bottom, cross, flip, out, right, top

GRADE = "God"
GLOW = "#ffd257"


def build():
    p = Part("GodRailgun", (10, 48, 10), seed=337)
    half, _ = RAILS["Repeater"]
    leaf = [(-6.0, 0.0), (-4.6, -3.4), (-1.6, -4.8), (2.6, -4.6), (5.2, -2.0), (5.2, 2.0), (2.6, 4.6), (-1.6, 4.8), (-4.6, 3.4)]
    base(p, "Repeater", [(-a, b) for a, b in reversed(leaf)], leaf, chips=(0, 0))

    # The capacitors stand in an arcade: a beam above and below, and a slim column between each two.
    for x in (-1, 1):
        for s in (1, -1):
            beam = [(-20.6, 3.0), (-5.0, 3.0), (-5.0, 3.9), (-20.6, 3.9)]
            p.slab("Primary", right(1.9) if x > 0 else right(-4.6), flip(beam, s), 2.7, 0.2, both=True)
        for i in range(6):
            y = -20.3 + i * 3.0
            column = [(0, 0.5), (0.06, 0.5), (0.09, 0.28), (0.5, 0.34), (0.91, 0.28), (0.94, 0.5), (1, 0.5)]
            p.turned("Accent", (x * 4.0, y, -3.1), (x * 4.0, y, 3.1), column, 12)
    arch = [(-2.0, -20.4), (2.0, -20.4), (2.6, -17.0), (2.6, -8.0), (1.4, -5.2), (-1.4, -5.2), (-2.6, -8.0), (-2.6, -17.0)]
    for side, z in ((top, 2.1), (bottom, -2.1)):
        p.armor("Primary", side(z), arch, 1.9, layer="Primary")
        p.armor("Primary", side(z), box(-2.2, -4.4, 2.2, 3.4, 1.0), 1.5)
    p.slab("Primary", cross(-19.9), box(-3.4, -3.6, 3.4, 3.6, 1.4), 1.7, 0.35, both=True)
    # A fan of blades behind the breech.
    for i in range(9):
        a = math.pi * 2 * i / 9 + math.pi / 2
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent" if i % 2 else "Primary", [(c * 2.4, -20.8, s * 2.4), (c * 3.3, -21.9, s * 3.3), (c * 4.4, -23.8, s * 4.4)], [0.7, 0.8, 0.04], 6, 0.3, (-s, 0, c))

    mantlet(p, [(-2.4, -4.7), (2.4, -4.7), (3.9, -2.2), (3.9, 2.2), (2.4, 4.7), (-2.4, 4.7), (-3.9, 2.2), (-3.9, -2.2)], 6.4, 2.4)
    # Fluted sleeves over the first half of the rails, so the open part is short.
    for s in (1, -1):
        sleeve = [(-2.0, 6.2), (2.0, 6.2), (2.0, 13.2), (0.8, 15.4), (-0.8, 15.4), (-2.0, 13.2)]
        p.armor("Primary", out(s)(3.1 * s), sleeve, 0.9, layer="Primary")
        shoe(p, s, half, [(6.2, 1.5), (14.4, 1.5), (15.6, 2.2), (14.4, 3.2), (6.2, 3.2)], 0.4)
        for k in range(3):
            y = 16.4 + k * 1.9
            for x in (-1, 1):
                feather = [(x * 1.5, y, 2.4 * s), (x * 2.2, y + 0.8, 3.0 * s), (x * (2.6 - k * 0.2), y + 2.6, (3.9 - k * 0.2) * s)]
                p.horn("Accent", feather, [0.6, 0.55, 0.04], 6, 0.35, (0, 1, 0))
        shoe(p, s, half, [(21.6, 1.5), (23.2, 1.5), (23.9, 2.1), (23.0, 3.4), (21.6, 3.4)], 0.45, "Accent")

    # The scale stands in front of the cheek. A post, a beam, and a pan of light on two rods at each end.
    for side, sign in SIDES:
        x, mid = 3.75 * sign, 10.2
        p.slab("Accent", side(2.0 * sign), box(mid * sign - 0.6, -2.9, mid * sign + 0.6, 3.4, 0.3), 1.6, 0.16)
        p.turned("Accent", (2.6 * sign, mid, 2.2), (4.4 * sign, mid, 2.2), [(0, 0.8), (0.7, 0.8), (0.75, 0.6), (1, 0.5)], 18)
        beam = [(x, mid - 3.3, 1.75), (x, mid - 1.6, 2.5), (x, mid, 2.25), (x, mid + 1.6, 2.5), (x, mid + 3.3, 1.75)]
        p.horn("Accent", beam, [0.2, 0.36, 0.45, 0.36, 0.2], 8)
        for y in (mid - 3.2, mid + 3.2):
            for lean in (-0.95, 0.95):
                p.turned("Accent", (x, y, 1.8), (x, y + lean, -0.45), [(0, 0.09), (1, 0.09)], 8)
            p.turned("Accent", (x, y, -1.35), (x, y, -0.4), [(0, 0.25), (0.2, 0.6), (0.6, 1.0), (1, 1.15), (1, 1.0)], 20)
            p.turned("Glow", (x, y, -0.75), (x, y, -0.1), [(0, 0.8), (0.3, 1.02), (0.6, 0.9), (1, 0.3)], 20)
    return p
