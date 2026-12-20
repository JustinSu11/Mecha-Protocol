"""Ringleader: the Riot CPU. A thick riot shell with narrow windows, a barred visor and a ring of studs around every dock."""

import math

from mathutils import Matrix, Vector

from kit.block import BOTTOM, FACES, FRONT, TOP, WALLS, on, quarter, skeleton
from kit.kit import Part, box

GRADE = "Riot"


def build():
    p = Part("RiotCpu", (20, 20, 20), seed=613)
    skeleton(p)
    # The shell: two layers in every corner. Only a slit stays open between them.
    for face in FACES:
        for turn in range(4):
            p.slab("Primary", on(face, 7.3, turn), quarter(0.75, 8.5, 1.2, 4.4), 1.1, 0.3, both=True)
            p.armor("Primary", on(face, 8.3, turn), quarter(1.25, 8.7, 2.0, 5.3), 1.1, rivets=face in WALLS)
        # The ring of studs.
        circle = [(math.cos(a) * 4.75, math.sin(a) * 4.75) for a in (2 * math.pi * i / 36 for i in range(36))]
        p.band("Accent", face, circle, 0, 1.05, 8.35, 0.9)
        for i in range(12):
            a = 2 * math.pi * (i + 0.5) / 12
            at = face @ Vector((math.cos(a) * 4.22, math.sin(a) * 4.22, 9.15))
            p.turned("Accent", at, at + (face.to_3x3() @ Vector((0, 0, 0.8))), [(0, 0.36), (0.4, 0.34), (1, 0.05)], 8)
    # Light behind the slits of the four sides.
    for face in WALLS:
        for s in (1, -1):
            p.caged_glow(face @ Vector((s * 4.9, 0, 8.1)), face @ Vector((s * 8.3, 0, 8.1)), 0.62, 8, "Accent")
    # The visor: bars across the front windows.
    for s in (1, -1):
        for x in (5.9, 7.4):
            p.slab("Accent", on(FRONT, 9.2, 0, s * x), box(-0.22, -1.9, 0.22, 1.9, 0.1), 0.6, 0.1, both=True)
    # Bumpers on the eight corners.
    for z, face in ((1, TOP), (-1, BOTTOM)):
        for turn in range(4):
            guard = [(8.9, 5.8), (9.5, 6.4), (9.5, 8.3), (8.3, 9.5), (6.4, 9.5), (5.8, 8.9)]
            p.slab("Primary", on(face, 6.9, turn), guard, 2.2, 0.3, both=True)
            place = on(face, 9.1, turn) @ Matrix.Translation((8.0, 8.0, 0))
            p.bolt(place, 0, 0, 0, 0.5)
    return p
