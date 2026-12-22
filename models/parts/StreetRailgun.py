"""Lamp Post: the Street railgun. Cast iron in park green, with a row of three lanterns under a bracket arm on each side and a
street sign on the rail."""

import math

from mathutils import Vector

from kit.kit import Part
from kit.railgun import cuff, gun
from kit.shell import CHIPS, chips
from kit.weapon import SIDES

GRADE = "Street"
MUZZLE = (0, 22.5, 0)
#         park green, cream glass, sign blue, black, bolts
COLORS = ("#25614d", "#d6c9a2", "#2a5ea0", "#1a1b1c", "#7d7f80")


def lantern(p, x, y):
    """A six-sided lantern under its little roof."""
    c = Vector((x, y, 0))
    up = lambda z: c + Vector((0, 0, z))
    p.turned("Secondary", up(-2.0), up(1.6), [(0, 0.85), (1, 1.1)], 6)
    p.turned("Hardware", up(1.5), up(3.3), [(0, 1.42), (0.14, 1.42), (0.5, 0.75), (0.62, 0.75), (0.66, 0.4), (1, 0.3)], 6)
    p.turned("Hardware", up(-3.1), up(-1.9), [(0, 0.3), (0.35, 0.45), (0.45, 0.95), (1, 1.1)], 6)
    for i in range(6):
        d = Vector((math.cos(math.tau * i / 6), math.sin(math.tau * i / 6), 0))
        p.turned("Hardware", up(-2.0) + d * 0.88, up(1.6) + d * 1.14, [(0, 0.13), (1, 0.13)], 6)


def build():
    p = Part("StreetRailgun", (10, 48, 10), seed=228)
    gun(p, 3, strip="Secondary")
    with p.group("Six lanterns"):
        for x in (-3.5, 3.5):
            for i in range(3):
                lantern(p, x, -6.6 - 4.0 * i)
    with p.group("Bracket arms"):
        for x in (-3.5, 3.5):
            p.horn("Hardware", [(x * 0.5, -3.6, 2.6), (x, -4.8, 3.65), (x, -10.6, 3.75), (x, -16.0, 3.65), (x * 0.75, -17.6, 2.8)], [0.4], 10)
            p.horn("Hardware", [(x, -16.0, 3.65), (x * 1.1, -18.6, 3.3), (x * 1.1, -19.4, 2.1), (x * 1.05, -18.2, 1.7), (x, -17.7, 2.4)], [0.34, 0.3, 0.26, 0.22, 0.16], 8)
            for i in range(3):
                y = -6.6 - 4.0 * i
                p.turned("Hardware", (x * 0.35, y, -2.75), (x, y, -2.75), [(0, 0.3), (1, 0.3)], 8)
                p.turned("Hardware", (x, y, 3.0), (x, y, 3.8), [(0, 0.3), (1, 0.3)], 8)
    with p.group("Street sign"):
        sign = [(7.4, -0.9), (13.6, -0.9), (14.7, 0.0), (13.6, 0.9), (7.4, 0.9)]
        for side, sg in SIDES:
            flat = [(a * sg, b + 2.35) for a, b in sign][:: sg]
            p.slab("Accent", side(1.45 * sg), flat, 0.75, 0.12)
            p.band("Secondary", side(1.45 * sg), flat, 0.16, 0.34, 0.75, 0.1)
            for y in (8.4, 12.8):
                p.bolt(side(2.2 * sg), y * sg, 2.35, 0, 0.24)
    with p.group("Cast rings"):
        for y, s, half, high in ((18.2, 1, 1.45, 3.3), (19.8, 1, 1.28, 2.95), (15.6, -1, 1.4, 3.2), (17.2, -1, 1.35, 3.05)):
            cuff(p, y, s, half, high, wide=0.7, channel="Secondary")
    chips(p, CHIPS[2], 5)
    return p
