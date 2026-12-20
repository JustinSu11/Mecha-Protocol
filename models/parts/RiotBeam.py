"""Barrier Beam: the Riot beam. Two closed girders side by side, with slanted stripes, bumpers and a light at each end."""

from mathutils import Vector

from kit.block import BACK, BOTTOM, FRONT, TOP, on
from kit.kit import Part, box
from kit.panel import spine

GRADE = "Riot"


def build():
    p = Part("RiotBeam", (40, 12, 8), seed=757)
    spine(p)
    for face in (FRONT, BACK):
        # One girder: a core and three plates over it, the middle one thicker.
        p.slab("Primary", on(face, 2.9), box(-19.4, -3.6, 19.4, 3.6, 0.8), 1.6, 0.35, both=True)
        for x, half, deep in ((-13.0, 6.1, 0.9), (13.0, 6.1, 0.9), (0, 6.5, 1.15)):
            plate = box(-half, -3.1, half, 3.1, 1.1)
            p.slab("Primary", on(face, 4.4, 0, x), plate, deep, 0.35)
            p.band("Accent", on(face, 0, 0, x), plate, 0.35, 0.65, 4.4 + deep - 0.05, 0.15)
            for i in range(3):
                stripe = on(face, 4.4 + deep - 0.05, 0, x + (i - 1) * 2.7)
                p.slab("Accent", stripe, [(-1.5, -2.0), (-0.2, -2.0), (1.5, 2.0), (0.2, 2.0)], 0.22, 0.06)
            for s in (1, -1):
                p.bolt(on(face, 4.4 + deep, 0, x), s * (half - 1.3), 0, 0, 0.36)
        # A light behind bars between the plates.
        for s in (1, -1):
            p.caged_glow(face @ Vector((s * 6.7, -1.6, 4.9)), face @ Vector((s * 6.7, 1.6, 4.9)), 0.42, 8, "Accent")
    # Ties between the two girders. They leave the pads free.
    for x in (-17.6, -9.6, -5.2, 5.2, 9.6, 17.6):
        p.slab("Primary", on(TOP, 2.2, 0, x), box(-1.1, -3.6, 1.1, 3.6, 0.3), 1.2, 0.25, both=True)
        p.slab("Primary", on(BOTTOM, 2.2, 0, x), box(-0.9, -3.6, 0.9, 3.6, 0.3), 0.9, 0.25, both=True)
    # Bumpers at the ends.
    for s in (1, -1):
        for y in (1, -1):
            p.slab("Primary", on(TOP, -2.8, 0, s * 18.6, y * 4.6), box(-1.1, -1.2, 1.1, 1.2, 0.45), 5.6, 0.35, both=True)
    return p
