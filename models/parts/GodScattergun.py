"""Thunderclap: the God scattergun. A stack of glass insulators from a power line opens into the bell of its mouth. Gold prongs and
a broken ring float around it, held by the current."""

import math

from kit.blend import core, shells, side_mount, slots, spot, tangent, turn
from kit.kit import Part
from kit.scattergun import round_bores
from kit.weapon import collar, top, tube

GRADE = "God"
MUZZLE = (0, 12, 0)
GLOW = "#9fe8ff"
#         pale porcelain, sea-green glass, gold, black, copper
COLORS = ("#d6d0c0", "#5fa79b", "#b48a35", "#1b1d22", "#a4623a")


def glass(p, y, r, hole=0.0):
    """One insulator disc: a skirt that leans forward, with a rolled edge."""
    outside = [(y - 0.75, 1.9), (y - 0.45, r * 0.62), (y - 0.1, r * 0.9), (y + 0.3, r), (y + 0.62, r * 0.985)]
    inside = [(y + 0.62, r * 0.9), (y + 0.25, r * 0.84), (y + 0.1, max(hole, 1.9))]
    tube(p, "Secondary", [(a, b, b) for a, b in outside + inside], sides=36)


def build():
    p = Part("GodScattergun", (12, 24, 10), seed=173)
    with p.group("Black core with the light strip"):
        core(p, -10.2, 4.0)
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)])
        slots(p, 4.28, (-2.6,))
        bolt = [(-0.5, 2.7), (-0.9, 0.7), (-0.1, 0.9), (-0.5, -1.2), (0.95, 1.4), (0.15, 1.2), (0.6, 2.7)]
        p.slab("Accent", top(4.28), bolt, 0.16, 0.03)
    with p.group("Shared weapon mount"):
        side_mount(p, "Accent")
    with p.group("Stack of glass insulators"):
        tube(p, "Glow", [(3.0, 1.95, 1.95), (9.0, 1.95, 1.95)], sides=24)
        for y, r in ((4.2, 3.0), (5.7, 3.35), (7.2, 3.7), (8.7, 4.05)):
            glass(p, y, r)
    with p.group("Porcelain bell"):
        tube(p, "Primary", [(9.0, 2.3, 2.3), (9.5, 3.2, 3.2), (10.4, 3.9, 3.9), (11.4, 4.75, 4.75), (12, 4.8, 4.8), (12, 4.3, 4.3), (10.8, 3.4, 3.4), (10.0, 2.9, 2.9)], sides=40)
        collar(p, "Accent", 11.3, 11.8, 4.7, 4.7, 0.24, sides=40, chamfer=0.08)
    with p.group("Eight bores"):
        round_bores(p, 10.1, 2.95)
    with p.group("Floating gold prongs"):
        for i in range(4):
            a = turn(i, 4, math.pi / 4)
            points = [spot(a, 4.3, 3.7), spot(a, 4.75, 5.4), spot(a, 5.15, 7.6), spot(a, 5.3, 9.4), spot(a, 5.1, 10.9)]
            p.bent("Accent", points, [0.3, 0.95, 1.05, 0.85, 0.1], 0.4, tangent(a), 0.09)
    with p.group("Copper coil at the back"):
        p.turned("Hardware", (0, -4.9, 0), (0, -10.4, 0), [(0, 3.1), (0.1, 3.3), (0.9, 3.3), (1, 3.1)], 32)
        for k in range(7):
            y = -5.7 - 0.62 * k
            p.turned("Detail", (0, y - 0.31, 0), (0, y + 0.31, 0), [(0, 3.35), (0.25, 3.7), (0.75, 3.7), (1, 3.35)], 32)
        p.turned("Primary", (0, -10.2, 0), (0, -11.4, 0), [(0, 3.9), (0.2, 4.1), (0.6, 3.9), (1, 2.6)], 36)
        p.turned("Accent", (0, -11.2, 0), (0, -12, 0), [(0, 1.7), (0.5, 1.6), (0.75, 1.0), (1, 0.4)], 20)
    with p.group("Broken ring that floats"):
        for i in range(3):
            start = turn(i, 3, 0.3)
            points = [spot(start + 1.62 * k / 8, 4.72, -7.9) for k in range(9)]
            p.bent("Accent", points, [0.35, 0.9, 1.1, 1.1, 1.1, 1.1, 1.1, 0.9, 0.35], 0.42, (0, 1, 0), 0.09)
    return p
