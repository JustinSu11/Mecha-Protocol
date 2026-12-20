"""Blast Door: the Siege plate. A round vault door in stacked rings, with a hand wheel and eight bolts that lock into the frame."""

import math

from mathutils import Matrix, Vector

from kit.block import FRONT, on
from kit.kit import Part, box
from kit.panel import bracket

GRADE = "Siege"


def build():
    p = Part("SiegePlate", (20, 4, 20), seed=727)
    bracket(p)
    frame = box(-9.8, -9.8, 9.8, 9.8, 2.2)
    p.slab("Primary", on(FRONT, -0.6), p.chipped(frame, 3), 1.1, 0.35, both=True)
    p.band("Accent", FRONT, frame, 0.35, 0.75, 0.5, 0.16)
    # The door: three rings, each on top of the last.
    door = [(0, 8.2), (0.2, 8.2), (0.32, 7.8), (0.36, 6.9), (0.5, 6.9), (0.6, 6.5), (0.64, 5.4), (0.85, 5.4), (1, 4.9)]
    p.turned("Primary", FRONT @ Vector((0, 0, 0.3)), FRONT @ Vector((0, 0, 1.6)), door, 40)
    p.ring_of_bolts(on(FRONT, 0.95), 6.0 + 1.35, 16, -0.18, 0.28)
    # The bolts, with a guide on both sides.
    for i in range(8):
        arm = FRONT @ Matrix.Rotation(math.pi * (i + 0.5) / 4, 4, "Z") @ Matrix.Translation((0, 0, 1.25))
        p.turned("Accent", arm @ Vector((3.2, 0, 0)), arm @ Vector((8.9, 0, 0)), [(0, 0.42), (0.75, 0.42), (0.77, 0.6), (0.95, 0.6), (1, 0.45)], 12)
        for x in (5.7, 7.6):
            p.slab("Primary", arm @ Matrix.Translation((x, 0, -0.75)), box(-0.4, -0.85, 0.4, 0.85, 0.15), 1.25, 0.15, both=True)
    # The wheel.
    p.turned("Accent", FRONT @ Vector((0, 0, 1.4)), FRONT @ Vector((0, 0, 1.95)), [(0, 1.2), (0.5, 1.2), (0.7, 0.9), (1, 0.7)], 20)
    ring = [(math.cos(math.pi * i / 16) * 3.3, math.sin(math.pi * i / 16) * 3.3) for i in range(32)]
    p.band("Accent", FRONT, ring, 0, 0.6, 1.5, 0.4)
    for i in range(5):
        spoke = on(FRONT, 1.5) @ Matrix.Rotation(2 * math.pi * i / 5 + 0.3, 4, "Z")
        p.slab("Accent", spoke, [(0.8, -0.35), (2.9, -0.22), (2.9, 0.22), (0.8, 0.35)], 0.3, 0.08)
    # Lights behind bars in two corners, and hinges on one side.
    for s in (1, -1):
        a, b = Vector((s * 6.9, s * -8.5, 0.95)), Vector((s * 8.5, s * -6.9, 0.95))
        p.caged_glow(FRONT @ a, FRONT @ b, 0.45, 8, "Accent")
    for y in (-3.2, 3.2):
        p.slab("Primary", on(FRONT, 0.4, 0, -8.6, y), box(-1.1, -1.1, 1.1, 1.1, 0.3), 1.1, 0.25, both=True)
        p.turned("Accent", FRONT @ Vector((-9.1, y - 1.4, 1.3)), FRONT @ Vector((-9.1, y + 1.4, 1.3)), [(0, 0.4), (0.1, 0.55), (0.9, 0.55), (1, 0.4)], 14)
    return p
