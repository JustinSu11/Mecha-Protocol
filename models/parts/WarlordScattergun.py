"""Rabble Rouser: the Warlord scattergun. A great war drum laced with purple rope is the drum magazine under a wide mouth."""

import math

from mathutils import Vector

from kit.blend import core, scars, shells, side_mount, slots, spot, turn
from kit.kit import Part, box
from kit.scattergun import bores
from kit.weapon import collar, top, tube

GRADE = "Warlord"
MUZZLE = (0, 11.6, 3.15)
GLOW = "#c27bff"
#         oxblood lacquer, drum skin, brass, black, purple rope
COLORS = ("#5e221c", "#cfc09a", "#a5803f", "#1a181b", "#5f2f73")


def drum(p, y0, y1, z, r):
    """A barrel-shaped drum with a skin and a row of tacks at both ends, and rope laced from end to end."""
    long = y1 - y0
    fat = lambda t: r * (0.88 + 0.12 * math.sin(math.pi * t))
    p.turned("Primary", (0, y0, z), (0, y1, z), [(t / 8, fat(t / 8)) for t in range(9)], 32)
    for a, b in ((y0 + 0.9, y0 - 0.25), (y1 - 0.9, y1 + 0.25)):
        p.turned("Secondary", (0, a, z), (0, b, z), [(0, r * 0.93), (0.1, r * 0.97), (0.8, r * 0.95), (0.95, r * 0.9), (1, r * 0.8)], 32)
        for i in range(18):
            c = spot(turn(i, 18), r * 0.96, a + (b - a) * 0.35, z)
            p.turned("Hardware", c, c + (c - Vector((0, c.y, z))).normalized() * 0.16, [(0, 0.17), (1, 0.1)], 6)
    n = 9
    for i in range(n):
        ends = turn(i, n), turn(i + 0.5, n), turn(i + 1, n)
        for a, b, ya, yb in ((ends[0], ends[1], y0 + 0.9, y1 - 0.9), (ends[1], ends[2], y1 - 0.9, y0 + 0.9)):
            points = [spot(a + (b - a) * k / 4, fat(((ya + (yb - ya) * k / 4) - y0) / long) + 0.1, ya + (yb - ya) * k / 4, z) for k in range(5)]
            p.horn("Detail", points, [0.17] * 3, 6)
    p.turned("Detail", (0, (y0 + y1) / 2 - 0.3, z), (0, (y0 + y1) / 2 + 0.3, z), [(0, r), (0.2, r + 0.2), (0.8, r + 0.2), (1, r)], 32)


def build():
    p = Part("WarlordScattergun", (12, 24, 10), seed=149)
    with p.group("Black core with the light strip"):
        core(p, -10.0, 4.6)
    with p.group("Upper and lower shell"):
        shells(p, [(-9.8, 2.6, 3.4), (-9.2, 3.2, 4.1), (-5.2, 3.2, 4.3), (-4.8, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)])
        slots(p, 4.28, (-2.9, -1.6))
        for y in (-0.2, 1.2):
            p.slab("Detail", top(4.28), box(-1.52, y - 0.35, 1.52, y + 0.35, 0.05), 0.16, 0.05)
        scars(p, top(4.2, -7.2), 1.4, 1.4, 6, "Accent")
    with p.group("Shared weapon mount"):
        side_mount(p, "Accent")
    with p.group("Wide mouth over the drum"):
        tube(p, "Hardware", [(3.0, 3.2, 1.5, 0.7), (3.6, 3.9, 1.7, 0.8), (9.6, 4.2, 1.7, 0.8), (9.6, 3.6, 1.2, 0.6), (8.8, 3.6, 1.2, 0.6)], z=3.15)
        collar(p, "Accent", 9.2, 11.6, 3.95, 1.5, 0.34, 0.8, z=3.15)
        collar(p, "Detail", 6.6, 7.6, 4.05, 1.66, 0.16, 0.8, z=3.15)
        # Two gilded horns that rise from the sides of the mouth.
        for s in (-1, 1):
            p.horn("Accent", [(s * 3.7, 6.0, 2.6), (s * 5.1, 7.6, 2.5), (s * 5.45, 9.4, 3.1), (s * 4.95, 11.4, 4.6)], [0.75, 0.62, 0.42, 0.06], 8)
    with p.group("Eight bores"):
        bores(p, 9.2, 3.5, 1.2, z=3.15, channel="Secondary")
    with p.group("War drum as the magazine"):
        drum(p, 4.3, 11.3, -1.6, 3.12)
    with p.group("Smaller drum at the back"):
        p.turned("Primary", (0, -9.6, 0), (0, -11.4, 0), [(0, 3.3), (0.4, 3.6), (1, 3.3)], 32)
        p.turned("Secondary", (0, -10.9, 0), (0, -11.8, 0), [(0, 3.4), (0.15, 3.5), (0.8, 3.4), (1, 3.0)], 32)
        for i in range(16):
            c = spot(turn(i, 16), 3.4, -11.2)
            p.turned("Hardware", c, c + spot(turn(i, 16), 0.24, 0), [(0, 0.19), (1, 0.11)], 6)
        # Three commas on the skin, turning around each other. They glow when it beats.
        for i in range(3):
            a = turn(i, 3, 0.4)
            points = [spot(a, 1.0, -11.8), spot(a + 0.75, 1.55, -11.8), spot(a + 1.45, 1.95, -11.8)]
            p.bent("Glow", points, [1.1, 0.7, 0.12], 0.24, [spot(a, 1, 0), spot(a + 0.5, 1, 0), spot(a + 1.0, 1, 0)], 0.05)
    return p
