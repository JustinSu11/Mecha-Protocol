"""Lazarus: the Forbidden repair beam. A coil wrapped in strips of linen, bone hands that climb out of the trumpet and a tomb with its stone moved away."""

import math

from mathutils import Matrix, Vector

from kit.kit import Part, box
from kit.mender import base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, collar, cross, top

GRADE = "Forbidden"
GLOW = "#a89c7c"


def build():
    p = Part("ForbiddenRepairBeam", (8, 20, 8), seed=1112)
    base(p, "Surge", PLATE, [(-3.95, -2.6), (-2.8, -3.5), (-0.6, -3.95), (2.2, -3.9), (3.95, -2.0), (3.95, 1.4), (2.2, 3.95), (-2.4, 3.95), (-3.95, 2.0)], (2, 2))
    # The linen: bands that lie across each other around the coil, with light in their seams, and two loose ends.
    for y, tilt, turn, wide in ((4.35, 0.1, 0.3, 0.75), (5.15, -0.13, 1.4, 0.65), (5.8, 0.15, 2.6, 0.7), (6.35, -0.08, 0.9, 0.5)):
        with p.placed(Matrix.Translation((0, y, 0)) @ Matrix.Rotation(turn, 4, "Y") @ Matrix.Rotation(tilt, 4, "X")):
            collar(p, "Accent", -wide / 2, wide / 2, 3.0, 3.0, 0.24, sides=34, chamfer=0.05)
            collar(p, "Glow", -wide / 2 - 0.1, wide / 2 + 0.1, 2.96, 2.96, 0.14, sides=34, chamfer=0.04)
    for s, y in ((1, 6.2), (-1, 4.6)):
        p.horn("Accent", [(s * 2.6, y, -2.0), (s * 2.9, y + 0.5, -3.0), (s * 2.3, y + 0.1, -3.4), (s * 2.6, y - 0.5, -3.8)], [0.36, 0.36, 0.32, 0.12], 6, 0.22, (0, 1, 0))
    # Two hands of bone hold on to the rim from inside.
    for s in (1, -1):
        for k in range(4):
            a = math.pi / 2 - s * (0.85 + k * 0.24)
            c, u = math.cos(a), math.sin(a)
            q = [Vector((c * 2.2, 8.9, u * 2.2)), Vector((c * 2.95, 9.62, u * 2.95)), Vector((c * 3.68, 9.55, u * 3.68)), Vector((c * 3.72, 8.5, u * 3.72))]
            p.horn("Accent", q, [0.3, 0.28, 0.24, 0.06], 8, 0.85)
    # The tomb: slate walls, and a round stone that has rolled off the hole on each side.
    for side, sign in SIDES:
        wall = [(-9.2, -3.2), (-4.4, -3.5), (-4.2, -1.0), (-4.6, 2.6), (-7.0, 3.4), (-9.0, 2.4)]
        place = side(1.45 * sign)
        p.slab("Primary", place, p.chipped(wall if sign > 0 else [(-a, b) for a, b in reversed(wall)], 2, 0.6), 0.9, 0.22)
        hole = [(math.cos(math.tau * i / 18) * 1.6 - 6.1 * sign, math.sin(math.tau * i / 18) * 1.6 + 0.2) for i in range(18)]
        p.band("Accent", place, hole, 0, 0.35, 0.88, 0.3)
        stone = Matrix.Translation((-7.6 * sign, -1.1, 0.95))
        p.slab("Primary", place @ stone, [(math.cos(math.tau * i / 14 + 0.1) * 1.75, math.sin(math.tau * i / 14 + 0.1) * 1.75) for i in range(14)], 0.75, 0.2, both=True)
        p.slab("Accent", place @ stone, box(-0.16, -1.1, 0.16, 1.1, 0.06), 0.85, 0.05)
        p.slab("Accent", place @ stone, box(-0.75, 0.2, 0.75, 0.5, 0.06), 0.86, 0.05)
        for k in range(3):
            p.horn("Accent", [(sign * 2.2, -5.9 + k * 0.5, 0.2), (sign * 2.9, -5.6 + k * 0.5, 0.5), (sign * 3.1, -5.5 + k * 0.5, 1.2 - 0.2 * k)], [0.22, 0.2, 0.05], 8)
    # Broken slabs over the roof and below.
    for k, (y, turn) in enumerate(((-7.3, 0.12), (-4.6, -0.1), (-1.6, 0.06), (1.4, -0.08))):
        at = top(2.75, y) @ Matrix.Rotation(turn, 4, "Z")
        p.slab("Primary", at, p.chipped(box(-1.6, -1.35, 1.6, 1.35, 0.3), 1, 0.4), 0.7 + 0.15 * (k % 2), 0.18)
    p.slab("Primary", bottom(-2.75), p.chipped([(-1.7, -8.2), (1.8, -7.8), (1.6, 1.8), (0.2, 3.2), (-1.6, 2.2)], 2, 0.5), 0.9, 0.2)
    p.slab("Primary", cross(3.6), [(-2.4, -2.9), (1.2, -3.2), (2.6, -1.4), (2.3, 2.2), (0.4, 3.1), (-2.5, 2.0)], 0.9, 0.22, both=True)
    for s in (1, -1):
        p.horn("Accent", [(s * 1.2, 3.0, 2.9), (s * 1.5, 4.6, 3.5), (s * 1.0, 7.2, 3.55), (s * 0.5, 8.6, 3.2)], [0.32, 0.34, 0.26, 0.05], 8)
    return p
