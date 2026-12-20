"""Elsewhere: the Forbidden blink. A door stands around the small ring, left ajar, and behind it is a place that isn't here."""

import math

from mathutils import Matrix, Vector

from kit.blink import SMALL, base, wall
from kit.block import FRONT, TOP, on
from kit.kit import Part, box

GRADE = "Forbidden"
GLOW = "#8f9a86"
TURN = Matrix.Rotation(math.pi, 4, "Z")
ORIGIN = Vector((0, 0, 0))


def build():
    p = Part("ForbiddenBlink", (14, 14, 14), seed=1212)
    base(p, "Quick charge")
    # The other place: a pale sky in the ring, with hills, a dead tree and a tower in front of it.
    disk = [(math.cos(math.tau * i / 24) * 1.6, SMALL + math.sin(math.tau * i / 24) * 1.6) for i in range(24)]
    p.slab("Glow", on(FRONT, -0.12), disk, 0.24, 0.03, both=True)
    for back in (False, True):
        with p.placed(TURN if back else Matrix.Identity(4)):
            hills = [(-1.5, SMALL - 0.75), (-1.05, SMALL - 1.25), (0, SMALL - 1.6), (1.05, SMALL - 1.25), (1.5, SMALL - 0.7), (0.8, SMALL - 0.35), (0.1, SMALL - 0.8), (-0.7, SMALL - 0.5)]
            p.slab("Primary", on(FRONT, 0.1), hills, 0.2, 0.03)
            p.slab("Primary", on(FRONT, 0.1), [(0.6, SMALL - 0.6), (1.0, SMALL - 0.6), (0.95, SMALL + 0.5), (0.8, SMALL + 0.85), (0.65, SMALL + 0.5)], 0.14, 0.02)
            p.horn("Primary", [(-0.6, 0.16, SMALL - 0.7), (-0.5, 0.16, SMALL + 0.1), (-0.8, 0.16, SMALL + 0.8)], [0.09, 0.07, 0.02], 6)
            p.horn("Primary", [(-0.53, 0.16, SMALL), (-0.2, 0.16, SMALL + 0.45), (-0.1, 0.16, SMALL + 0.9)], [0.06, 0.05, 0.02], 6)
            # The frame of the door, with a pointed arch.
            arch = [(2.75, -4.9), (2.75, 2.6), (2.0, 4.6), (0, 6.2), (-2.0, 4.6), (-2.75, 2.6), (-2.75, -4.9)]
            hole = [(-2.2, -4.9), (-2.2, 2.4), (-1.6, 4.0), (0, 5.2), (1.6, 4.0), (2.2, 2.4), (2.2, -4.9)]
            p.slab("Primary", on(FRONT, 1.2), [(-2.9, -4.9), (-2.1, -4.9), (-2.1, 2.4), (-1.5, 3.9), (0, 5.1), (1.5, 3.9), (2.1, 2.4), (2.1, -4.9), (2.9, -4.9), (2.9, 2.7), (2.1, 4.8), (0, 6.6), (-2.1, 4.8), (-2.9, 2.7)], 1.6, 0.2, both=True)
            for q in (arch, hole):
                for a, b in zip(q, q[1:]):
                    p.horn("Accent", [(-a[0], 2.85, a[1]), (-b[0], 2.85, b[1])], [0.14], 6)
            # The door itself, open by more than a right angle. Its hinges are on the right.
            leaf = Matrix.Translation((2.4, 2.8, 0)) @ Matrix.Rotation(math.radians(62), 4, "Z") @ on(FRONT, -0.25)
            p.slab("Primary", leaf, [(-3.9, -4.6), (0, -4.6), (0, 2.5), (-1.2, 3.9), (-2.6, 4.4), (-3.9, 2.4)], 0.5, 0.14, both=True)
            for z0, z1 in ((-4.0, -1.0), (-0.4, 2.2)):
                for z in (0.5, -0.12):
                    p.band("Accent", leaf, box(-3.4, z0, -0.5, z1, 0.3), 0, 0.28, z - (0.1 if z < 0 else 0), 0.14)
            for z in (-3.4, 1.4):
                p.turned("Accent", (2.5, 2.9, z), (2.5, 2.9, z + 0.9), [(0, 0.24), (0.1, 0.32), (0.9, 0.32), (1, 0.24)], 10)
            p.ball("Accent", tuple(leaf @ Matrix.Translation((-3.5, -0.7, 0.65)) @ ORIGIN), 0.3, 10)
            # Fingers around the edge of the frame.
            for k in range(4):
                z = -0.4 + k * 0.5
                p.horn("Accent", [(-1.9, 1.6, z), (-1.95, 2.9, z + 0.05), (-2.6, 3.15, z + 0.1), (-3.2, 2.9, z + 0.02)], [0.2, 0.2, 0.17, 0.04], 8)
    # Broken slate on the fins, and roots that grip the foot.
    for s in (1, -1):
        at = wall(0 if s > 0 else math.pi, 6.1)
        p.slab("Primary", at, p.chipped([(-3.4, -4.9), (3.4, -4.9), (3.0, -0.4), (0.6, 1.2), (-2.8, 0.2)], 2, 0.8), 0.75, 0.2, both=True)
        p.slab("Primary", on(TOP, 5.3), p.chipped(box(min(s * 3.2, s * 6.3), -3.6, max(s * 3.2, s * 6.3), 3.6, 0.8), 2, 0.8), 1.2, 0.25, both=True)
        for k in range(3):
            y = -3.0 + k * 3.0
            p.horn("Accent", [(s * 6.4, y, 5.6), (s * 6.75, y + 0.3, 3.4), (s * 6.6, y - 0.2, 1.2), (s * 6.75, y + 0.2, -1.6)], [0.35, 0.24, 0.2, 0.03], 6)
    return p
