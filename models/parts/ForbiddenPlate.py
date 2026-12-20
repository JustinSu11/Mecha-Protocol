"""Event Horizon: the Forbidden plate. Slate tiles that are pulled out of line around a black disc, inside a tilted ring of orange light."""

import math

from mathutils import Matrix, Vector

from kit.block import FRONT, on
from kit.kit import Part
from kit.panel import bracket

GRADE = "Forbidden"
GLOW = "#ff8a2b"


def build():
    p = Part("ForbiddenPlate", (20, 4, 20), seed=739)
    bracket(p)
    r = p.random

    def bend(x, y):
        """Turns a spot on the plate around the middle. The closer it is, the further it goes."""
        d = max(math.hypot(x, y), 0.1)
        a = math.atan2(y, x) + 3.2 / d
        d = min(d, 13.0)
        x, y = math.cos(a) * d, math.sin(a) * d
        return max(min(x, 9.8), -9.8), max(min(y, 9.8), -9.8)

    # A grid of small tiles, bent toward the disc. The gaps stay open.
    n = 6
    size = 20.8 / n
    for i in range(n):
        for k in range(n):
            x, y = -10.4 + i * size, -10.4 + k * size
            if math.hypot(x + size / 2, y + size / 2) < 4.2:
                continue
            g = 0.17
            tile = [bend(x + a, y + b) for a, b in ((g, g), (size - g, g), (size - g, size - g), (g, size - g))]
            mid = Vector((sum(v[0] for v in tile) / 4, sum(v[1] for v in tile) / 4))
            near = max(0.0, 1 - mid.length / 12)
            p.slab("Primary", on(FRONT, -0.6), tile, 1.35 + near * 0.4 + r.uniform(0, 0.2), 0.14, both=True)
            if (i + k) % 3 == 0 and max(abs(mid.x), abs(mid.y)) < 8.7:
                p.slab("Accent", on(FRONT, 0.5 + near * 0.4) @ Matrix.Translation((*mid, 0)), [(-0.75, -0.75), (0.75, -0.75), (0.75, 0.75), (-0.75, 0.75)], 0.5, 0.15)
    # The disc swallows the light: a dish with nothing in it.
    dish = [(0, 4.6), (0.6, 4.6), (0.85, 4.3), (1, 3.9), (0.8, 3.2), (0.45, 2.2), (0.3, 1.0), (0.28, 0.2)]
    p.turned("Primary", FRONT @ Vector((0, 0, -0.6)), FRONT @ Vector((0, 0, 1.3)), dish, 40)
    # The ring is tilted. Its near side passes in front of the disc and its far side goes into the tiles.
    tilt = FRONT @ Matrix.Translation((0, 0, 1.3)) @ Matrix.Rotation(0.5, 4, "Z") @ Matrix.Rotation(0.07, 4, "X")
    for radius, wide, thin in ((5.4, 0.55, 0.2), (4.5, 0.16, 0.14)):
        rings = []
        for i in range(56):
            a = 2 * math.pi * i / 56
            w = wide * (1 + 0.5 * math.sin(a))
            c, s = math.cos(a), math.sin(a)
            rings.append([((radius + dx * w) * c, (radius + dx * w) * s, dz * thin) for dx, dz in ((1, 0), (0.5, 1), (-0.5, 1), (-1, 0), (-0.5, -1), (0.5, -1))])
        p.loft("Glow", tilt, rings, caps=False)
    # Claws of bone hold the edge of the disc.
    for i in range(5):
        a = 2 * math.pi * i / 5 + 0.2
        c, s = math.cos(a), math.sin(a)
        claw = [(c * 8.6, s * 8.6, 0.9), (c * 7.2, s * 7.2, 1.45), (c * 5.6, s * 5.6, 1.5), (c * 4.1, s * 4.1, 1.2)]
        p.horn("Accent", [FRONT @ Vector(v) for v in claw], [0.4, 0.4, 0.28, 0.05], 8, 0.8)
    return p
