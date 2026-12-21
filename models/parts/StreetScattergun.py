"""Street Sweeper: the Street scattergun. A road sweeping truck: a white and teal nozzle that gets narrower, a water tank, and the
roller brush across the back."""

import math

from mathutils import Vector

from kit.blend import FLAT, core, scars, scars_on, shells, side_mount, slots, turn
from kit.kit import Part, box
from kit.scattergun import bores
from kit.weapon import SIDES, collar, flank_slab, right, top, tube

GRADE = "Street"
MUZZLE = (0, 12, 0)
#         dirty white, teal stripe, amber beacon paint, tar, bristles
COLORS = ("#c4c2b6", "#2c6e6c", "#c98a1e", "#1c1d1f", "#4a4438")


def build():
    p = Part("StreetScattergun", (12, 24, 10), seed=127)
    with p.group("Black core with a teal strip"):
        core(p, -7.4, 4.0, strip="Secondary")
    with p.group("Upper and lower shell"):
        shells(p, [(-5.2, 2.8, 4.0), (-4.6, 2.75, 4.3), (2.4, 2.75, 4.3), (3.4, 2.7, 3.7)])
        slots(p, 4.28, (-2.9, -1.4, 0.1))
        p.slab("Secondary", top(4.28), box(-1.5, 1.0, 1.5, 2.1, 0.1), 0.14, 0.04)
        scars(p, top(4.31), 1.3, 2.8, 7, "Hardware")
    with p.group("Shared weapon mount"):
        side_mount(p, "Hardware")
    with p.group("Nozzle that narrows"):
        tube(p, "Primary", [(3.2, 4.4, 4.0, 1.4), (3.8, 4.7, 4.3, 1.5), (6.4, 4.5, 4.1, 1.4), (9.6, 3.3, 3.0, 1.0), (11.5, 3.1, 2.8, 0.9), (11.5, 2.7, 2.4, 0.8), (8.8, 2.6, 2.3, 0.8)])
        collar(p, "Accent", 10.6, 12, 3.1, 2.8, 0.4, 0.9)
        collar(p, "Secondary", 4.4, 5.5, 4.66, 4.26, 0.16, 1.48)
        scars_on(p, lambda x, y: Vector((x, y, 4.1 - (y - 6.4) * 0.34)), (-2.6, 2.6), (6.8, 9.2), 6, "Hardware")
        scars(p, right(4.71, 4.05), 0.25, 1.8, 4, "Hardware")
        for y in (6.7, 7.6, 8.5):
            w = 4.5 - (y - 6.4) * 0.375
            flank_slab(p, "Hardware", w - 0.32, box(y - 0.26, -1.7, y + 0.26, 1.7, 0.15), 0.4, 0.06)
    with p.group("Eight bores"):
        bores(p, 9.3, 2.6, 2.2, channel="Hardware")
    with p.group("Water tank"):
        rings = []
        for y, w, h in ((-10.6, 2.6, 4.0), (-10.1, 3.4, 4.7), (-6.0, 3.4, 4.7), (-5.4, 2.8, 4.2)):
            rings.append([(-w, y, 1.4), (w, y, 1.4), (w, y, h - 1.1), (w - 1.1, y, h), (1.1 - w, y, h), (-w, y, h - 1.1)])
        p.loft("Primary", FLAT, rings)
        p.turned("Accent", (0, -8.0, 4.4), (0, -8.0, 5.0), [(0, 1.0), (0.6, 1.0), (1, 0.8)], 12)
        scars(p, right(3.4, -8.0, 3.1), 1.5, 0.3, 4, "Hardware")
        for _, s in SIDES:
            x = sorted((s * 3.3, s * 3.5))
            p.loft("Secondary", FLAT, [[(a, y, b) for a, b in box(x[0], 1.9, x[1], 2.7)] for y in (-9.9, -6.2)])
    with p.group("Roller brush on two arms"):
        c = Vector((0, -9.0, -1.9))
        p.turned("Hardware", c - Vector((4.7, 0, 0)), c + Vector((4.7, 0, 0)), [(0, 2.0), (1, 2.0)], 20)
        rows = 16
        for i in range(rows):
            a = turn(i, rows)
            d = Vector((0, math.cos(a), math.sin(a)))
            lean = Vector((0, -math.sin(a), math.cos(a)))
            ends = [c + d * 1.3 + Vector((0, 0, 0)), c + d * 2.1 + lean * 0.1, c + d * 2.85 + lean * 0.5]
            for k in range(4):
                shift = Vector((-3.42 + 2.28 * k, 0, 0))
                p.bent("Accent" if (i + k) % 4 == 0 else "Detail", [e + shift for e in ends], [2.1, 2.1, 1.9], 0.34, (1, 0, 0), 0.08)
        for s in (-1, 1):
            arm = [(-9.9, -2.9), (-8.1, -2.9), (-4.6, -0.9), (-4.6, 1.2), (-6.2, 1.2), (-9.9, -0.9)]
            x = sorted((s * 4.75, s * 5.35))
            p.loft("Primary", FLAT, [[(x[0], a, b) for a, b in arm], [(x[1], a, b) for a, b in arm]])
            p.turned("Hardware", (s * 5.2, -9.0, -1.9), (s * 5.7, -9.0, -1.9), [(0, 0.8), (0.7, 0.8), (1, 0.55)], 6)
            p.loft("Hardware", FLAT, [[(a, y, b) for a, b in box(min(s * 2.4, s * 5.0), -0.7, max(s * 2.4, s * 5.0), 0.9, 0.2)] for y in (-6.1, -4.8)])
    return p
