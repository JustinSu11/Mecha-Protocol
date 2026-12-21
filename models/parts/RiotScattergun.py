"""Dispersal Order: the Riot scattergun. A fire hydrant and a hose reel: the reel is the drum magazine under the barrel."""

import math

from mathutils import Vector

from kit.blend import FLAT, core, scars, shells, side_mount, slots, spot, turn
from kit.kit import Part, box
from kit.scattergun import bores
from kit.weapon import collar, right, top, tube

GRADE = "Riot"
MUZZLE = (0, 12, 2.7)
GLOW = "#ff3b30"
#         hydrant red, brushed steel, faded yellow, black, canvas hose
COLORS = ("#7e231e", "#8f9596", "#a9853a", "#1b1b1d", "#b5a884")


def build():
    p = Part("RiotScattergun", (12, 24, 10), seed=131)
    with p.group("Black core with the light strip"):
        core(p, -8.0, 4.0)
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)])
        slots(p, 4.28, (-2.6, -1.1))
        p.slab("Accent", top(4.28), box(-1.5, 0.6, 1.5, 2.0, 0.1), 0.16, 0.05)
        scars(p, top(4.31), 1.3, 2.8, 7)
    with p.group("Shared weapon mount"):
        side_mount(p)
    with p.group("Barrel over the reel"):
        tube(p, "Primary", [(3.0, 3.6, 1.8, 0.8), (3.5, 4.0, 2.0, 0.9), (10.8, 4.0, 2.0, 0.9), (10.8, 3.4, 1.5, 0.7), (8.9, 3.3, 1.45, 0.7)], z=2.7)
        collar(p, "Secondary", 10.2, 12, 3.9, 1.9, 0.36, 0.9, z=2.7)
        collar(p, "Accent", 7.6, 8.3, 4.0, 2.0, 0.18, 0.9, z=2.7)
        scars(p, right(4.03, 6.2, 2.7), 1.1, 0.8, 5)
        scars(p, right(4.03, 9.4, 2.7), 0.6, 0.8, 3)
        scars(p, top(4.72, 6.0), 2.4, 1.2, 7)
        for i in range(4):
            for z in (0.85, 4.55):
                p.turned("Hardware", (-2.7 + 1.8 * i, 11.8, z), (-2.7 + 1.8 * i, 12, z), [(0, 0.24), (1, 0.2)], 6)
    with p.group("Eight bores"):
        bores(p, 9.4, 3.3, 1.45, z=2.7, channel="Secondary")
    with p.group("Hose reel as the drum"):
        c = Vector((0, 7.4, -1.95))
        p.turned("Hardware", c - Vector((3.2, 0, 0)), c + Vector((3.2, 0, 0)), [(0, 2.2), (1, 2.2)], 24)
        for k in range(6):
            x = -2.5 + k
            p.turned("Detail", c + Vector((x - 0.5, 0, 0)), c + Vector((x + 0.5, 0, 0)), [(0, 2.0), (0.12, 2.32), (0.35, 2.5), (0.65, 2.5), (0.88, 2.32), (1, 2.0)], 28)
        for s in (-1, 1):
            a, b = c + Vector((s * 3.05, 0, 0)), c + Vector((s * 3.6, 0, 0))
            p.turned("Primary", a, b, [(0, 2.95), (0.3, 3.05), (0.8, 3.05), (1, 2.9)], 32)
            p.turned("Secondary", b, b + Vector((s * 0.7, 0, 0)), [(0, 1.0), (0.6, 1.0), (1, 0.7)], 12)
            for i in range(6):
                d = Vector((0, math.cos(turn(i, 6)), math.sin(turn(i, 6))))
                q = b + d * 2.0
                p.turned("Hardware", q - Vector((s * 0.1, 0, 0)), q + Vector((s * 0.06, 0, 0)), [(0, 0.62), (1, 0.58)], 14)
            p.loft("Secondary", FLAT, [[(x, a1, b1) for a1, b1 in [(3.0, -2.7), (6.8, -2.6), (6.8, -1.3), (3.0, 0.4)]] for x in sorted((s * 3.6, s * 4.1))])
        # The loose end of the hose, with its brass coupling.
        p.horn("Detail", [(1.5, 9.4, -3.4), (1.6, 10.3, -2.9), (1.7, 10.8, -2.5)], [0.5, 0.48, 0.48], 10)
        p.turned("Detail", (1.68, 10.5, -2.7), (1.85, 11.3, -1.95), [(0, 0.62), (0.4, 0.62), (0.45, 0.72), (1, 0.72)], 10)
    with p.group("Hydrant at the back"):
        p.turned("Primary", (0, -4.9, 0), (0, -8.6, 0), [(0, 3.4), (0.05, 3.7), (0.25, 3.7), (0.3, 3.3), (0.92, 3.3), (1, 3.1)], 28)
        p.turned("Accent", (0, -8.5, 0), (0, -9.2, 0), [(0, 3.9), (0.15, 4.05), (0.85, 4.05), (1, 3.9)], 28)
        p.turned("Primary", (0, -9.1, 0), (0, -11.2, 0), [(0, 3.4), (0.35, 3.15), (0.7, 2.3), (1, 1.1)], 28)
        p.turned("Secondary", (0, -11.0, 0), (0, -12, 0), [(0, 0.85), (0.9, 0.8), (1, 0.7)], 5)
        for i in range(8):
            q = spot(turn(i, 8, 0.39), 3.65, -9.1)
            p.turned("Hardware", q, q + Vector((0, -0.35, 0)), [(0, 0.3), (1, 0.26)], 6)
        for s in (-1, 1):
            p.turned("Accent", (s * 3.0, -6.9, 0), (s * 5.4, -6.9, 0), [(0, 1.25), (0.45, 1.25), (0.5, 1.6), (0.9, 1.6), (1, 1.4)], 16)
            p.turned("Secondary", (s * 5.3, -6.9, 0), (s * 5.9, -6.9, 0), [(0, 0.55), (1, 0.5)], 5)
        p.turned("Glow", (0, -6.9, 3.1), (0, -6.9, 4.5), [(0, 0.8), (0.8, 0.8), (1, 0.55)], 14)
        for i in range(4):
            q = Vector((math.cos(turn(i, 4, 0.78)) * 0.9, -6.9 + math.sin(turn(i, 4, 0.78)) * 0.9, 3.1))
            p.turned("Hardware", q, q + Vector((0, 0, 1.5)), [(0, 0.13), (1, 0.13)], 6)
        p.turned("Hardware", (0, -6.9, 4.4), (0, -6.9, 4.75), [(0, 1.05), (0.7, 1.05), (1, 0.85)], 14)
    return p
