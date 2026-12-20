"""Sally Port: the Siege blink. A gatehouse with battlements, a portcullis that is half up on two sides, and hinged iron shutters."""

import math

from mathutils import Vector

from kit.blink import base, wall
from kit.block import TOP, on
from kit.kit import Part, box

GRADE = "Siege"


def build():
    p = Part("SiegeBlink", (14, 14, 14), seed=1206)
    base(p, "Armored")
    # Four towers, wider at the foot and at the top, with merlons.
    for sx in (1, -1):
        for sy in (1, -1):
            spot = lambda z: on(TOP, z, 0, sx * 5.0, sy * 5.0)
            p.slab("Primary", spot(-5.2), box(-1.9, -1.9, 1.9, 1.9, 0.6), 2.2, 0.35, both=True)
            p.slab("Primary", spot(-3.4), box(-1.5, -1.5, 1.5, 1.5, 0.5), 7.6, 0.25, both=True)
            p.slab("Accent", spot(3.6), box(-1.75, -1.75, 1.75, 1.75, 0.55), 0.6, 0.15, both=True)
            p.slab("Primary", spot(4.0), box(-1.9, -1.9, 1.9, 1.9, 0.6), 2.0, 0.25, both=True)
            for mx, my in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                p.slab("Primary", on(TOP, 5.8, 0, sx * 5.0 + mx * 1.2, sy * 5.0 + my * 1.2), box(-0.6, -0.6, 0.6, 0.6, 0.12), 1.1, 0.15, both=True)
            p.slab("Accent", spot(-1.0), box(-1.65, -1.65, 1.65, 1.65, 0.5), 0.5, 0.12, both=True)
    # The gates: a lintel and a portcullis with points.
    for a in (math.pi / 2, -math.pi / 2):
        at = wall(a, 5.0)
        p.slab("Primary", at, [(-3.6, 2.6), (-2.4, 3.6), (2.4, 3.6), (3.6, 2.6), (3.6, 5.6), (-3.6, 5.6)], 1.5, 0.25, both=True)
        for k in range(5):
            p.bolt(at, -2.4 + k * 1.2, 5.0, 1.5, 0.22)
        for k in range(5):
            x = -2.6 + k * 1.3
            p.slab("Accent", at, [(x - 0.26, -0.4), (x, -1.3), (x + 0.26, -0.4), (x + 0.26, 4.0), (x - 0.26, 4.0)], 0.5, 0.1, both=True)
        for z in (0.4, 2.0):
            p.slab("Accent", at, box(-3.6, z - 0.22, 3.6, z + 0.22), 0.36, 0.07, both=True)
        p.slab("Primary", at, box(-3.6, -5.2, 3.6, -3.7, 0.3), 1.6, 0.25, both=True)
        for s in (1, -1):
            p.caged_glow(tuple(at @ Vector((s * 2.9, 4.2, 1.55))), tuple(at @ Vector((s * 2.9, 3.1, 1.55))), 0.32, 6, "Detail")
    # The other two sides: shutters with hinges and a bar across them.
    for a in (0, math.pi):
        at = wall(a, 5.0)
        for s in (1, -1):
            p.slab("Primary", at, box(min(s * 0.15, s * 3.6), -4.9, max(s * 0.15, s * 3.6), 3.3, 0.3), 0.9, 0.2, both=True)
            for z in (-3.6, 1.9):
                p.slab("Accent", at, [(s * 3.6, z - 0.4), (s * 0.9, z - 0.15), (s * 0.5, z), (s * 0.9, z + 0.15), (s * 3.6, z + 0.4)][:: -s], 1.15, 0.1)
                p.bolt(at, s * 3.0, z, 1.15, 0.24)
                p.bolt(at, s * 1.9, z, 1.15, 0.24)
        p.slab("Accent", at, box(-3.4, -1.3, 3.4, -0.3, 0.2), 1.5, 0.15, both=True)
        for s in (1, -1):
            p.slab("Primary", at, box(s * 1.9 - 0.45, -1.8, s * 1.9 + 0.45, 0.2, 0.2), 1.75, 0.18, both=True)
        p.slab("Primary", at, box(-3.6, 3.5, 3.6, 5.6, 0.3), 1.4, 0.25, both=True)
        p.slab("Primary", at, box(-0.8, 5.5, 0.8, 6.8, 0.12), 1.2, 0.15, both=True)
    # Chains from the roof to the gates.
    for s in (1, -1):
        for k in (1, -1):
            p.hose([(k * 2.2, s * 3.4, 5.7), (k * 2.2, s * 4.6, 6.4), (k * 2.2, s * 5.5, 5.7)], 0.2, "Detail", 8)
    return p
