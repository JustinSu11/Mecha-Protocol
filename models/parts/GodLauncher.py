"""Chorus of Suns: the God splash launcher. A rapid one with five golden suns in its cylinder, and organ pipes behind it."""

import math

from kit.kit import Part, box
from kit.launcher import cylinder, fat_tube, pivot, plug, spine
from kit.weapon import bottom, collar, cross, flank, top

GRADE = "God"
GLOW = "#ffc93c"


def build():
    p = Part("GodLauncher", (14, 28, 14), seed=257)
    spine(p, [(-11.0, -4.4), (-5.0, -5.0), (4.4, -5.0), (4.4, 5.0), (-5.0, 5.0), (-6.0, 0.4), (-11.0, 0.4)])
    leaf = [(-6.4, 0.0), (-4.8, -4.2), (-1.4, -6.4), (3.2, -5.6), (6.0, -2.2), (6.0, 2.2), (3.2, 5.6), (-1.4, 6.4), (-4.8, 4.2)]
    pivot(p, [(-a, b) for a, b in reversed(leaf)], leaf, chips=(0, 0))
    arch = [(-3.2, -4.6), (3.2, -4.6), (4.1, -1.6), (3.4, 2.2), (1.2, 4.4), (-1.2, 4.4), (-3.4, 2.2), (-4.1, -1.6)]
    for out, z in ((top, 4.8), (bottom, -4.8)):
        p.armor("Primary", out(z), arch, 1.15, layer="Primary")

    # The cylinder. Its five chambers are open at the front, and a sun with a crown of rays sits in each.
    centers = cylinder(p, 4.8, 9.2, 0, 6.3, 5, 1.6, "Primary")
    for x, z in centers:
        p.ball("Glow", (x, 9.75, z), 1.28, 24)
        for k in range(12):
            a = math.pi * 2 * k / 12
            c, s = math.cos(a), math.sin(a)
            long = 2.15 if k % 2 else 1.8
            p.horn("Accent", [(x + c * 1.3, 9.35, z + s * 1.3), (x + c * 1.6, 9.8, z + s * 1.6), (x + c * long, 10.1, z + s * long)], [0.26, 0.2, 0.03], 6, 0.5)
    collar(p, "Accent", 5.0, 6.0, 5.9, 5.9, 0.6, sides=40)
    # The barrel in the middle of the choir, fluted.
    fat_tube(p, "Primary", 8.8, 14.0, 2.5, 0.55, lip=0.5)
    for y in (10.2, 12.2):
        collar(p, "Accent", y, y + 0.5, 2.5, 2.5, 0.35, sides=32)
    for i in range(12):
        a = math.pi * 2 * i / 12
        c, s = math.cos(a), math.sin(a)
        p.turned("Accent", (c * 2.5, 10.7, s * 2.5), (c * 2.5, 12.2, s * 2.5), [(0, 0.16), (0.5, 0.22), (1, 0.16)], 10)

    # Organ pipes: nine of them, tallest in the middle, each with a mouth.
    p.slab("Primary", cross(-5.6), box(-4.8, -5.2, 4.8, 0.6, 1.4), 5.6, 0.4, both=True)
    for row, y in enumerate((-9.6, -7.2)):
        for i in range(5 - row):
            x = (i - (4 - row) / 2) * 1.95
            high = 6.6 - abs(x) * (0.62 + row * 0.1) - row * 0.7
            pipe = [(0, 0.45), (0.12, 0.85), (0.9, 0.85), (0.93, 0.98), (0.98, 0.98), (1, 0.85), (1, 0.62), (0.75, 0.6), (0.75, 0.02)]
            p.turned("Accent" if (i + row) % 2 == 0 else "Secondary", (x, y, 0.2), (x, y, high), pipe, 20)
            p.slab("Hardware", cross(y - 0.72, x, 1.7), [(-0.42, -0.4), (0.42, -0.4), (0.3, 0.45), (-0.3, 0.45)], 0.22, 0.05)
    for z, w in ((2.7, 5.1), (3.9, 3.9)):
        p.slab("Primary", cross(-8.0, 0, z), box(-w, -0.28, w, 0.28, 0.14), 1.0, 0.1, both=True)
    flank(p, 4.6, [(-11.0, -2.0), (-9.6, -4.4), (-6.4, -4.4), (-6.2, -0.2), (-8.4, 0.4), (-10.4, -0.2)], 0.9, layer="Primary")
    plug(p, -11.1, 2.0, 2.2, 10, -2.4)
    # Two wings that float beside the pipes.
    for x in (-1, 1):
        for k in range(3):
            p.horn("Primary", [(x * 5.6, -8.0 - k * 0.5, 0.9 + k * 1.1), (x * 6.4, -10.2 - k * 0.3, 1.9 + k * 1.35), (x * 6.3, -12.9 + k * 0.5, 3.0 + k * 1.55)], [0.5, 0.75, 0.04], 6, 0.3, (0, 0, 1))
    return p
