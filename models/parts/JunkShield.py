"""Microwave: the Junk shield. An old microwave oven with a coil where the food was, and its glass turntable as an antenna on top."""

import math

from mathutils import Matrix, Vector

from kit.block import FRONT, LEFT, RIGHT, TOP, on
from kit.dish import aim, base, spot
from kit.kit import Part, box

GRADE = "Junk"


def build():
    p = Part("JunkShield", (14, 14, 14), seed=901)
    p.rays = 1200
    base(p)
    # The case: a thick shell, open at the front.
    case = box(-6.6, -2.7, 6.6, 3.6, 0.6)
    p.slab("Primary", on(FRONT, -4.6), case, 1.0, 0.25, both=True)
    p.band("Primary", FRONT, case, 0, 0.9, -3.7, 6.5)
    p.slab("Primary", on(FRONT, 2.0), box(-6.2, -2.4, -2.9, 3.3, 0.4), 0.9, 0.2, both=True)
    # The door: a heavy frame in two layers, two bars where the glass was, and two hinges.
    p.band("Accent", on(FRONT, 2.2), box(-2.9, -2.3, 6.2, 3.2, 0.5), 0, 1.3, 0, 0.95)
    p.band("Accent", on(FRONT, 2.2), box(-2.9, -2.3, 6.2, 3.2, 0.5), 0.28, 0.95, 0.9, 0.4)
    for x in (0.65, 2.65):
        p.slab("Accent", on(FRONT, 2.45), box(x - 0.18, -1.5, x + 0.18, 2.4, 0.05), 0.35, 0.06, both=True)
    for y in (-1.2, 2.1):
        p.turned("Detail", FRONT @ Vector((6.3, y - 0.6, 2.9)), FRONT @ Vector((6.3, y + 0.6, 2.9)), [(0, 0.3), (0.1, 0.42), (0.9, 0.42), (1, 0.3)], 12)
    # The coil in the oven.
    at = on(FRONT, 0, 0, 1.6, 0.45)
    p.turned("Primary", at @ Vector((0, 0, -3.8)), at @ Vector((0, 0, 1.2)), [(0, 1.5), (0.7, 1.5), (0.75, 1.0), (1, 0.8)], 18)
    for k in range(4):
        z, r = -2.8 + k * 1.05, 2.25 - k * 0.2
        p.turned("Accent", at @ Vector((0, 0, z)), at @ Vector((0, 0, z + 0.6)), [(0, 1.2), (0.2, r), (0.8, r), (1, 1.2)], 24)
    # The knob, the buttons and a handle of bent pipe.
    knob = on(FRONT, 2.8, 0, -4.55, 1.75)
    p.turned("Accent", knob.translation, knob @ Vector((0, 0, 1.0)), [(0, 1.15), (0.2, 1.15), (0.3, 0.9), (0.9, 0.8), (1, 0.6)], 20)
    p.slab("Primary", knob @ Matrix.Rotation(0.7, 4, "Z") @ Matrix.Translation((0, 0, 0.9)), box(-0.16, 0.0, 0.16, 0.85, 0.05), 0.2, 0.05)
    for i in range(3):
        for k in range(3):
            if (i, k) != (2, 1):
                p.slab("Accent", on(FRONT, 2.85, 0, -5.4 + i * 0.85, -0.35 - k * 0.7), box(-0.3, -0.25, 0.3, 0.25, 0.08), 0.25, 0.06)
    handle = ((-2.2, 2.6, 3.0), (-2.2, 2.3, 3.9), (-2.2, 0.5, 4.2), (-2.2, -1.3, 3.9), (-2.2, -1.6, 3.0))
    p.horn("Accent", [FRONT @ Vector(v) for v in handle], [0.3], 10)
    # Vents and patches on the sides.
    p.vent(on(RIGHT, 6.55, 0, -0.6, 1.0), 4.2, 3.6, 5, "Accent")
    p.patch("Accent", on(LEFT, 6.58), 1.2, 1.4, 3.0, 2.4, 0.2)
    p.patch("Primary", on(LEFT, 6.58), -2.2, -0.6, 1.8, 2.2, -0.1, welded=True)
    # The turntable is an antenna now, on a bent arm.
    dish = aim((0, 0.2, 4.35), 0.75)
    p.slab("Primary", on(TOP, 3.4), box(-2.2, -2.4, 2.2, 1.2, 0.5), 0.7, 0.2, both=True)
    p.turned("Accent", (0, -0.8, 3.7), dish @ Vector((0, 0, 0.1)), [(0, 0.85), (0.5, 0.7), (1, 1.1)], 14)
    plate = [(0, 1.1), (0.3, 2.1), (0.85, 2.6), (1, 2.6), (0.97, 2.35), (0.55, 1.8), (0.4, 0.8), (0.55, 0.3)]
    p.turned("Primary", dish @ Vector((0, 0, -0.1)), dish @ Vector((0, 0, 1.0)), plate, 28)
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.5
        p.hose([dish @ spot(2.1, a, 0.7), dish @ spot(1.0, a, 1.7), dish @ Vector((0, 0, 1.9))], 0.14, "Accent")
    p.turned("Accent", dish @ Vector((0, 0, 1.6)), dish @ Vector((0, 0, 2.2)), [(0, 0.35), (0.3, 0.5), (0.8, 0.5), (1, 0.2)], 12)
    for s in (1, -1):
        p.hose([(s * 2.0, -2.0, 4.0), (s * 3.4, -3.4, 4.9), (s * 4.6, -4.8, 3.7), (s * 4.0, -4.8, 1.6)], 0.28)
    return p
