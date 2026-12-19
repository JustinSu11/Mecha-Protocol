"""Curfew: the Riot railgun. The long style, so very long thin rails and a scope on top, behind riot shield plates."""

from kit.kit import Part, box
from kit.railgun import clamp
from kit.weapon import bottom, breech_cap, cheeks, cross, flip, left, out, right, top

GRADE = "Riot"


def build():
    p = Part("RiotRailgun", (10, 48, 10), seed=47)

    # A slim body that gets lower towards the back.
    spine = [(-20.6, -1.6), (-12, -2.6), (2.6, -2.6), (2.6, 2.2), (-12, 2.2), (-20.6, 1.4)]
    p.slab("Secondary", right(-1.9), spine, 3.8, 0.3, both=True)
    cheeks(p, box(-4.3, -4.6, 5.4, 4.6, 1.8), box(-5.2, -4.2, 3.4, 3.4, 1.3), chips=(1, 1))

    # Shield plates: thick, slanted and bolted on in layers, with a gap between them.
    for side, sign in ((right, 1), (left, -1)):
        for y0, y1, z0, z1 in ((-12.6, -5.6, -3.4, 2.7), (-19.6, -13.1, -2.7, 2.2)):
            a, b = (y0, y1) if sign > 0 else (-y1, -y0)
            slant = 0.9
            shield = [(a, z0 + slant), (a + slant, z0), (b - slant, z0), (b, z0 + slant), (b, z1 - slant), (b - slant, z1), (a + slant, z1), (a, z1 - slant)]
            p.armor("Primary", side(1.85 * sign), shield, 1.25, layer="Primary", chips=1)
        # A light slit behind bars in the front plate, and a vent in the back one.
        mid = -9.1 * sign
        p.slab("Glow", side(3.3 * sign), box(mid - 1.5, -0.55, mid + 1.5, -0.2), 0.16, 0.03)
        for k in range(6):
            p.slab("Hardware", side(3.3 * sign), box(mid - 1.5 + k * 0.6 - 0.1, -0.75, mid - 1.5 + k * 0.6 + 0.1, 0.0), 0.32, 0.04)
        p.vent(side(3.35 * sign, -16.35, -0.25), 3.2, 2.0, 5)
    for y0, y1 in ((-12.4, -5.4), (-5.0, 1.8)):
        p.armor("Primary", bottom(-2.5), box(-2.3, y0, 2.3, y1, 0.9), 1.1, layer="Primary", chips=1)
    p.armor("Primary", top(2.1), box(-2.2, -12.6, 2.2, 1.6, 0.7), 0.75, chips=1)
    p.armor("Primary", top(1.5), box(-2.0, -19.8, 2.0, -13.1, 0.9), 0.9, layer="Secondary", chips=1)

    # The scope on two feet. Nothing is next to it, so it stands out from the side.
    tube = [(0, 0.62), (0.02, 0.84), (0.14, 0.84), (0.17, 0.6), (0.3, 0.6), (0.31, 0.72), (0.4, 0.72), (0.41, 0.58)]
    tube += [(0.66, 0.58), (0.68, 0.7), (0.74, 0.7), (0.78, 0.92), (0.97, 0.92), (1, 0.84), (1, 0.7), (0.96, 0.68), (0.96, 0.1)]
    p.turned("Hardware", (0, -12.2, 4.05), (0, -0.8, 4.05), tube, 20)
    p.turned("Detail", (0, -1.35, 4.05), (0, -1.05, 4.05), [(0, 0.66), (0.5, 0.6), (1, 0.25)], 16)
    for y in (-9.4, -3.99):
        foot = [(y - 1.0, 2.8), (y + 1.0, 2.8), (y + 0.55, 3.35), (y + 0.55, 4.7), (y + 0.3, 4.95), (y - 0.3, 4.95), (y - 0.55, 4.7), (y - 0.55, 3.35)]
        p.slab("Accent", right(-0.95), foot, 1.9, 0.14, both=True)
        for side, sign in ((right, 1), (left, -1)):
            p.bolt(side(0.95 * sign), y * sign, 4.05, 0, 0.3)
    p.turned("Accent", (0.5, -6.7, 4.05), (1.35, -6.7, 4.05), [(0, 0.5), (0.5, 0.5), (0.55, 0.62), (0.9, 0.62), (1, 0.5)], 12)
    p.hose([(0.3, -12.0, 3.9), (0.5, -13.2, 3.7), (0.7, -14.4, 3.2), (0.8, -15.2, 2.5)], 0.18)

    # Breech with two exhausts.
    p.slab("Primary", cross(-19.8), p.chipped(box(-2.8, -2.9, 2.8, 2.4, 0.9), 1), 2.6, 0.32, both=True)
    breech_cap(p, -22.4, 1.5, 2.05, 6)
    for x in (-2.75, 2.75):
        pipe = [(0, 0.62), (0.1, 0.75), (0.3, 0.75), (0.34, 0.6), (0.85, 0.6), (0.9, 0.72), (1, 0.72), (1, 0.5), (0.8, 0.48), (0.8, 0.1)]
        p.turned("Hardware", (x, -19.6, -1.9), (x, -23.6, -2.3), pipe, 14)

    # The mantlet that the rails come out of.
    mantlet = [(-2.2, -4.3), (2.2, -4.3), (3.5, -3.0), (3.5, 2.6), (2.5, 3.6), (-2.5, 3.6), (-3.5, 2.6), (-3.5, -3.0)]
    p.slab("Primary", cross(4.6), p.chipped(mantlet, 1), 1.7, 0.4, both=True)

    # Two very long, thin rails. Each has a spar behind it on short posts, so they stay thin and still look stiff.
    for s in (1, -1):
        rail = [(1.2, 1.2), (23.0, 1.2), (24, 1.45), (24, 1.85), (22.8, 2.45), (1.2, 2.45)]
        p.slab("Secondary", right(-1.25), flip(rail, s), 2.5, 0.18, both=True)
        p.slab("Hardware", right(-0.65), flip([(5, 1.12), (23.1, 1.12), (23.1, 1.5), (5, 1.5)], s), 1.3, 0.06, both=True)
        p.turned("Hardware", (0, 4.4, 3.1 * s), (0, 17.4, 3.1 * s), [(0, 0.3), (0.03, 0.42), (0.08, 0.42), (0.1, 0.3), (0.9, 0.3), (0.92, 0.42), (0.97, 0.42), (1, 0.3)], 12)
        for y in (7.4, 13.2):
            post = [(y - 0.7, 2.3), (y + 0.7, 2.3), (y + 0.4, 3.2), (y + 0.2, 3.55), (y - 0.2, 3.55), (y - 0.4, 3.2)]
            p.slab("Primary", right(-0.5), flip(post, s), 1.0, 0.12, both=True)
        for y in (10.3, 16.9, 21.0):
            clamp(p, s, y, 1.25, 1.2, 2.5, 0.6)
        shoe = [(21.9, 1.6), (23.4, 1.6), (23.8, 2.0), (23.0, 2.9), (21.9, 2.9)]
        for x in (-1.65, 1.2):
            p.slab("Primary", right(x), flip(shoe, s), 0.45, 0.1, both=True)
        p.vent(out(s)(2.4 * s, 19.0), 1.8, 2.2, 4)
        for x in (-2.1, 2.1):
            p.piston((x, 4.4, 1.9 * s), (x, 9.9, 1.9 * s), 0.46)
    return p
