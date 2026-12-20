"""What the railguns share. Every gap between two rails stays at least 2.2 studs high, also between the clamps."""

from kit.kit import box
from kit.weapon import SIDES, breech_cap, cheeks, cross, flip, out, right

# Half the width of a rail of each style, and its outline from the side as (y, z). A lower rail is the same, upside down.
RAILS = {
    "Railgun": (1.6, [(1, 1.25), (23, 1.25), (24, 1.6), (24, 2.3), (22.6, 3.0), (1, 3.0)]),
    "Heavy rail": (2.2, [(1, 1.3), (22.6, 1.3), (24, 1.9), (24, 2.9), (22.4, 4.1), (1, 4.1)]),
    "Repeater": (1.7, [(1, 1.3), (22.8, 1.3), (24, 1.7), (24, 2.4), (22.4, 3.2), (1, 3.2)]),
    "Long rail": (1.2, [(1, 1.2), (23.2, 1.2), (24, 1.45), (24, 1.8), (22.8, 2.35), (1, 2.35)]),
}

CYLINDER = [(0, 0.4), (0.04, 0.58), (0.12, 0.58), (0.14, 0.5), (0.8, 0.5), (0.82, 0.64), (0.96, 0.64), (1, 0.45)]
ROD = [(0, 0.28), (0.8, 0.28), (0.82, 0.46), (0.97, 0.46), (1, 0.3)]
CELL = [(0, 1.3), (0.03, 1.7), (0.14, 1.7), (0.16, 1.4), (0.22, 1.4), (0.24, 1.8), (0.42, 1.8), (0.44, 1.25)]
CELL += [(1 - t, r) for t, r in reversed(CELL)]
SCOPE = [(0, 0.6), (0.02, 0.8), (0.14, 0.8), (0.17, 0.58), (0.3, 0.58), (0.31, 0.7), (0.4, 0.7), (0.41, 0.56)]
SCOPE += [(0.66, 0.56), (0.68, 0.68), (0.74, 0.68), (0.78, 0.86), (0.97, 0.86), (1, 0.8), (1, 0.68), (0.96, 0.66), (0.96, 0.08)]


def base(p, style, left_plate, right_plate, chips=(1, 1)):
    """The frame with both rails, and the machinery that shows the style. The guns of one style share these two meshes, so add
    nothing else to Secondary and Hardware."""
    p.shared = {"Secondary", "Hardware"}
    half, rail = RAILS[style]
    frame = [(-21.6, -1.6), (-20, -2.2), (5.2, -2.2), (5.2, 2.2), (-20, 2.2), (-21.6, 1.6)]
    p.slab("Secondary", right(-2.0), frame, 4.0, 0.3, both=True)
    cheeks(p, left_plate, right_plate, chips)
    breech_cap(p, -21.4, 1.9, 2.5)
    for s in (1, -1):
        p.slab("Secondary", right(-half), flip(rail, s), 2 * half, 0.2, both=True)
        p.slab("Hardware", right(-half * 0.5), flip([(5, 1.12), (22.8, 1.12), (22.8, 1.5), (5, 1.5)], s), half, 0.06, both=True)
        for x in (-1, 1):
            at = x * (half + 0.55)
            p.turned("Hardware", (at, 4.2, 2.1 * s), (at, 11.0, 2.1 * s), CYLINDER, 16)
            p.turned("Hardware", (at, 10.9, 2.1 * s), (at, 13.6, 2.1 * s), ROD, 12)
    if style == "Heavy rail":
        for x in (-2.55, 2.55):
            for y in (-18.2, -14.4, -10.6):
                p.turned("Hardware", (x, y, -4.2), (x, y, 4.2), CELL, 24)
    elif style == "Repeater":
        for x in (-3.2, 3.2):
            for i in range(5):
                y = -18.8 + i * 3.0
                p.turned("Hardware", (x, y, -3.1), (x, y, 3.1), [(t, r * 0.74) for t, r in CELL], 20)
    elif style == "Long rail":
        p.turned("Hardware", (0, -13.6, 4.05), (0, -1.4, 4.05), SCOPE, 20)
        for y in (-10.6, -4.6):
            foot = [(y - 1.1, 2.1), (y + 1.1, 2.1), (y + 0.5, 3.3), (y + 0.5, 4.6)]
            foot += [(y + 0.25, 4.9), (y - 0.25, 4.9), (y - 0.5, 4.6), (y - 0.5, 3.3)]
            p.slab("Hardware", right(-0.95), foot, 1.9, 0.14, both=True)


def mantlet(p, outline, y=6.2, depth=2.0, chips=0):
    """The collar that the rails come out of."""
    p.slab("Primary", cross(y), p.chipped(outline, chips), depth, 0.35, both=True)


def shoe(p, s, half, points, thick=0.5, channel="Primary"):
    """A plate on both sides of a rail, such as the one at its muzzle."""
    for x in (-half - thick + 0.05, half - 0.05):
        p.slab(channel, right(x), flip(points, s), thick, 0.12, both=True)


def clamp(p, s, y, half, low, high, long=0.8, channel="Accent"):
    """Two jaws beside one rail and a bridge over its back. It never reaches the other rail."""
    for side, sign in SIDES:
        f, place = y * sign, side((half - 0.05) * sign)
        jaw = [(f - long, low), (f + long, low), (f + long, high + 0.1), (f + long * 0.55, high + 0.7)]
        jaw += [(f - long * 0.55, high + 0.7), (f - long, high + 0.1)]
        p.slab(channel, place, flip(jaw, s), 0.9, 0.16)
        p.bolt(place, f, (low + high) / 2 * s, 0.9, 0.3)
    p.slab(channel, out(s)((high - 0.1) * s, y), box(-half - 0.1, -long * 0.75, half + 0.1, long * 0.75, 0.2), 0.85, 0.16)
