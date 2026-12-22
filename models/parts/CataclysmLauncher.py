"""Firebloom: the Cataclysm splash launcher. A burnt log, charred into blocks, that burst open like a flower with the fire still in it."""

import math

from mathutils import Vector

from kit.blend import spot
from kit.kit import Part, box
from kit.launcher import barrel, base, shell
from kit.weapon import around, top

GRADE = "Cataclysm"
MUZZLE = (0, 14, 0)
GLOW = "#ff5a1c"
#         char, gray ash, raw split wood, black, pale ash
COLORS = ("#35312f", "#77716b", "#8a5a34", "#141314", "#aaa49b")


def bark(p, y0, y1, rows, count, at, skip=0.0, deep=0.9):
    """Char that cracked into blocks. `at` gives the radius at a y. The fire shows in the cracks."""
    for j in range(rows):
        a0 = y0 + (y1 - y0) * j / rows
        a1 = y0 + (y1 - y0) * (j + 1) / rows
        for i in range(count):
            if p.random.random() < skip:
                continue
            mid = math.tau * (i + 0.5 * (j % 2)) / count + p.random.uniform(-0.02, 0.02)
            y = (a0 + a1) / 2
            r = at(y) - deep
            wide = math.tau * at(y) / count * 0.5 - 0.1
            half = (a1 - a0) / 2 - 0.09
            block = [(-half, -wide * p.random.uniform(0.8, 1)), (half, -wide * p.random.uniform(0.8, 1)), (half, wide * p.random.uniform(0.8, 1)), (-half, wide * p.random.uniform(0.8, 1))]
            channel = "Secondary" if p.random.random() < 0.16 else "Primary"
            p.slab(channel, around(mid, r, y), block, deep + p.random.uniform(-0.18, 0.1), 0.2)


def build():
    p = Part("CataclysmLauncher", (14, 28, 14), seed=417)
    base(p, "Primary", scratch="Detail")
    with p.group("Upper and lower shell"):
        for y in (0.0, 1.5, 3.0):
            for x in (-1.1, 1.1):
                p.slab("Secondary", top(5.68), box(x - 0.9 + p.random.uniform(0, 0.2), y - 0.6, x + 0.9, y + 0.6, 0.15), 0.25 + p.random.uniform(0, 0.15), 0.1)
    with p.group("Burning log"):
        p.turned("Glow", (0, 4.6, 0), (0, 9.4, 0), [(0, 4.3), (1, 3.9)], 32)
        bark(p, 4.5, 9.3, 3, 14, lambda y: 5.0 - (y - 4.5) * 0.09)
    with p.group("Seven split petals"):
        for k in range(7):
            a = math.tau * (k + 0.25) / 7 + p.random.uniform(-0.05, 0.05)
            long = p.random.uniform(-0.7, 0.0)
            t = (-math.sin(a), 0, math.cos(a))
            line = [(8.8, 4.35), (10.2, 4.75), (11.7, 5.6), (12.9 + long * 0.6, 6.45), (13.95 + long, 7.2)]
            p.bent("Accent", [spot(a, r - 0.45, y) for y, r in line], [3.4, 4.0, 4.5, 3.3, 0.7], 0.5, t, 0.15)
            for i in range(3):
                (y, r), (y2, r2) = line[i], line[i + 1]
                for d in (-1, 1):
                    w = (1.7, 2.0, 1.75)[i]
                    c = [spot(a, r + (r2 - r) * q, y + (y2 - y) * q) + Vector(t) * d * w * 0.53 for q in (0.07, 0.93)]
                    p.bent("Primary" if (i + k + d) % 5 else "Secondary", c, [w * 0.94, w * 0.86], 0.62, t, 0.2)
            p.bent("Glow", [spot(a, r - 0.72, y) for y, r in line[:4]], [0.6, 0.8, 0.6, 0.12], 0.3, t, 0.08)
    with p.group("Barrel in the fire"):
        barrel(p, "Hardware", [(8.6, 3.7), (11.0, 3.7), (11.2, 4.0), (11.8, 4.0), (12.0, 3.8)], 0.5, 9.2)
    with p.group("Loaded round shell"):
        shell(p, "Glow", (0, 9.4, 0), 3.0)
    with p.group("Log stump"):
        p.turned("Glow", (0, -5.8, 0), (0, -12.6, 0), [(0, 4.85), (1, 4.85)], 32)
        bark(p, -12.9, -5.9, 4, 14, lambda y: 5.6, 0.06, 0.95)
        p.turned("Accent", (0, -12.2, 0), (0, -13.3, 0), [(0, 4.8), (0.9, 4.75), (1, 4.6)], 36)
        for r in (4.2, 3.2, 2.2, 1.2):
            p.turned("Hardware", (0, -13.2, 0), (0, -13.42, 0), [(0, r), (1, r), (1, r - 0.28), (0, r - 0.28)], 36)
        for a, r in ((0.8, 4.4), (2.9, 4.6), (4.6, 4.3)):
            p.bent("Glow", [spot(a, 0.4, -13.4), spot(a + 0.08, r * 0.55, -13.42), spot(a, r, -13.4)], [0.16, 0.45, 0.6], 0.2, (-math.sin(a), 0, math.cos(a)), 0.05)
    with p.group("Broken branches"):
        for path, r in (([(2.4, -8.4, 4.2), (3.2, -9.0, 5.6), (3.0, -10.6, 6.25)], 0.85), ([(-3.4, -10.4, 3.4), (-4.6, -11.2, 4.8), (-5.4, -11.0, 5.9)], 0.7), ([(4.6, -10.6, -1.4), (5.9, -11.8, -1.6), (6.3, -13.2, -0.9)], 0.75)):
            p.horn("Primary", path, [r * 1.2, r, r * 0.75], 8)
            end, way = Vector(path[-1]), (Vector(path[-1]) - Vector(path[-2])).normalized()
            p.turned("Accent", end - way * 0.1, end + way * 0.18, [(0, r * 0.7), (1, r * 0.5)], 8)
    return p
