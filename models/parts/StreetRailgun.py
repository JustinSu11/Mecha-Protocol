"""Lamp Post: the Street railgun. Two cast street lamp posts are the rails, and four lanterns hang on each side as the row of
capacitors."""

import math

from mathutils import Vector

from kit.blend import core, scars, shells, side_mount, slots
from kit.kit import Part, box
from kit.weapon import SIDES, right, top

GRADE = "Street"
MUZZLE = (0, 22.5, 0)
#         cast iron painted copper brown, sign blue, cream glass, black, bolts
COLORS = ("#9a5f41", "#28558f", "#cfc3a0", "#1c1c1d", "#7d7f80")

POST = [(0, 1.75), (0.05, 1.75), (0.07, 1.3), (0.12, 1.3), (0.14, 1.65), (0.2, 1.65), (0.23, 1.12), (0.27, 1.12), (0.28, 1.4), (0.31, 1.4), (0.32, 1.05)]
POST += [(0.62, 0.98), (0.63, 1.35), (0.67, 1.35), (0.68, 0.98), (0.84, 0.94), (0.86, 1.3), (0.9, 1.5), (0.94, 1.3), (0.96, 0.9), (1, 0.55)]


def lantern(p, x, y):
    """A six-sided lantern under its little roof."""
    c = Vector((x, y, 0))
    up = lambda z: c + Vector((0, 0, z))
    p.turned("Accent", up(-2.0), up(1.6), [(0, 0.85), (1, 1.1)], 6)
    p.turned("Primary", up(1.5), up(3.3), [(0, 1.42), (0.14, 1.42), (0.5, 0.75), (0.62, 0.75), (0.66, 0.4), (1, 0.3)], 6)
    p.turned("Primary", up(-3.1), up(-1.9), [(0, 0.3), (0.35, 0.45), (0.45, 0.95), (1, 1.1)], 6)
    for i in range(6):
        d = Vector((math.cos(math.tau * i / 6), math.sin(math.tau * i / 6), 0))
        p.turned("Primary", up(-2.0) + d * 0.88, up(1.6) + d * 1.14, [(0, 0.13), (1, 0.13)], 6)


def build():
    p = Part("StreetRailgun", (10, 48, 10), seed=228)
    with p.group("Black core"):
        core(p, -21.4, 6.4, 1.95, strip="Accent")
    with p.group("Upper and lower shell"):
        shells(p, [(-4.6, 2.2, 3.4), (-4.2, 2.2, 3.8), (4.4, 2.2, 3.8), (5.4, 2.1, 3.2)])
        slots(p, 3.78, (-1.4, 0.0, 1.4), 1.0)
        scars(p, top(3.8), 0.9, 3.4, 5, "Detail")
    with p.group("Shared weapon mount"):
        side_mount(p, "Hardware", side=5.0, inner=2.35)
    with p.group("Two lamp posts"):
        for s in (1, -1):
            z = 2.95 * s
            p.turned("Primary", (0, 4.6, z), (0, 24, z), POST, 16)
            for y0, y1 in ((11.2, 16.4), (17.9, 20.6)):
                for i in range(8):
                    a = math.tau * i / 8
                    d = Vector((math.cos(a), 0, math.sin(a))) * 0.98
                    p.turned("Primary", Vector((0, y0, z)) + d, Vector((0, y1, z)) + d, [(0, 0.06), (0.06, 0.17), (0.94, 0.15), (1, 0.05)], 6)
            p.slab("Hardware", right(-0.5), [(5.5, 1.35 * s), (22, 1.35 * s), (22, 2.2 * s), (5.5, 2.2 * s)][:: s], 1.0, 0.1, both=True)
    with p.group("Street sign"):
        sign = [(6.6, -0.9), (12.4, -0.9), (13.5, 0.0), (12.4, 0.9), (6.6, 0.9)]
        for side, sg in SIDES:
            flat = [(a * sg, b + 2.95) for a, b in sign][:: sg]
            p.slab("Secondary", side(1.2 * sg), flat, 0.7, 0.12)
            p.band("Accent", side(1.2 * sg), flat, 0.18, 0.4, 0.7, 0.1)
            for y in (7.6, 11.6):
                p.bolt(side(1.9 * sg), y * sg, 2.95, 0, 0.24)
    with p.group("Eight lanterns"):
        for x in (-3.4, 3.4):
            for i in range(4):
                lantern(p, x, -7.4 - 3.5 * i)
    with p.group("Bracket arms"):
        for x in (-3.4, 3.4):
            p.horn("Primary", [(x * 0.3, -3.9, 3.7), (x, -5.4, 4.2), (x, -12, 4.2), (x, -19.6, 4.2), (x * 0.8, -21.6, 3.4)], [0.42], 10)
            for i in range(4):
                y = -7.4 - 3.5 * i
                p.turned("Primary", (x, y, 3.1), (x, y, 4.5), [(0, 0.34), (0.5, 0.34), (0.55, 0.62), (0.9, 0.62), (1, 0.4)], 12)
                p.turned("Primary", (x * 0.4, y, -2.75), (x, y, -2.75), [(0, 0.3), (1, 0.3)], 8)
        p.slab("Primary", top(1.8, -12.6), box(-1.3, -8.2, 1.3, 8.2, 0.4), 2.5, 0.3)
        slots(p, 4.3, (-8.0, -9.4, -15.8, -17.2), 0.8, under=False)
        scars(p, top(4.3, -12.6), 0.8, 2.0, 4, "Hardware")
    with p.group("Post base"):
        p.turned("Primary", (0, -20.6, 0), (0, -24, 0), [(0, 3.2), (0.1, 3.9), (0.35, 3.9), (0.42, 3.4), (0.62, 3.4), (0.66, 4.6), (0.92, 4.6), (0.96, 4.4), (0.96, 3.2), (0.85, 3.1)], 8)
        p.turned("Hardware", (0, -23.4, 0), (0, -23.95, 0), [(0, 3.0), (1, 3.0)], 8)
        p.turned("Accent", (0, -23.4, 0), (0, -24, 0), [(0, 1.5), (0.7, 1.5), (1, 1.2)], 8)
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            p.turned("Detail", (math.cos(a) * 3.7, -23.5, math.sin(a) * 3.7), (math.cos(a) * 3.7, -22.0, math.sin(a) * 3.7), [(0, 0.45), (0.5, 0.45), (0.5, 0.25), (1, 0.25)], 6)
    return p
