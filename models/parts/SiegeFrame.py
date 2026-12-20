"""Bunker Block: the Siege frame. Two halves of a bunker that can slide into each other, on shock absorbers and folded steel."""

from mathutils import Vector

from kit.block import BACK, BOTTOM, FRONT, TOP, WALLS, fold, on, quarter, shock, skeleton
from kit.kit import Part, box

GRADE = "Siege"


def build():
    p = Part("SiegeFrame", (20, 20, 20), seed=659)
    skeleton(p)
    for face in WALLS:
        for s in (1, -1):
            # The upper and the lower half.
            for up in (1, -1):
                wall = [(0.6, 5.0), (4.6, 2.9), (8.4, 2.9), (8.4, 7.2), (7.2, 8.4), (0.6, 8.4)]
                wall = [(x * s, y * up) for x, y in wall][:: s * up]
                p.slab("Primary", on(face, 7.2), wall, 1.4, 0.3, both=True)
                p.armor("Primary", on(face, 8.4, 0, s * 0.35, up * 0.35), wall, 0.95, rivets=False, chips=2)
                for x in (3.4, 7.2):
                    p.bolt(on(face, 9.3), s * x, up * 6.2, 0, 0.45)
            # The zone that gives way.
            shock(p, face @ Vector((s * 5.4, -3.4, 8.1)), face @ Vector((s * 5.4, 3.4, 8.1)), 0.85, 5)
            fold(p, "Accent", on(face, 6.6, 0, s * 7.4), 7.4, 6, 0.4, 0.4, 1.4)
    for face in (TOP, BOTTOM):
        for turn in range(4):
            p.slab("Primary", on(face, 7.4, turn), quarter(0.3, 8.4, 1.2, 4.4), 1.1, 0.25, both=True)
            p.armor("Primary", on(face, 8.4, turn), quarter(0.9, 8.6, 2.6, 5.2), 0.95, chips=1)
    # A gun slit with a light behind bars, under a lintel, at the front and the back.
    for face in (FRONT, BACK):
        p.slab("Primary", on(face, 8.6, 0, 0, 6.9), box(-3.4, -1.5, 3.4, 1.5, 0.5), 0.95, 0.25, both=True)
        p.caged_glow(face @ Vector((-2.2, 6.6, 9.45)), face @ Vector((2.2, 6.6, 9.45)), 0.45, 8, "Accent")
        p.slab("Accent", on(face, 9.3, 0, 0, 7.6), box(-2.8, -0.3, 2.8, 0.3, 0.1), 0.6, 0.1, both=True)
    return p
