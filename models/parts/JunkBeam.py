"""Axle Beam: the Junk beam. One plain girder made from two rails of a truck, with a wheel hub that nobody took off."""

import math

from mathutils import Matrix, Vector

from kit.block import BACK, BOTTOM, FRONT, TOP, on
from kit.kit import Part, box
from kit.panel import spine

GRADE = "Junk"


def build():
    p = Part("JunkBeam", (40, 12, 8), seed=733)
    p.rays = 1200
    p.keeps = 1.0
    spine(p)
    for n, face in enumerate((FRONT, BACK)):
        # A rail: a web between two flanges, with bites out of it.
        web = p.chipped([(-19.2, -3.0), (19.2, -3.0), (19.2, 3.0), (-19.2, 3.0)], 2)
        p.slab("Primary", on(face, 3.5), web, 0.95, 0.2, both=True)
        for s in (1, -1):
            p.slab("Primary", on(face, 3.3, 0, 0, s * 3.2), p.chipped(box(-19.5, -0.55, 19.5, 0.55, 0.2), 2, 0.5), 2.1, 0.22, both=True)
        # Ribs, set by eye.
        for x in (-17.3, -12.4, -6.5, 7.1, 12.8, 17.6):
            rib = on(face, 4.3, 0, x) @ Matrix.Rotation(0.05 * math.sin(x * 3), 4, "Z")
            p.slab("Primary", rib, box(-0.4, -2.7, 0.4, 2.7, 0.12), 0.75, 0.15)
        # Holes for the cables of the truck, each with a worn collar.
        for x in (-14.9, 10.0, 15.2):
            at = on(face, 4.3, 0, x)
            p.turned("Accent", at.translation, at @ Vector((0, 0, 0.7)), [(0, 1.55), (0.5, 1.55), (1, 1.3), (1, 0.95), (0.2, 0.9), (0.15, 0.2)], 22)
        # Sheets over the cracks.
        p.patch("Accent", on(face, 4.45), -10.0 if n else 4.2, 0.4, 3.0 if n else 3.4, 3.8, 0.12, n == 0)
        p.patch("Primary", on(face, 4.45), 5.0 if n else -9.4, -0.3, 2.4 if n else 3.2, 3.0, -0.1, n == 1)
        p.rivets(on(face, 5.4), [Vector((-18.4, 3.2, 0)), Vector((-8.0, 3.2, 0))], 0)
        p.rivets(on(face, 5.4), [Vector((8.0, -3.2, 0)), Vector((18.4, -3.2, 0))], 0)
    # The hub at the front: a brake drum, the plate with its nuts, and the cap over the bearing.
    hub = on(FRONT, 3.9, 0, -2.4)
    drum = [(0, 2.9), (0.3, 2.9), (0.36, 2.6), (0.44, 2.6), (0.5, 2.9), (0.72, 2.9), (0.8, 2.6), (0.8, 1.4), (1, 1.15), (1, 0.4)]
    p.turned("Accent", hub.translation, hub @ Vector((0, 0, 1.75)), drum, 28)
    for i in range(5):
        # One nut is missing.
        if i != 3:
            a = 2 * math.pi * i / 5 + 0.3
            p.bolt(hub, 2.0 * math.cos(a), 2.0 * math.sin(a), 1.4, 0.3)
    # A leaf spring at the back, held by two clamps.
    for k, long in enumerate((4.6, 3.8, 2.9)):
        p.slab("Accent", on(BACK, 4.4, 0, -1.6, 1.05 - k * 1.0), box(-long, -0.47, long, 0.47, 0.15), 0.85, 0.12, both=True)
    for x in (-3.0, -0.2):
        p.slab("Primary", on(BACK, 4.3, 0, x, 0.05), box(-0.45, -1.8, 0.45, 1.8, 0.15), 1.35, 0.15, both=True)
        for y in (-1.4, 1.5):
            p.rivet(on(BACK, 5.65), x, y, 0, 0.2)
    # Ties between the rails, clear of the pads.
    for face, spots in ((TOP, (-18.0, -11.0, 8.4, 17.4)), (BOTTOM, (-18.6, -6.0, 5.2, 18.6))):
        for x in spots:
            p.slab("Primary", on(face, 2.4, 0, x), box(-0.8, -3.8, 0.8, 3.8, 0.25), 0.9, 0.2, both=True)
    # The brake line, tied along the roof.
    p.hose([(-16.5, 3.6, 3.5), (-12.0, 3.2, 3.75), (-7.0, 3.7, 3.45), (-4.4, 3.4, 3.6)], 0.22)
    return p
