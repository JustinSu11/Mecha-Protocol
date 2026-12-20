"""Seven-League Boot: the Colossus blink. A boot of cast blocks around the stack, with straps and buckles, and a print in its top plate."""

import math

from kit.blink import base, wall
from kit.block import FRONT, TOP, on
from kit.kit import Part, box

GRADE = "Colossus"
GLOW = "#2fd6c8"


def build():
    p = Part("ColossusBlink", (14, 14, 14), seed=1208)
    p.rays = 1200
    base(p, "Long jump")
    # The top plate with the print of a sole and a heel in it.
    p.slab("Primary", on(TOP, 5.7), box(-4.9, -4.9, 4.9, 4.9, 1.5), 0.75, 0.25, both=True)
    sole = [(-1.0, -0.6), (1.0, -0.6), (1.5, 1.2), (1.6, 2.6), (1.1, 3.7), (0.2, 4.1), (-0.8, 3.8), (-1.5, 2.6), (-1.4, 1.2)]
    heel = [(-1.05, -3.7), (-0.6, -4.1), (0.6, -4.1), (1.05, -3.7), (1.1, -1.6), (-1.1, -1.6)]
    for shape in (sole, heel):
        p.slab("Glow", on(TOP, 6.35), shape, 0.25, 0.05)
        p.band("Accent", on(TOP, 6.35), shape, -0.4, 0.02, 0, 0.42)
    for y in (-3.2, -2.4, 0.6, 1.6, 2.6):
        p.slab("Primary", on(TOP, 6.4), box(-1.2, y - 0.16, 1.2, y + 0.16, 0.05), 0.36, 0.05)
    # The shaft of the boot: blocks in four corners that get wider to the ground, with deep cracks between them.
    for sx in (1, -1):
        for sy in (1, -1):
            for k, (z0, z1, out) in enumerate(((-4.7, -1.5, 6.7), (-1.3, 1.9, 6.1), (2.1, 5.5, 5.5))):
                a, b, d = 2.1, out, 3.2
                ring = [(a, d + 0.9), (d + 0.9, a), (b, a), (b, b - 1.5), (b - 1.5, b), (a, b)]
                ring = [(sx * x, sy * y) for x, y in ring]
                area = sum(ring[i - 1][0] * q[1] - q[0] * ring[i - 1][1] for i, q in enumerate(ring))
                p.slab("Primary", on(TOP, z0), ring if area > 0 else ring[::-1], z1 - z0 - 0.15 * (k % 2), 0.3, both=True)
    # The toe cap to the front, and straps with buckles above it.
    p.slab("Primary", on(FRONT, 4.4), [(-3.2, -5.9), (3.2, -5.9), (3.2, -3.0), (2.0, -1.7), (-2.0, -1.7), (-3.2, -3.0)], 2.4, 0.5, both=True)
    for s in (1, -1):
        p.slab("Primary", on(FRONT, s * 4.85 - 0.5), box(-2.0, 3.6, 2.0, 5.5, 0.3), 1.0, 0.2, both=True)
    for a, r in ((math.pi / 2, 5.4), (-math.pi / 2, 5.4), (0, 5.4), (math.pi, 5.4)):
        for z in (-0.4, 2.6):
            at = wall(a, r - 0.75, z)
            p.slab("Accent", at, box(-2.9, -0.5, 2.9, 0.5, 0.1), 1.0, 0.15, both=True)
            p.band("Accent", at, box(-0.9, -0.85, 0.9, 0.85, 0.25), 0, 0.35, 0.95, 0.3)
            p.bolt(at, 1.9, 0, 0.98, 0.26)
            p.bolt(at, -1.9, 0, 0.98, 0.26)
    # A heel block at the back with a spur.
    p.slab("Primary", on(FRONT, -6.6), box(-2.4, -5.9, 2.4, -2.2, 0.6), 2.2, 0.4, both=True)
    p.horn("Accent", [(0, -5.0, -0.9), (0, -6.2, -0.3), (0, -6.8, 1.2)], [0.6, 0.5, 0.06], 8)
    return p
