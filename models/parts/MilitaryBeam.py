"""Gun Carriage: the Military beam. One plain box girder with lightening holes, a tool box, a shovel, tow hooks and a lamp."""

from mathutils import Vector

from kit.block import BACK, BOTTOM, FRONT, TOP, on
from kit.kit import Part, box
from kit.panel import spine

GRADE = "Military"


def build():
    p = Part("MilitaryBeam", (40, 12, 8), seed=761)
    spine(p)
    for face in (FRONT, BACK):
        # The web of the girder in two flanges, higher in the middle.
        web = [(-19.4, -2.2), (-17.8, -3.0), (17.8, -3.0), (19.4, -2.2), (19.4, 2.2), (12.0, 3.4), (-12.0, 3.4), (-19.4, 2.2)]
        p.slab("Primary", on(face, 3.3), web, 1.0, 0.25, both=True)
        for s in (1, -1):
            flange = [(-19.5, s * 1.9), (-17.8, s * 2.6), (17.8, s * 2.6), (19.5, s * 1.9), (19.5, s * 2.9), (17.8, s * 3.7), (-17.8, s * 3.7), (-19.5, s * 2.9)][::s]
            p.slab("Primary", on(face, 3.0), flange, 2.1, 0.25, both=True)
        # Holes with a pressed rim.
        for x in (-16.2, -11.6, 11.6, 16.2):
            at = on(face, 4.2, 0, x)
            p.turned("Detail", at.translation, at @ Vector((0, 0, 0.75)), [(0, 1.6), (0.5, 1.6), (1, 1.3), (1, 1.0), (0.2, 0.95), (0.15, 0.2)], 22)
        for x in (-13.9, 13.9, -8.2, 8.2):
            p.slab("Primary", on(face, 4.1, 0, x), box(-0.4, -2.2, 0.4, 2.2, 0.12), 0.9, 0.15)
            for y in (-1.4, 0, 1.4):
                p.rivet(on(face, 5.0, 0, x), 0, y, 0, 0.2)
    # The tool box at the front, with a lid and two latches, and a lamp beside it.
    p.slab("Primary", on(FRONT, 4.0, 0, -2.4), box(-4.6, -2.0, 4.6, 2.0, 0.4), 1.5, 0.25, both=True)
    p.slab("Primary", on(FRONT, 4.0, 0, -2.4, 1.5), box(-4.8, -0.7, 4.8, 0.7, 0.25), 1.7, 0.2, both=True)
    for x in (-5.0, 0.2):
        p.slab("Accent", on(FRONT, 5.4, 0, x, 0.6), box(-0.45, -0.9, 0.45, 0.9, 0.12), 0.45, 0.1)
    p.caged_glow(FRONT @ Vector((3.6, -0.2, 5.0)), FRONT @ Vector((6.4, -0.2, 5.0)), 0.5, 8, "Accent")
    for x in (3.3, 6.4):
        p.slab("Accent", on(FRONT, 4.1, 0, x, -0.2), box(0, -0.75, 0.3, 0.75, 0.08), 1.35, 0.08, both=True)
    # The shovel at the back.
    p.turned("Accent", BACK @ Vector((-6.4, 0, 4.9)), BACK @ Vector((2.6, 0, 4.9)), [(0, 0.5), (0.06, 0.5), (0.08, 0.3), (1, 0.3)], 12)
    p.slab("Accent", on(BACK, 4.75), [(2.2, -0.6), (3.0, -1.5), (5.6, -1.5), (7.2, 0), (5.6, 1.5), (3.0, 1.5), (2.2, 0.6)], 0.4, 0.12, both=True)
    for x in (-4.6, 0.6):
        p.slab("Primary", on(BACK, 4.1, 0, x), box(-0.45, -0.95, 0.45, 0.95, 0.15), 1.25, 0.15, both=True)
    # Cross ties, and tow hooks on the roof.
    for x in (-18.2, -8.6, 8.6, 18.2):
        for face in (TOP, BOTTOM):
            p.slab("Primary", on(face, 2.0, 0, x), box(-0.9, -3.8, 0.9, 3.8, 0.25), 1.0, 0.2, both=True)
    for s in (1, -1):
        hook = [(s * 8.6, 0, 2.8), (s * 8.95, 0, 3.3), (s * 9.6, 0, 3.45), (s * 10.25, 0, 3.2), (s * 10.6, 0, 2.6)]
        p.horn("Accent", [Vector(v) for v in hook], [0.45, 0.4, 0.4, 0.35, 0.2], 10)
    return p
