"""Rockslide: the Colossus scattergun. The bucket of a giant dragline excavator is the flared mouth, with teeth on its lip, and the
winch that hauls it is the breech."""

import math

from mathutils import Vector

from kit.blend import FLAT, core, scars, scars_on, shells, side_mount, slots, turn
from kit.kit import Part
from kit.scattergun import bores
from kit.weapon import top, tube

GRADE = "Colossus"
MUZZLE = (0, 10.4, 0)
GLOW = "#ffd23f"
#         worn machine yellow, ground steel, dark rust, black, wire rope
COLORS = ("#a87a26", "#8d8f8d", "#54301f", "#1a1a1b", "#6f6a60")


def build():
    p = Part("ColossusScattergun", (12, 24, 10), seed=151)
    with p.group("Black core with the light strip"):
        core(p, -8.6, 4.0)
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)])
        slots(p, 4.28, (-2.9, -1.6))
        for i in range(3):
            stripe = [(-1.5 + i, -0.4), (-1.0 + i, -0.4), (-0.4 + i, 1.4), (-0.9 + i, 1.4)]
            p.slab("Hardware", top(4.28), stripe, 0.1, 0.03)
        scars(p, top(4.31), 1.3, 2.8, 7)
    with p.group("Shared weapon mount"):
        side_mount(p)
    with p.group("Excavator bucket"):
        steps = [(2.9, 3.0, 2.8, 0.6), (3.6, 3.7, 3.3, 0.8), (9.6, 5.1, 3.9, 0.7), (10.4, 5.2, 3.95, 0.7), (10.4, 4.65, 3.4, 0.5), (7.4, 4.0, 3.0, 0.5)]
        tube(p, "Primary", steps)
        for k, y in enumerate((4.7, 7.0)):
            w, h = 3.7 + (y - 3.6) * 0.233, 3.3 + (y - 3.6) * 0.1
            tube(p, "Accent", [(y - 0.35, w - 0.15, h - 0.1, 0.8), (y - 0.3, w + 0.2, h + 0.28, 0.8), (y + 0.3, w + 0.34, h + 0.34, 0.8), (y + 0.35, w - 0.05, h, 0.8)])
        # The arch over the mouth.
        arch = [(-5.0, 9.2, -1.6), (-5.3, 9.2, 2.6), (-3.9, 9.2, 4.4), (0, 9.2, 4.62), (3.9, 9.2, 4.4), (5.3, 9.2, 2.6), (5.0, 9.2, -1.6)]
        p.bent("Primary", [Vector(q) for q in arch], [1.5] * 7, 0.55, (0, 1, 0), 0.12)
        for s in (-1, 1):
            p.turned("Hardware", (s * 4.9, 9.2, -1.6), (s * 5.85, 9.2, -1.6), [(0, 1.0), (0.7, 1.0), (1, 0.75)], 16)
        scars_on(p, lambda z, y: Vector((3.7 + (y - 3.6) * 0.2333, y, z)), (-2.4, 2.4), (5.4, 8.2), 9)
        scars_on(p, lambda x, y: Vector((x, y, 3.3 + (y - 3.6) * 0.1)), (-3.0, 3.0), (5.4, 8.2), 8)
    with p.group("Teeth on the lip"):
        p.loft("Secondary", FLAT, [[(x, a, b) for a, b in [(9.6, -4.5), (10.9, -4.3), (10.9, -3.55), (9.6, -3.4)]] for x in (-4.9, 4.9)])
        for i in range(5):
            x = -4.0 + 2.0 * i
            long = 11.1 if i == 3 else 12.0
            shoe = [(9.9, -4.75), (10.9, -4.75), (long, -3.75), (long, -3.55), (10.6, -3.15), (9.9, -3.2)]
            p.loft("Secondary", FLAT, [[(x - 0.62, a, b) for a, b in shoe], [(x + 0.62, a, b) for a, b in shoe]])
            p.turned("Hardware", (x, 10.4, -3.3), (x, 10.4, -2.95), [(0, 0.28), (1, 0.24)], 6)
    with p.group("Eight bores"):
        bores(p, 7.9, 3.7, 2.6, channel="Hardware")
    with p.group("Winch with wire rope"):
        c = Vector((0, -8.4, 0))
        p.turned("Hardware", c - Vector((3.4, 0, 0)), c + Vector((3.4, 0, 0)), [(0, 2.4), (1, 2.4)], 28)
        for k in range(8):
            x = -2.8 + 0.8 * k
            p.turned("Detail", c + Vector((x - 0.4, 0, 0)), c + Vector((x + 0.4, 0, 0)), [(0, 2.65), (0.25, 2.95), (0.75, 2.95), (1, 2.65)], 24)
        for s in (-1, 1):
            a, b = c + Vector((s * 3.2, 0, 0)), c + Vector((s * 4.0, 0, 0))
            p.turned("Primary", a, b, [(0, 3.45), (0.25, 3.58), (0.8, 3.58), (1, 3.4)], 32)
            p.turned("Glow", b - Vector((s * 0.2, 0, 0)), b + Vector((s * 0.12, 0, 0)), [(0, 1.75), (1, 1.75)], 24)
            for i in range(5):
                d = Vector((0, math.cos(turn(i, 5)), math.sin(turn(i, 5))))
                p.bent("Accent", [b + d * t for t in (0.7, 1.6, 2.7)], [1.1, 0.9, 1.1], 0.6, Vector((1, 0, 0)).cross(d), 0.08)
            p.turned("Hardware", b, b + Vector((s * 0.9, 0, 0)), [(0, 1.05), (0.6, 1.05), (1, 0.75)], 12)
            p.loft("Hardware", FLAT, [[(x, q, z) for q, z in [(-8.8, -3.9), (-4.6, -3.9), (-4.6, -1.0), (-8.4, -2.6)]] for x in sorted((s * 1.8, s * 3.0))])
    return p
