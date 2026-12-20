"""Backseat Driver: the Street CPU. An engine that is one ball of cooling fins, behind headlights and a steering wheel, with exhaust
pipes up the back."""

import math

from mathutils import Matrix, Vector

from kit.block import BACK, BOTTOM, FRONT, LEFT, RIGHT, TOP, WALLS, core, corner, on, skeleton
from kit.kit import Part, box

GRADE = "Street"


def build():
    p = Part("StreetCpu", (20, 20, 20), seed=607)
    skeleton(p)
    # The core: an engine block that is one ball of cooling fins.
    core(p, "Primary", 5.4)
    for k in range(9):
        z = -4.4 + k * 1.1
        r = math.sqrt(6.5**2 - z * z)
        p.turned("Accent", (0, 0, z - 0.2), (0, 0, z + 0.2), [(0, r - 0.15), (0.3, r), (0.7, r), (1, r - 0.15)], 28)
    # Plates in the upper corners of each side, and small coolers in the lower ones.
    for face in WALLS:
        for turn in (0, 1):
            p.armor("Primary", on(face, 8.5, turn), corner(), 0.95, chips=turn)
    for face in (RIGHT, LEFT, BACK):
        for s in (1, -1):
            at = on(face, 8.0, 0, s * 6.8, -6.8)
            p.slab("Primary", at, box(-1.9, -1.9, 1.9, 1.9, 0.5), 0.6, 0.2, both=True)
            p.fins("Accent", at @ Matrix.Translation((0, 0, 0.55)), 3.2, 1.2, 3.4, 5, 0.26)
    # The headlights, in a bumper.
    for s in (1, -1):
        at = on(FRONT, 0, 0, s * 6.3, -5.4)
        p.turned("Primary", at @ _v(7.2), at @ _v(9.2), [(0, 1.5), (0.3, 2.1), (0.8, 2.3), (1, 2.2)], 24)
        p.turned("Accent", at @ _v(8.9), at @ _v(9.75), [(0, 2.3), (0.3, 2.5), (0.8, 2.5), (1, 2.3), (1, 1.8), (0.5, 1.7)], 24)
        p.turned("Detail", at @ _v(9.0), at @ _v(9.7), [(0, 1.8), (0.5, 1.8), (0.8, 1.4), (1, 0.5)], 20)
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
        p.slab("Primary", on(TOP, 8.4, turn), corner(4.6), 1.1, 0.25)
        p.armor("Primary", on(BOTTOM, 8.5, turn), corner(), 0.9)
    # Exhaust pipes up the two back corners.
    for s in (1, -1):
        path = [(s * 4.2, -5.0, -6.6), (s * 7.2, -7.6, -6.4), (s * 8.7, -8.7, -3.6), (s * 8.7, -8.7, 1.0), (s * 8.7, -8.7, 6.4)]
        p.horn("Accent", path, [0.85], 16)
        p.turned("Accent", (s * 8.7, -8.7, 5.6), (s * 8.7, -8.7, 9.7), [(0, 0.85), (0.1, 1.15), (0.75, 1.15), (1, 1.2), (1, 0.85), (0.6, 0.7)], 18)
        for z in (-2.4, 3.6):
            p.turned("Detail", (s * 8.7, -8.7, z), (s * 8.7, -8.7, z + 0.7), [(0, 0.95), (0.1, 1.18), (0.9, 1.18), (1, 0.95)], 16)
    return p


def _v(z):
    return Vector((0, 0, z))
