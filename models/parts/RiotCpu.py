"""Ringleader: the Riot CPU. An armored ball with a belt of light behind bars, heavy corners and a ring of studs around every dock."""

import math

from mathutils import Matrix, Vector

from kit.block import BOTTOM, FACES, TOP, WALLS, core, corner, on, skeleton
from kit.kit import Part, box, frame

GRADE = "Riot"


def build():
    p = Part("RiotCpu", (20, 20, 20), seed=613)
    skeleton(p)
    # The core: an armored ball with a belt of light behind bars, and a ring of bolts above and below it.
    core(p, "Primary", 6.2, slots=(-3.4, 0, 3.4), wide=1.0, sides=32)
    p.turned("Glow", (0, 0, -0.35), (0, 0, 0.35), [(0, 5.7), (0.5, 6.0), (1, 5.7)], 32)
    for i in range(16):
        bar = Matrix.Rotation(math.pi * (i + 0.5) / 8, 4, "Z") @ frame((6.0, 0, 0), (0, 1, 0), (0, 0, 1))
        p.slab("Accent", bar, box(-0.22, -0.95, 0.22, 0.95, 0.1), 0.42, 0.08, both=True)
    for z in (-3.4, 3.4):
        p.turned("Accent", (0, 0, z - 0.3), (0, 0, z + 0.3), [(0, 5.1), (0.3, 5.35), (0.7, 5.35), (1, 5.1)], 32)
    # The shell: two heavy layers in every corner.
    for face in FACES:
        for turn in range(4):
            p.slab("Primary", on(face, 7.3, turn), corner(2.4, 8.5, 1.2), 1.1, 0.3, both=True)
            p.armor("Primary", on(face, 8.3, turn), corner(3.0, 8.8, 1.6), 1.1, rivets=face in WALLS)
        # The ring of studs.
        circle = [(math.cos(a) * 4.75, math.sin(a) * 4.75) for a in (2 * math.pi * i / 36 for i in range(36))]
        p.band("Accent", face, circle, 0, 1.35, 8.45, 0.8)
        for i in range(12):
            a = 2 * math.pi * (i + 0.5) / 12
            at = face @ Vector((math.cos(a) * 4.22, math.sin(a) * 4.22, 9.15))
            p.turned("Accent", at, at + (face.to_3x3() @ Vector((0, 0, 0.8))), [(0, 0.36), (0.4, 0.34), (1, 0.05)], 8)
    # Bumpers on the eight corners.
    for face in (TOP, BOTTOM):
        for turn in range(4):
            guard = [(8.9, 5.8), (9.5, 6.4), (9.5, 8.3), (8.3, 9.5), (6.4, 9.5), (5.8, 8.9)]
            p.slab("Primary", on(face, 6.9, turn), guard, 2.2, 0.3, both=True)
            p.bolt(on(face, 9.1, turn), 8.0, 8.0, 0, 0.5)
    return p
