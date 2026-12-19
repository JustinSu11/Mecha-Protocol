"""Girder Gun: the Salvage railgun. The heavy style, so two thick building girders and a big strapped capacitor pack."""

from kit.kit import Part, box
from kit.railgun import clamp
from kit.weapon import breech_cap, cheeks, cross, flip, front, left, out, right

GRADE = "Salvage"


def build():
    p = Part("SalvageRailgun", (10, 48, 10), seed=23)

    # Two I-beams with stiffeners, bolted joint plates and a thick shoe at the muzzle.
    beam = [(-2.3, 1.15), (2.3, 1.15), (2.3, 1.7), (0.5, 1.9), (0.5, 3.35), (2.3, 3.55), (2.3, 4.1)]
    beam += [(-2.3, 4.1), (-2.3, 3.55), (-0.5, 3.35), (-0.5, 1.9), (-2.3, 1.7)]
    for s in (1, -1):
        p.slab("Secondary", cross(22.6), flip(beam, s), 18.4, 0.1, both=True)
        for i in range(5):
            y = 7.0 + i * 3.05
            for side, sign in ((right, 1), (left, -1)):
                rib = [(y * sign - 0.2, 1.6), (y * sign + 0.2, 1.6), (y * sign + 0.2, 3.65), (y * sign - 0.2, 3.65)]
                p.slab("Secondary", side(0.45 * sign), flip(rib, s), 1.7, 0.06)
        for y in (9.6, 18.4):
            for side, sign in ((right, 1), (left, -1)):
                f = y * sign
                plate = flip([(f - 1.2, 1.85), (f + 1.2, 1.85), (f + 1.2, 3.4), (f - 1.2, 3.4)], s)
                p.slab("Accent", side(0.48 * sign), plate, 0.45, 0.12)
                for k in (-0.75, 0.75):
                    p.bolt(side(0.48 * sign), f + k, 2.62 * s, 0.45, 0.26)
        for y in (12.9, 20.9):
            clamp(p, s, y, 2.3, 1.15, 3.9, 0.95)
        shoe = [(21.9, 1.12), (23.3, 1.12), (24, 1.7), (24, 2.9), (22.9, 4.2), (21.9, 4.2)]
        for x in (-1.9, 0.6):
            p.slab("Primary", right(x), flip(shoe, s), 1.3, 0.16, both=True)
        p.slab("Hardware", right(-0.7), flip([(21.9, 1.3), (23.4, 1.3), (23.4, 3.6), (21.9, 3.6)], s), 1.4, 0.1, both=True)
        p.armor("Primary", out(s)(3.9 * s), box(-2.5, 5.2, 2.5, 11.6, 0.9), 0.7, layer="Secondary", chips=2)

    # The frame, and a wide block that the girders are bolted into.
    p.slab("Secondary", right(-2.0), box(-13.5, -3.2, 5.2, 3.2, 0.8), 4.0, 0.3, both=True)
    p.slab("Primary", cross(5.4), p.chipped(box(-3.7, -4.6, 3.7, 4.6, 1.3), 2), 1.5, 0.28, both=True)
    p.ring_of_bolts(front(5.4), 3.7, 8, 0, 0.3, turn=0.4)
    cheeks(p, box(-4.6, -4.5, 9.6, 4.5, 1.6), box(-9.6, -4.5, 4.6, 4.5, 1.4))
    for y0, y1 in ((-9.8, -4.4), (-4.0, 3.9)):
        for s in (1, -1):
            p.armor("Primary", out(s)(3.1 * s), box(-2.9, y0, 2.9, y1, 0.8), 1.1, layer="Primary", chips=1)
    # A second layer on both cheeks, behind the pivot.
    p.armor("Primary", right(2.95), [(-9.2, -3.6), (-4.6, -3.6), (-3.5, -2.2), (-3.5, 2.2), (-4.6, 3.6), (-9.2, 3.6)], 0.75, chips=1)
    p.vent(right(3.7, -6.5), 2.6, 4.2, 6)
    p.armor("Primary", left(-2.95), [(5.0, -3.6), (9.2, -3.6), (9.2, 3.6), (5.0, 3.6), (4.3, 2.2), (4.3, -2.2)], 0.6, chips=1)
    p.patch("Secondary", left(-3.55), 6.9, 0.5, 2.2, 2.6, 0.06)

    # The capacitor pack: a steel core with three straps, and a can on every side between them.
    core = box(-3.7, -3.7, 3.7, 3.7, 0.9)
    p.slab("Primary", cross(-12.2), core, 10.4, 0.3, both=True)
    for y in (-13.83, -17.34, -20.85):
        p.band("Accent", cross(y + 0.6), box(-4.2, -4.2, 4.2, 4.2, 1.1), -0.38, 0.75, 0, 1.2)
        for z in (-2.2, 2.2):
            p.bolt(right(4.55, y, z), 0, 0, 0, 0.36)
            p.bolt(left(-4.55, y, z), 0, 0, 0, 0.36)
        # The turnbuckle that pulls the strap tight.
        p.turned("Detail", (4.6, y, -1.5), (4.6, y, 1.5), [(0, 0.2), (0.2, 0.2), (0.22, 0.36), (0.45, 0.36), (0.5, 0.26), (0.55, 0.36), (0.78, 0.36), (0.8, 0.2), (1, 0.2)], 12)
    can = [(0, 1.1), (0.1, 1.25), (0.35, 1.25), (0.4, 1.05), (0.5, 1.05), (0.55, 1.25), (0.8, 1.25), (0.85, 1.0), (1, 0.85)]
    for y in (-15.58, -19.1):
        for z in (-1.75, 1.75):
            p.turned("Hardware", (3.5, y, z), (4.6, y, z), can, 18)
            p.turned("Hardware", (-3.5, y, z), (-4.6, y, z), can, 18)
            p.bolt(right(4.6, y, z), 0, 0, 0, 0.3)
            p.bolt(left(-4.6, y, z), 0, 0, 0, 0.3)
        for s in (1, -1):
            p.fins("Hardware", out(s)(3.6 * s, y), 5.0, 0.95, 1.9, 4)
    breech_cap(p, -22.5, 2.5, 3.2, 8)
    # Thick bus bars from the pack to the girders, over the roof.
    for x in (-1.5, 1.5):
        p.hose([(x, -12.6, 3.4), (x, -11.2, 4.5), (x, -10.2, 4.4), (x, -9.4, 3.8)], 0.34)
        p.hose([(x, -12.6, -3.4), (x, -11.2, -4.5), (x, -10.2, -4.4), (x, -9.4, -3.8)], 0.34)
    # Recoil cylinders between the block and the first clamps.
    for x in (-3.2, 3.2):
        for s in (1, -1):
            p.piston((x, 5.2, 2.5 * s), (x, 12.2, 2.5 * s), 0.62)
    return p
