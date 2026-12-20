"""Barricade Frame: the Riot frame. Solid on every side, behind barricade boards with warning stripes."""

from mathutils import Matrix, Vector

from kit.block import FACES, WALLS, on, quarter, skeleton
from kit.kit import Part, box

GRADE = "Riot"


def build():
    p = Part("RiotFrame", (20, 20, 20), seed=647)
    skeleton(p)
    for face in FACES:
        for turn in range(4):
            p.slab("Primary", on(face, 7.2, turn), quarter(0.06, 8.5, 1.2, 4.0), 1.2, 0.25, both=True)
        for s in (1, -1):
            # A heavy board with slanted stripes, and a post that holds both boards.
            board = on(face, 8.3, 0, 0, s * 6.1)
            p.slab("Primary", board, box(-8.7, -1.75, 8.7, 1.75, 0.4), 1.0, 0.22)
            for i in range(5):
                stripe = board @ Matrix.Translation((-6.4 + i * 3.2, 0, 0.95))
                p.slab("Accent", stripe, [(-1.1, -1.3), (0.2, -1.3), (1.1, 1.3), (-0.2, 1.3)], 0.25, 0.06)
            for x in (-8.0, 8.0):
                p.bolt(board, x, 0, 1.0, 0.42)
            post = on(face, 8.3, 0, s * 6.2)
            p.slab("Primary", post, box(-1.5, -4.1, 1.5, 4.1, 0.4), 0.8, 0.2)
            p.band("Accent", post, box(-1.5, -4.1, 1.5, 4.1, 0.4), 0.35, 0.65, 0.8, 0.14)
    # One small light on each side.
    for face in WALLS:
        p.caged_glow(face @ Vector((6.2, -1.2, 9.2)), face @ Vector((6.2, 1.2, 9.2)), 0.55, 8, "Accent")
        for y in (-1.5, 1.2):
            p.slab("Accent", on(face, 9.0, 0, 6.2, y), box(-0.7, 0, 0.7, 0.35, 0.08), 0.85, 0.08, both=True)
    return p
