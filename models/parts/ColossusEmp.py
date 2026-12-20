"""Thunderstone: the Colossus EMP. The dome lies on a circle of standing stones, and a wedge of flint with one bright vein stands under it."""

import math

from mathutils import Matrix

from kit.block import TOP, on
from kit.blink import wall
from kit.emp import POSTS, base, circle
from kit.kit import Part, box

GRADE = "Colossus"
GLOW = "#8fdcff"


def build():
    p = Part("ColossusEmp", (14, 14, 14), seed=1308)
    p.rays = 600
    base(p, "EMP")
    # The wedge: knapped flakes around a point that stands on the foot.
    levels = ((-4.6, 2.6), (-3.2, 2.9), (-1.2, 2.3), (0.4, 1.4), (1.5, 0.5))
    rings = []
    for k, (z, r) in enumerate(levels):
        rings.append([(math.cos(math.tau * i / 9 + k * 0.25) * r * p.random.uniform(0.85, 1.1), math.sin(math.tau * i / 9 + k * 0.25) * r * 0.75 * p.random.uniform(0.85, 1.1), z) for i in range(9)])
    p.loft("Primary", Matrix.Identity(4), rings)
    for first in (2, 6):
        # The vein follows the edges of the flakes, and forks once.
        vein = [rings[k][first + step] for k, step in enumerate((0, 1, 0, 0, 0))]
        p.horn("Glow", vein, [0.2, 0.3, 0.26, 0.2, 0.08], 6)
        p.horn("Glow", [vein[1], rings[2][first + 1], rings[3][first + 1]], [0.22, 0.18, 0.05], 6)
    # The stones around the posts, each with another lean, and the capstones over them.
    for i, a in enumerate(POSTS):
        at = wall(a, 4.6, -1.6) @ Matrix.Rotation(p.random.uniform(-0.05, 0.05), 4, "Z")
        w = p.random.uniform(1.15, 1.4)
        stone = [(-w, -3.6), (w, -3.6), (w * 1.02, -0.8), (w * 0.85, 2.6), (-w * 0.9, 2.5), (-w, 0.4)]
        p.slab("Primary", at @ Matrix.Translation((0, 0, -0.75)), p.chipped(stone, 1, 0.4), 1.7 + 0.25 * (i % 2), 0.3, both=True)
        p.slab("Accent", at @ Matrix.Translation((0, 0, -0.95)), box(-w - 0.2, 1.1, w + 0.2, 1.65, 0.1), 2.3, 0.15, both=True)
        p.bolt(at @ Matrix.Translation((0, 0, 1.35)), 0, 1.38, 0, 0.24)
        cap = wall(a, 5.1, 1.55)
        p.slab("Primary", cap, [(-2.5, -0.7), (2.5, -0.7), (2.6, 0.1), (2.25, 0.65), (-2.25, 0.65), (-2.6, 0.1)], 1.25, 0.25, both=True)
    # Blocks on the dome in two rows, with cracks between them that show the metal.
    for count, r, z, lean, w, h in ((8, 4.55, 3.3, 0.75, 1.5, 1.0), (6, 2.75, 4.65, 1.1, 1.15, 0.8)):
        for i in range(count):
            a = math.tau * (i + 0.5) / count
            at = wall(a, r, z) @ Matrix.Rotation(-lean, 4, "X")
            p.slab("Primary", at @ Matrix.Translation((0, 0, -0.3)), [(-w, -h), (w, -h), (w * 0.78, h), (-w * 0.78, h)], 0.95 + 0.2 * (i % 2), 0.22, both=True)
    p.band("Accent", on(TOP, 5.1), circle(1.95, 12), 0, 0.5, 0, 0.5)
    return p
