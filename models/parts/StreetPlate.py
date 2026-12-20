"""Garage Door: the Street plate. Rows of small panels with gaps between them, in two rails, with a handle at the bottom."""

from mathutils import Vector

from kit.block import FRONT, on
from kit.kit import Part, box
from kit.panel import bracket

GRADE = "Street"


def build():
    p = Part("StreetPlate", (20, 4, 20), seed=703)
    bracket(p)
    for s in (1, -1):
        p.slab("Primary", on(FRONT, -0.7, 0, s * 9.2), box(-0.75, -9.8, 0.75, 9.8, 0.3), 2.05, 0.25, both=True)
        for y in (-8.4, -4.2, 0, 4.2, 8.4):
            p.bolt(on(FRONT, 1.35, 0, s * 9.2), 0, y, 0, 0.32)
    # Five rows of four panels. Every row hangs a little in front of the one above it, on rollers.
    for row in range(5):
        y = 7.75 - row * 3.85
        step = (row % 2) * 0.16
        p.slab("Primary", on(FRONT, -0.65, 0, 0, y), box(-8.5, -1.2, 8.5, 1.2, 0.2), 0.9, 0.15, both=True)
        for k in range(4):
            x = -6.36 + k * 4.24
            tile = box(-1.98, -1.75, 1.98, 1.75, 0.45)
            p.slab("Primary", on(FRONT, -0.1 + step, 0, x, y), p.chipped(tile, (row + k) % 3 == 0), 1.15, 0.25, both=True)
            p.band("Accent", on(FRONT, 0, 0, x, y), tile, 0.5, 0.75, 1.05 + step, 0.16)
            if (row + k) % 2:
                for i in (-0.5, 0.5):
                    p.slab("Primary", on(FRONT, 1.0 + step, 0, x, y + i), box(-1.0, -0.2, 1.0, 0.2, 0.08), 0.25, 0.08)
        for s in (1, -1):
            a = FRONT @ Vector((s * 8.1, y, 0.5))
            p.turned("Accent", a, FRONT @ Vector((s * 8.9, y, 0.5)), [(0, 0.35), (0.2, 0.55), (0.8, 0.55), (1, 0.35)], 12)
    p.slab("Accent", on(FRONT, 1.0, 0, 0, -7.65), box(-2.2, -0.6, 2.2, 0.6, 0.25), 0.35, 0.1)
    grip = ((-1.6, -7.65, 1.2), (-1.15, -7.65, 1.65), (1.15, -7.65, 1.65), (1.6, -7.65, 1.2))
    p.horn("Accent", [FRONT @ Vector(v) for v in grip], [0.24], 10)
    return p
