"""Miracle: the God repair beam. Clear water in a round tank that two hands of marble carry, below a halo."""

import math

from mathutils import Vector

from kit.kit import Part, box
from kit.mender import TANK, ball, base
from kit.small import PLATE
from kit.weapon import SIDES, bottom, collar, flank, top

GRADE = "God"
GLOW = "#8fe8ff"


def build():
    p = Part("GodRepairBeam", (8, 20, 8), seed=1111)
    round_plate = [(math.cos(math.tau * (i + 0.5) / 16) * 3.98, math.sin(math.tau * (i + 0.5) / 16) * 3.98) for i in range(16)]
    base(p, "Pulse", PLATE, round_plate, (0, 0))
    # The water fills two thirds of the tank, and a drop rises from it.
    middle, r = TANK
    ball(p, "Glow", r - 0.15, 0.0, 0.66)
    ball(p, "Primary", r, 0.86, 1.0)
    p.turned("Glow", (0, middle, 0.7), (0, middle, 1.95), [(0, 0.6), (0.2, 0.16), (0.35, 0.14), (0.55, 0.34), (0.7, 0.32), (0.88, 0.14), (1, 0.03)], 14)
    # The hands: a palm behind the tank, with four fingers and a thumb around it.
    for s in (1, -1):
        p.horn("Primary", [(s * 1.6, 2.6, -2.6), (s * 2.2, 4.0, -2.5), (s * 2.35, 5.8, -2.4), (s * 2.2, 7.4, -2.3)], [0.8, 0.9, 0.85, 0.5], 8, 0.6, (0, 0, 1))
        for k in range(4):
            y, long = 4.5 + k * 0.95, (1.0, 1.15, 1.1, 0.9)[k]
            low = Vector((s * (2.2 + 0.1 * (k % 2)), y - 0.2, -2.3 + 0.1 * k))
            path = [low, Vector((s * 3.2, y + 0.1, -1.5)), Vector((s * 3.45, y + 0.2, -0.3)), Vector((s * 3.0, y + 0.2, 0.2 + long * 0.9))]
            p.horn("Primary", path, [0.46, 0.46, 0.42, 0.28], 10, 0.9)
            p.turned("Accent", path[2] - Vector((0, 0, 0.16)), path[2] + Vector((0, 0, 0.16)), [(0, 0.38), (0.3, 0.44), (0.7, 0.44), (1, 0.38)], 12)
    # The halo over the tank, on two thin arms.
    halo = [(math.cos(math.tau * i / 28) * 1.9, middle - 0.1 + math.sin(math.tau * i / 28) * 1.9) for i in range(28)]
    p.band("Accent", top(3.6), halo, 0, 0.4, 0, 0.3)
    for s in (1, -1):
        p.horn("Accent", [(s * 1.0, 2.2, 2.6), (s * 1.5, 3.6, 3.4), (s * 1.4, 4.9, 3.65)], [0.26, 0.2, 0.14], 8)
    # Wide marble on the breech, with a vase of gold lines on each side.
    flank(p, 1.45, [(-9.2, -1.2), (-8.0, -3.0), (-4.2, -3.3), (-4.2, 3.3), (-8.0, 3.0), (-9.2, 1.2)], 1.2)
    for side, sign in SIDES:
        c = -6.5 * sign
        vase = [(c - 0.7, -1.7), (c + 0.7, -1.7), (c + 0.55, -1.3), (c + 1.15, -0.1), (c + 0.9, 0.7), (c + 0.4, 1.1), (c + 0.75, 1.7)]
        vase += [(c - 0.75, 1.7), (c - 0.4, 1.1), (c - 0.9, 0.7), (c - 1.15, -0.1), (c - 0.55, -1.3)]
        p.slab("Accent", side(2.65 * sign), vase, 0.4, 0.1)
        p.slab("Primary", side(2.65 * sign), box(c - 0.7, -0.25, c + 0.7, 0.2, 0.08), 0.52, 0.06)
        for k in range(4):
            p.horn("Primary", [(sign * 1.5, -3.0 - k * 1.5, 2.6), (sign * 2.4, -4.2 - k * 1.5, 3.2), (sign * 2.6, -5.6 - k * 1.35, 3.5)], [0.45, 0.4, 0.05], 6, 0.5, (0, 0, 1))
    p.armor("Primary", top(2.8), [(-1.6, -8.4), (1.6, -8.4), (1.6, 0.8), (0.6, 2.1), (-0.6, 2.1), (-1.6, 0.8)], 0.5, rivets=False)
    p.armor("Primary", bottom(-2.8), [(-1.6, -8.4), (1.6, -8.4), (1.6, 0.4), (0.6, 1.7), (-0.6, 1.7), (-1.6, 0.4)], 0.6, rivets=False)
    collar(p, "Accent", 8.55, 8.95, 1.2, 1.2, 0.32, sides=26, chamfer=0.1)
    return p
