"""Lamp Post: the Street railgun. Repeater style, so short rails and a row of capacitors: four street lanterns on a post."""

import math

from mathutils import Matrix

from kit.kit import Part, bite, box
from kit.railgun import clamp
from kit.weapon import bottom, breech_cap, cheeks, cross, flip, left, out, right, top

GRADE = "Street"
LANTERNS = [-13.16 + (i - 1.5) * 3.06 for i in range(4)]


def lantern(p, y):
    """A capacitor behind a guard, with a hood over it. Street-Grade has no lights, so the lens is bare metal."""
    z = -0.35
    cell = [(0, 1.1), (0.15, 1.3), (0.45, 1.3), (0.5, 1.1), (0.62, 1.1), (0.66, 1.38), (0.8, 1.38), (0.8, 1.1)]
    p.turned("Hardware", (2.4, y, z), (4.5, y, z), cell + [(0.7, 1.0), (0.7, 0.2)], 20)
    p.turned("Detail", (3.7, y, z), (4.35, y, z), [(0, 0.98), (0.4, 0.94), (0.75, 0.62), (1, 0.2)], 16)
    for i in range(3):
        bar = right(4.02, y, z) @ Matrix.Rotation(i * math.pi / 3, 4, "Z")
        p.slab("Hardware", bar, box(-1.3, -0.1, 1.3, 0.1), 0.5, 0.03)
    hood = [(-1.3, 0.9), (1.3, 0.9), (1.3, 1.35), (0.8, 1.8), (-0.8, 1.8), (-1.3, 1.35)]
    p.slab("Accent", right(2.3, y, z), hood, 2.55, 0.14)


def build():
    p = Part("StreetRailgun", (10, 48, 10), seed=31)

    p.slab("Secondary", right(-2.0), box(-21.8, -2.9, 8.6, 2.9, 1.0), 4.0, 0.3, both=True)
    cheeks(p, [(-7.4, -2.6), (-5.2, -4.5), (6.6, -4.5), (8.6, -2.8), (8.6, 2.8), (6.6, 4.5), (-5.2, 4.5), (-7.4, 2.6)], box(-5.4, -4.5, 7.4, 4.5, 1.8))
    # The second layer: a plate in front of the pivot on each side, with slanted stripes in raised metal.
    for side, sign, y0, y1 in ((right, 1, 3.7, 7.0), (left, -1, -7.0, -4.4)):
        p.armor("Primary", side(2.95 * sign), box(y0, -2.9, y1, 2.9, 0.5), 0.7, rivets=False, chips=1)
        for k in range(3):
            z = -1.9 + k * 1.5
            p.slab("Accent", side(3.65 * sign), [(y0 + 0.85, z), (y1 - 0.85, z + 0.55), (y1 - 0.85, z + 1.15), (y0 + 0.85, z + 0.6)], 0.14, 0.04)
    p.patch("Secondary", left(-3.02), 5.9, 0, 2.2, 3.2, 0)

    # The rack of lanterns on the right.
    p.slab("Secondary", right(1.9), box(-19.8, -2.9, -6.4, 2.2, 0.5), 0.7, 0.16)
    for y in LANTERNS:
        lantern(p, y)
    for y in [LANTERNS[0] - 1.53] + [a + 1.53 for a in LANTERNS]:
        p.slab("Primary", right(2.3, y), [(-0.16, -2.7), (0.16, -2.7), (0.16, 1.9), (-0.16, 1.9)], 1.9, 0.07)
    p.slab("Accent", right(2.3), box(-19.6, -3.2, -6.7, -2.5, 0.2), 2.0, 0.14)
    for y in LANTERNS:
        p.bolt(right(4.3, y, -2.85), 0, 0, 0, 0.24)

    # Roof and belly, stepped down towards the back.
    for y0, y1 in ((-20.6, -13.5), (-13.1, -5.8)):
        plate = [(-2.6, y0), (2.6, y0), (2.6, y1 - 1.0), (1.6, y1), (-1.6, y1), (-2.6, y1 - 1.0)]
        p.armor("Primary", top(2.6), bite(plate, 5, 0.5, 2.2, 0.5), 0.75, chips=1)
        p.armor("Primary", bottom(-2.6), plate, 1.0, layer="Primary", chips=1)
    for s in (1, -1):
        p.armor("Primary", out(s)(2.8 * s), box(-2.7, -5.0, 2.7, 7.2, 1.0), 1.15, layer="Primary", chips=1)
    # The post over the roof. It feeds the lanterns, and you can see between it and the armor.
    post = [(0, 0.3), (0.01, 0.42), (0.98, 0.42), (1, 0.3)]
    p.turned("Hardware", (1.2, -20.8, 4.42), (1.2, -5.2, 4.42), post, 14)
    for y in (-20.0, -13.3, -6.4):
        leg = [(y - 0.8, 3.1), (y + 0.8, 3.1), (y + 0.45, 4.1), (y + 0.45, 4.75), (y + 0.25, 4.95), (y - 0.25, 4.95), (y - 0.45, 4.75), (y - 0.45, 4.1)]
        p.slab("Accent", right(0.65), leg, 1.1, 0.12, both=True)
        p.bolt(right(1.75), y, 4.42, 0, 0.26)
    for y in LANTERNS:
        p.hose([(1.4, y + 0.5, 4.4), (2.6, y + 0.4, 4.3), (3.3, y + 0.15, 3.0), (3.2, y, 1.5)], 0.17)

    # Clean flank on the left: vents and three cables.
    p.armor("Primary", left(-2.0), box(9.0, -2.5, 20.4, 2.3, 0.9), 1.1, layer="Primary", chips=2)
    p.vent(left(-3.35, -17.2), 4.2, 2.2, 5)
    for k in range(2):
        z = -1.0 + k * 0.7
        p.hose([(-3.2, -14.4, z), (-3.8, -12.5, z - 0.3), (-3.8, -10.5, z - 0.2), (-2.9, -8.6, z)], 0.2)

    # Breech.
    p.slab("Primary", cross(-20.4), p.chipped(box(-3.3, -3.5, 3.3, 3.3, 1.1), 1), 2.2, 0.35, both=True)
    breech_cap(p, -22.5, 1.9, 2.6, 8)

    # Short rails with cooling fins, and a split shoe that flares out at the muzzle.
    p.slab("Primary", cross(9.4), box(-3.6, -4.3, 3.6, 4.3, 1.5), 1.8, 0.28, both=True)
    for s in (1, -1):
        rail = [(7.6, 1.2), (22.8, 1.2), (24, 1.6), (24, 2.3), (22.6, 3.3), (13.6, 3.3), (11.8, 4.0), (7.6, 4.0)]
        p.slab("Secondary", right(-1.6), flip(rail, s), 3.2, 0.2, both=True)
        p.slab("Hardware", right(-0.8), flip([(9.6, 1.13), (23.0, 1.13), (23.0, 1.5), (9.6, 1.5)], s), 1.6, 0.06, both=True)
        p.armor("Primary", out(s)(3.2 * s), [(-2.0, 9.6), (2.0, 9.6), (2.0, 13.2), (1.3, 14.0), (-1.3, 14.0), (-2.0, 13.2)], 0.95, chips=1)
        p.fins("Hardware", out(s)(3.2 * s, 17.5), 2.6, 0.8, 2.6, 6)
        for y in (15.3, 19.9):
            clamp(p, s, y, 1.6, 1.2, 3.3, 0.7)
        shoe = [(21.2, 1.75), (23.4, 1.75), (23.9, 2.3), (23.2, 3.9), (22.4, 3.9), (21.2, 3.0)]
        for x in (-2.05, 1.55):
            p.slab("Primary", right(x), flip(shoe, s), 0.5, 0.1, both=True)
            for y in (21.8, 22.8):
                p.rivet(right(x + 0.5) if x > 0 else left(x), y if x > 0 else -y, 2.5 * s, 0)
        for x in (-2.9, 2.9):
            p.piston((x, 9.2, 2.3 * s), (x, 14.9, 2.3 * s), 0.55)
    return p
