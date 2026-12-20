"""Aegis: the God plate. A round white boss that glows, with golden rays around it, on a shield between two folded wings."""

import math

from mathutils import Matrix, Vector

from kit.block import FRONT, on
from kit.kit import Part
from kit.panel import bracket

GRADE = "God"
GLOW = "#fff0b8"


def build():
    p = Part("GodPlate", (20, 4, 20), seed=733)
    bracket(p)
    shield = [(0, -9.8), (7.4, -9.2), (9.6, -6.4), (9.8, 2.0), (9.0, 8.4), (4.8, 9.2), (0, 9.8), (-4.8, 9.2), (-9.0, 8.4), (-9.8, 2.0), (-9.6, -6.4), (-7.4, -9.2)]
    p.slab("Primary", on(FRONT, -0.6), shield, 1.2, 0.35, both=True)
    p.band("Accent", FRONT, shield, 0.3, 0.85, 0.6, 0.28)
    # The wings: three rows of feathers on each side, from the boss to the rim.
    for s in (1, -1):
        for row, (count, start, long) in enumerate(((6, 4.4, 4.3), (5, 3.9, 2.6))):
            for i in range(count):
                a = 1.15 - i * 0.42
                c, t = math.cos(a), math.sin(a)
                z = 0.75 + row * 0.35
                quill = [(s * c * start, t * start, z), (s * c * (start + long * 0.6), t * (start + long * 0.6) + 0.2, z + 0.25), (s * c * (start + long), t * (start + long) + 0.5, z - 0.1)]
                side = FRONT.to_3x3() @ Vector((-t * s, c, 0))
                p.horn("Primary" if row == 0 else "Accent", [FRONT @ Vector(v) for v in quill], [0.75, 0.95, 0.08], 6, 0.35, side)
    # The boss, in a golden ring, and the short rays around it.
    p.turned("Accent", FRONT @ Vector((0, 0, 0.4)), FRONT @ Vector((0, 0, 1.45)), [(0, 4.1), (0.5, 4.1), (0.8, 3.8), (1, 3.4), (1, 2.9), (0.6, 2.8)], 40)
    p.turned("Glow", FRONT @ Vector((0, 0, 0.7)), FRONT @ Vector((0, 0, 1.95)), [(0, 2.75), (0.3, 2.7), (0.6, 2.2), (0.85, 1.3), (1, 0.3)], 32)
    for i in range(12):
        ray = on(FRONT, 1.2) @ Matrix.Rotation(math.pi * i / 6 + math.pi / 12, 4, "Z")
        p.slab("Glow", ray, [(3.6, -0.16), (5.0 + (i % 2) * 0.9, 0), (3.6, 0.16)], 0.3, 0.04, both=True)
    # A laurel below and a crest above.
    for s in (1, -1):
        for i in range(5):
            x, y = s * (0.8 + i * 0.95), -8.2 + i * i * 0.16
            leaf = [(x, y, 0.6), (x + s * 0.5, y + 0.7, 0.95), (x + s * 0.9, y + 1.6, 0.8)]
            p.horn("Accent", [FRONT @ Vector(v) for v in leaf], [0.2, 0.42, 0.04], 6, 0.5)
    p.slab("Accent", on(FRONT, 0.55), [(0, 5.0), (1.3, 7.2), (0, 9.2), (-1.3, 7.2)], 0.75, 0.25)
    return p
