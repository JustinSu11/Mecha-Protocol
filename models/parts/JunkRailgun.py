"""Rebar Rifle: the Junk railgun. The plain style, so nothing but two long rails with a gap between them. They are two
gutters full of rebar that run the whole length, tied together behind the pivot by a truss."""

from kit.kit import Part, bite, box
from kit.railgun import clamp
from kit.weapon import breech_cap, cheeks, cross, flip, left, out, right, top

GRADE = "Junk"


def rebar(p, a, b, r):
    """A ribbed bar with a blunt, cut-off end."""
    long = b[1] - a[1]
    steps, at = [(0, r * 0.8), (0.1 / long, r)], 0.5
    while at < long - 0.9:
        steps += [(at / long, r), ((at + 0.12) / long, r * 1.22), ((at + 0.36) / long, r * 1.22), ((at + 0.48) / long, r)]
        at += 1.15
    p.turned("Hardware", a, b, steps + [(1 - 0.35 / long, r), (1, r * 0.55)], 12)


def build():
    p = Part("JunkRailgun", (10, 48, 10), seed=11)

    # Two gutters, each with two bars of rebar in it. The bars stick out at the muzzle, and no two end at the same place.
    gutter = [(-1.95, 1.2), (1.95, 1.2), (1.95, 3.0), (1.45, 3.0), (1.45, 1.75), (-1.45, 1.75), (-1.45, 3.0), (-1.95, 3.0)]
    for s in (1, -1):
        p.slab("Secondary", cross(22.2), flip(gutter, s), 42.5, 0.12, both=True)
        for x, tip in ((-0.72, 24 if s > 0 else 23.1), (0.72, 23.3 if s > 0 else 24)):
            rebar(p, (x, 3.0, 2.42 * s), (x, tip, 2.42 * s), 0.55)
            rebar(p, (x, -15.5, 2.42 * s), (x, -4.0, 2.42 * s), 0.55)
        for y in (16.0, 20.4):
            clamp(p, s, y + 0.5 * s, 1.95, 1.2, 2.95, 0.7)
        # Scrap plates over the bars. The two rails don't match.
        y0, y1 = (6.6, 13.6) if s > 0 else (8.4, 13.2)
        plate = [(-2.3, y0), (2.3, y0), (2.3, y1 - 0.9), (1.5, y1), (-2.3, y1)]
        plate = bite(plate, 1, 0.45, 1.8, 0.5) if s > 0 else plate
        p.armor("Primary", out(s)(3.0 * s), plate, 0.8, chips=2)
    p.patch("Hardware", top(3.8, 10.2), 0.2, 0, 2.2, 2.8, 0.14, welded=True)
    for s, y in ((1, 8.2), (-1, 10.4)):
        p.patch("Accent", right(1.95), y, 2.1 * s, 2.3, 1.5, 0.07 * s)

    # The truss that holds the rails apart behind the pivot, where you can look through the gun.
    p.slab("Secondary", right(-2.0), [(-4.6, -3.0), (4.2, -3.0), (5.4, -1.2), (5.4, 1.2), (4.2, 3.0), (-4.6, 3.0)], 4.0, 0.3, both=True)
    for x in (-1.5, 1.5):
        for i in range(3):
            y = -14.2 + i * 3.3
            p.turned("Hardware", (x, y, -1.5), (x, y + 1.65, 1.5), [(0, 0.2), (0.5, 0.27), (1, 0.2)], 12)
            p.turned("Hardware", (x, y + 1.65, 1.5), (x, y + 3.3, -1.5), [(0, 0.2), (0.5, 0.27), (1, 0.2)], 12)
            p.slab("Accent", right(x - 0.3, y + 1.65), [(-0.8, 1.15), (0.8, 1.15), (1.1, 2.1), (-1.1, 2.1)], 0.6, 0.08, both=True)
    # Two return pipes from the old engine to the pivot, with clamped couplings.
    for z, y in ((-0.83, -9.0), (1.03, -10.6)):
        pipe = [(0, 0.5), (0.04, 0.62), (0.1, 0.62), (0.12, 0.42), (0.88, 0.42), (0.9, 0.62), (0.96, 0.62), (1, 0.5)]
        p.turned("Hardware", (3.07, -15.2, z), (3.07, -3.2, z), pipe, 12)
        p.turned("Accent", (3.07, y - 0.6, z), (3.07, y + 0.6, z), [(0, 0.5), (0.1, 0.68), (0.4, 0.68), (0.5, 0.56), (0.6, 0.68), (0.9, 0.68), (1, 0.5)], 12)

    # The pivot between two plates from different machines.
    cheeks(
        p,
        bite([(-5.6, -3.4), (-4.2, -4.6), (4.6, -4.6), (4.6, 4.2), (-4.4, 4.6), (-5.6, 3.6)], 2, 0.5, 1.8, 0.5),
        [(-4.2, -4.4), (4.0, -4.4), (5.6, -2.8), (5.6, 3.2), (4.4, 4.4), (-3.2, 4.4), (-4.2, 3.2)],
    )
    p.patch("Secondary", left(-3.02), -4.4, 2.4, 2.0, 2.6, -0.12)
    for y, z in ((-3.4, 3.1), (-3.4, -3.5), (4.6, 2.9), (4.6, -2.9)):
        p.bolt(right(3.02), y, z, 0, 0.3)
    for s in (1, -1):
        lid = [(-2.9, -4.4), (2.9, -4.4), (2.9, 3.6), (2.0, 4.6), (-2.0, 4.6), (-2.9, 3.6)]
        p.armor("Primary", out(s)(3.0 * s), lid, 1.05, layer="Primary", chips=2)
        p.slab("Hardware", cross(6.0, 0, 2.0 * s), box(-2.5, -0.9, 2.5, 1.3, 0.35), 1.1, 0.16, both=True)

    # An old engine block as the breech: cylinder heads on the right, cooling fins on top and plates all around.
    block = [(-3.0, -4.1), (2.4, -4.1), (3.2, -3.2), (3.2, 3.2), (2.4, 4.1), (-3.0, 4.1), (-3.8, 3.2), (-3.8, -3.2)]
    p.slab("Primary", cross(-14.8), p.chipped(block, 2), 8.0, 0.3, both=True)
    for i in range(3):
        y = -16.4 + i * -2.35
        head = [(0, 1.0), (0.2, 1.0), (0.22, 0.85), (0.4, 0.85), (0.42, 1.0), (0.6, 1.0), (0.62, 0.85), (0.78, 0.85), (0.8, 0.95), (1, 0.75)]
        for z in (-1.7, 1.7):
            p.turned("Hardware", (3.1, y, z), (4.55, y, z), head, 16)
            p.bolt(right(4.55, y, z), 0, 0, 0, 0.3)
        p.hose([(4.2, y, 0.8), (4.65, y, 0.4), (4.65, y, -0.4), (4.2, y, -0.8)], 0.15)
    p.slab("Accent", right(3.15), p.chipped(box(-22.4, -0.5, -15.2, 0.5, 0.2), 1), 0.5, 0.12)
    p.fins("Hardware", top(4.05, -18.8), 4.4, 0.85, 5.6, 8)
    p.patch("Secondary", left(-3.8), 18.2, 0.9, 3.8, 3.4, 0.08)
    p.patch("Hardware", left(-3.8), 20.4, -1.9, 2.6, 1.9, -0.1, welded=True)
    p.vent(left(-3.8, -17.0, -1.9), 2.6, 1.9, 4)
    breech_cap(p, -22.8, 1.9, 2.7, 6)
    p.hose([(-3.6, -16, 3.2), (-4.2, -12.5, 2.2), (-3.4, -9, 1.0), (-2.6, -5.0, 1.9)], 0.24)
    p.hose([(-3.6, -17.5, -3.2), (-4.1, -13, -2.6), (-3.2, -8.5, -1.6), (-2.6, -5.2, -2.3)], 0.24)
    return p
