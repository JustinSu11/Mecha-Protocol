"""Ashfall: the Extinction splash launcher. A fossil trilobite lies along the long tube: a head shield with two lit eyes, lapped body
plates with a spine on each side, and a tail."""

import math

from mathutils import Matrix, Vector

from kit.blend import FLAT, scars
from kit.kit import Part
from kit.launcher import barrel, base, shell
from kit.weapon import SIDES, collar

GRADE = "Extinction"
MUZZLE = (0, 14, -1.2)
GLOW = "#ff8a2a"
#         slate, fossil brown, bone tips, black, ash gray
COLORS = ("#474d55", "#8a6a4a", "#cbb994", "#17181a", "#8e8f8d")


def arch(w, z, thick, sag=0.0, n=9):
    """Three lobes across: a high one in the middle and a flat one on each side."""
    up, low = [], []
    for i in range(n * 2 + 1):
        x = -1 + i / n
        q = abs(x)
        h = 1.0 - 0.55 * (q / 0.4) ** 2 if q < 0.4 else 0.62 - 1.5 * (q - 0.4) ** 1.6
        up.append((x * w, z + h * 2.0 + sag * q))
        low.append((x * w * 0.96, z + h * 2.0 - thick + sag * q))
    return up + low[::-1]


def segment(p, channel, y0, y1, w0, w1, z0, z1, thick=0.7):
    p.loft(channel, FLAT, [[(x, y, z) for x, z in arch(w, z, thick)] for y, w, z in ((y0, w0, z0), ((y0 + y1) / 2, (w0 + w1) / 2 + 0.1, (z0 + z1) / 2 + 0.18), (y1, w1, z1))])


def build():
    p = Part("ExtinctionLauncher", (14, 28, 14), seed=419)
    base(p, high=4.5)
    with p.group("Long tube"):
        steps = [(4.6, 4.2), (5.2, 4.6), (6.0, 4.6), (6.3, 3.9), (12.2, 3.5), (12.5, 4.0), (13.6, 4.0), (14, 3.75)]
        barrel(p, "Primary", steps, 0.8, 9.0, 40, -1.2)
        for y in (7.6, 9.2, 10.8):
            collar(p, "Detail", y, y + 0.4, 3.74 - (y - 7.6) * 0.06, 3.74 - (y - 7.6) * 0.06, 0.26, sides=40, z=-1.2)
    with p.group("Loaded round shell"):
        shell(p, "Accent", (0, 10.8, -1.2), 2.45)
    with p.group("Nine body plates with spines"):
        for i in range(9):
            y = 3.0 - 1.42 * i
            w = 5.4 - 0.0 * i if i < 5 else 5.4 - 0.32 * (i - 4)
            z = 4.62
            segment(p, "Secondary" if i % 2 == 0 else "Primary", y - 1.15, y + 0.55, w, w - 0.25, z + 0.1, z - 0.22)
            for s in (-1, 1):
                x = s * w * 0.95
                p.horn("Accent", [(x * 0.93, y - 0.2, z + 0.5), (x * 1.06, y - 0.9, z - 0.6), (x * 1.12, y - 2.2, z - 1.9)], [0.45, 0.4, 0.06], 8)
    with p.group("Head shield with two eyes"):
        rings = []
        for y, k, z, lift in ((3.0, 1.08, 4.45, 0), (4.4, 1.14, 4.6, 0), (6.0, 1.08, 4.4, 0), (7.6, 0.86, 3.7, 0), (8.8, 0.5, 2.9, 0)):
            rings.append([(x, y, q) for x, q in arch(5.6 * k, z, 0.9 if y < 8 else 0.6)])
        p.loft("Secondary", FLAT, rings)
        for s in (-1, 1):
            p.horn("Secondary", [(s * 5.4, 5.6, 3.4), (s * 6.2, 4.0, 2.7), (s * 6.45, 0.4, 2.9), (s * 6.4, -3.6, 4.4)], [0.75, 0.8, 0.5, 0.08], 8)
            c = Vector((s * 3.3, 5.2, 5.0))
            p.turned("Hardware", c - Vector((0, 0, 0.6)), c + Vector((s * 0.35, 0.3, 0.75)), [(0, 1.45), (0.6, 1.4), (1, 1.05)], 20)
            for row, (n, r, h) in enumerate(((10, 1.28, 0.25), (7, 0.9, 0.68))):
                for k in range(n):
                    a = math.tau * k / n
                    q = c + Vector((math.cos(a) * r + s * 0.2, math.sin(a) * r + 0.2, h))
                    p.turned("Glow", q - Vector((0, 0, 0.2)), q + Vector((0, 0, 0.22)), [(0, 0.3), (0.6, 0.27), (1, 0.12)], 7)
        for i in range(4):
            for j in range(3):
                p.turned("Accent", ((j - 1) * 0.95, 3.7 + i * 0.95, 5.9 - 0.12 * i - 0.25 * abs(j - 1)), ((j - 1) * 0.95, 3.7 + i * 0.95, 6.65 - 0.14 * i - 0.25 * abs(j - 1)), [(0, 0.32), (0.7, 0.28), (1, 0.12)], 7)
    with p.group("Tail"):
        p.loft("Secondary", FLAT, [[(x, y, q) for x, q in arch(w, z, 0.8)] for y, w, z in ((-9.0, 4.3, 4.5), (-11.0, 3.9, 4.3), (-12.8, 2.8, 3.8), (-13.9, 1.2, 3.3))])
        for s in (-1, 1):
            for k in range(3):
                y = -10.0 - 1.2 * k
                p.horn("Accent", [(s * (3.7 - 0.6 * k), y, 4.2), (s * (4.6 - 0.8 * k), y - 0.8, 3.4), (s * (4.8 - 0.9 * k), max(y - 2.0, -13.9), 2.3)], [0.42, 0.35, 0.05], 7)
    with p.group("Slab of slate"):
        rough = [(-3.8, -4.9), (-2.4, -5.8), (0.6, -5.4), (3.0, -5.9), (4.3, -4.4), (4.0, -1.2), (4.6, 1.6), (3.8, 4.0), (-3.6, 4.0), (-4.6, 1.8), (-4.0, -1.0), (-4.5, -3.2)]
        p.loft("Primary", FLAT, [[(x * k, y, z * k) for x, z in rough] for y, k in ((-5.8, 1.0), (-7.0, 1.05), (-9.2, 0.98), (-11.0, 1.03), (-12.6, 0.9))])
        p.turned("Hardware", (0, -12.4, -1.2), (0, -14, -1.2), [(0, 2.9), (0.4, 2.9), (0.5, 2.3), (1, 2.0)], 28)
        p.turned("Glow", (0, -13.6, -1.2), (0, -14, -1.2), [(0, 1.2), (1, 1.1)], 20)
        for side, s in SIDES:
            scars(p, side(s * 4.05) @ Matrix.Translation((s * -9.4, 0.4, 0)), 2.2, 1.6, 6, "Detail")
    return p
