"""Hail Mary: the Salvage scattergun. A cracked church bell on its side is the flared muzzle, and the old timber yoke that it hung
from holds the breech."""

import math

from mathutils import Vector

from kit.blend import FLAT, core, round_face, scars, scars_on, shells, side_mount, slots, spot, turn
from kit.kit import Part, box
from kit.weapon import collar, cross, right, top, tube

GRADE = "Salvage"
MUZZLE = (0, 12, 0)
#         dark bronze, worn bright bronze, weathered timber, black iron, brass
COLORS = ("#6a4a2c", "#b58145", "#54483d", "#1c1a1a", "#8d8f8c")


def build():
    p = Part("SalvageScattergun", (12, 24, 10), seed=113)
    with p.group("Black core with a bare strip"):
        core(p, -10.6, 4.0, strip="Detail")
    with p.group("Upper and lower shell"):
        shells(p, [(-5.0, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)])
        slots(p, 4.28, (-2.6, 1.4))
        p.slab("Accent", top(4.28), box(-1.4, -1.6, 1.4, 0.4, 0.2), 0.3, 0.08)
        scars(p, top(4.31), 1.3, 2.8, 6)
    with p.group("Shared weapon mount"):
        side_mount(p)
    with p.group("Cracked bell"):
        steps = [(2.8, 2.3), (3.3, 3.0), (3.9, 3.2), (6.0, 3.3), (8.2, 3.55), (9.8, 4.0), (11.0, 4.55), (11.6, 4.95), (12, 4.9), (12, 4.5), (10.8, 3.9), (9.4, 3.4), (7.0, 3.0)]
        tube(p, "Primary", [(y, r, r) for y, r in steps], sides=40)
        for y, r, w in ((4.3, 3.22, 0.3), (4.9, 3.24, 0.18), (9.0, 3.78, 0.22)):
            collar(p, "Secondary", y, y + w, r, r, 0.2, sides=40, chamfer=0.06)
        # The crack runs back from the lip on the side that players see, and a second small one starts at the bottom.
        for turn0, line in ((0.35, [(11.8, 0.02), (11.0, 0.1), (10.2, -0.05), (9.0, 0.08), (8.0, -0.04), (6.6, 0.03), (5.6, 0.1)]), (-1.7, [(11.15, 0), (10.9, 0.07), (10.4, 0.0), (9.7, 0.05)])):
            radius = lambda y: next(r0 + (r1 - r0) * (y - y0) / (y1 - y0) for (y0, r0), (y1, r1) in zip(steps[2:8], steps[3:9]) if y <= y1)
            points = [spot(turn0 + d, radius(min(y, 11.9)) + 0.02, y) for y, d in line]
            p.bent("Hardware", points, [0.62 - 0.55 * i / (len(points) - 1) for i in range(len(points))], 0.12, (-math.sin(turn0), 0, math.cos(turn0)), 0.02)
        scars_on(p, round_face(steps[2:8]), (0, math.tau), (5.6, 10.8), 12)
        for y in (6.4, 8.6):
            place = right(3.36 if y < 7 else 3.8, y, 1.25 if y < 7 else 1.4)
            p.turned("Detail", place @ Vector((0, 0, -0.5)), place @ Vector((0, 0, 0.3)), [(0, 0.42), (0.7, 0.42), (1, 0.3)], 6)
    with p.group("Clapper with eight bores"):
        p.turned("Hardware", (0, 6.6, 0), (0, 7.6, 0), [(0, 3.0), (1, 2.95)], 24)
        p.turned("Secondary", (0, 7.4, 0), (0, 10.6, 0), [(0, 0.5), (0.45, 0.6), (0.6, 1.1), (0.78, 1.3), (0.94, 1.0), (1, 0.6)], 20)
        for i in range(8):
            c = spot(turn(i, 8, 0.2), 2.12, 7.5)
            p.turned("Detail", c, c + Vector((0, 1.6, 0)), [(0, 0.62), (0.9, 0.62), (1, 0.54), (1, 0.38), (0.3, 0.36), (0.3, 0.03)], 12)
    with p.group("Timber yoke with iron straps"):
        for z0, z1, w in ((0.35, 4.3, 5.2), (-4.3, -0.35, 4.8)):
            rings = [[(x, a, b) for a, b in box(-10.6, z0, -5.0, z1, 0.35)] for x in (-w, w)]
            p.loft("Accent", FLAT, rings)
            for k in range(3):
                y = -9.6 + 1.5 * k
                for s in (-1, 1):
                    p.loft("Hardware", FLAT, [[(x, a, b) for a, b in box(y, z0 + 0.7 + k * 0.5, y + 0.16, z1 - 0.6)] for x in sorted((s * (w - 0.1), s * (w + 0.03)))])
        for s in (-1, 1):
            x = s * 3.7
            p.loft("Hardware", FLAT, [[(a, y, b) for a, b in box(x - 0.55, -4.5, x + 0.55, 4.5, 0.2)] for y in (-10.85, -5.1)])
            for z in (-3.2, 3.2):
                p.bolt(cross(-10.85, x, z), 0, 0, 0, 0.42, "Detail")
        p.turned("Secondary", (0, -10.2, 0), (0, -12, 0), [(0, 1.9), (0.3, 1.9), (0.4, 1.4), (0.75, 1.4), (1, 0.9)], 20)
    return p
