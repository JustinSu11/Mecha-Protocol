"""Backseat Driver: the Street CPU. A steering wheel on the roof, headlights at the front and exhaust pipes up the back."""

import math

from mathutils import Matrix, Vector

from kit.block import BACK, BOTTOM, FRONT, LEFT, RIGHT, TOP, on, quarter, skeleton
from kit.kit import Part, box

GRADE = "Street"


def build():
    p = Part("StreetCpu", (20, 20, 20), seed=607)
    skeleton(p)
    # A coil around the core shows between the plates.
    for k in range(5):
        z = -2.4 + k * 1.2
        r = math.sqrt(4.4**2 - z * z)
        p.turned("Accent", (0, 0, z - 0.3), (0, 0, z + 0.3), [(0, r - 0.2), (0.3, r), (0.7, r), (1, r - 0.2)], 30)
    # Plates on top of each side, cooling fins below.
    for face in (FRONT, RIGHT, BACK, LEFT):
        for turn in (0, 1):
            p.armor("Primary", on(face, 8.5, turn), quarter(1.3), 0.95, chips=turn)
    for face in (RIGHT, LEFT, BACK):
        for s in (1, -1):
            at = on(face, 7.2, 0, s * 5.5, -5.1)
            p.slab("Primary", at, box(-2.9, -3.1, 2.9, 3.1, 0.6), 0.8, 0.2, both=True)
            p.fins("Accent", at @ Matrix.Translation((0, 0, 0.75)), 5.0, 1.8, 5.6, 8, 0.24)
    # The headlights, in a bumper.
    for s in (1, -1):
        at = on(FRONT, 0, 0, s * 5.6, -4.9)
        p.turned("Primary", at @ _v(6.4), at @ _v(9.2), [(0, 1.6), (0.3, 2.5), (0.8, 2.75), (1, 2.6)], 26)
        p.turned("Accent", at @ _v(8.9), at @ _v(9.75), [(0, 2.75), (0.3, 2.95), (0.8, 2.95), (1, 2.7), (1, 2.1), (0.5, 2.0)], 28)
        p.turned("Detail", at @ _v(9.0), at @ _v(9.7), [(0, 2.1), (0.5, 2.1), (0.8, 1.6), (1, 0.6)], 24)
    p.slab("Accent", on(FRONT, 8.7), box(-8.7, -9.2, 8.7, -7.9, 0.4), 1.0, 0.2, both=True)
    for x in (-3.2, 3.2):
        p.slab("Primary", on(FRONT, 8.6), box(x - 0.6, -9.5, x + 0.6, -7.2, 0.25), 1.25, 0.2, both=True)
    # The steering wheel around the dock on the roof.
    wheel = [(math.cos(a) * 7.4, math.sin(a) * 7.4) for a in (2 * math.pi * i / 40 for i in range(40))]
    p.band("Accent", TOP, wheel, 0, 1.15, 8.9, 0.85)
    for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6):
        spoke = TOP @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((0, 0, 8.85))
        p.slab("Accent", spoke, [(3.3, -0.95), (6.6, -0.55), (6.6, 0.55), (3.3, 0.95)], 0.6, 0.15)
        p.bolt(spoke, 4.6, 0, 0.6, 0.26)
    for turn in range(4):
        corner = [(8.8, 4.6), (8.8, 7.4), (7.4, 8.8), (4.6, 8.8)]
        p.slab("Primary", on(TOP, 8.4, turn), corner, 1.1, 0.25)
        p.armor("Primary", on(BOTTOM, 8.5, turn), quarter(1.0), 0.9)
    # Exhaust pipes up the two back corners.
    for s in (1, -1):
        path = [(s * 4.2, -5.0, -6.6), (s * 7.2, -7.6, -6.4), (s * 8.7, -8.7, -3.6), (s * 8.7, -8.7, 1.0), (s * 8.7, -8.7, 6.4)]
        p.horn("Accent", path, [0.85], 16)
        p.turned("Accent", (s * 8.7, -8.7, 5.6), (s * 8.7, -8.7, 9.7), [(0, 0.85), (0.1, 1.15), (0.75, 1.15), (1, 1.2), (1, 0.85), (0.6, 0.7)], 18)
        for z in (-2.4, 3.6):
            p.turned("Detail", (s * 8.7, -8.7, z), (s * 8.7, -8.7, z + 0.7), [(0, 0.95), (0.1, 1.18), (0.9, 1.18), (1, 0.95)], 16)
        # A mirror on each front corner.
        p.slab("Primary", on(RIGHT if s > 0 else LEFT, 8.9, 0, s * 8.3, 6.6), [(-1.1, -1.3), (1.1, -1.0), (1.1, 1.0), (-1.1, 1.3)], 1.05, 0.3, both=True)
    return p


def _v(z):
    return Vector((0, 0, z))
