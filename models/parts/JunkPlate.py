"""Road Sign: the Junk plate. One thick road sign with an arrow, shot at, bent at a corner and patched with half of another sign."""

from mathutils import Matrix, Vector

from kit.block import FRONT, on
from kit.kit import Part, box
from kit.panel import bracket

GRADE = "Junk"


def build():
    p = Part("JunkPlate", (20, 4, 20), seed=691)
    p.rays = 1200
    bracket(p)
    # The sign: one sheet with a raised rim. A corner is torn off.
    sign = [(-9.8, -5.2), (-7.4, -6.6), (-5.6, -9.8), (8.0, -9.8), (9.8, -8.0), (9.8, 8.0), (8.0, 9.8), (-8.0, 9.8), (-9.8, 8.0)]
    p.slab("Primary", on(FRONT, -0.6), sign, 1.4, 0.3, both=True)
    p.band("Primary", FRONT, sign, 0, 0.75, 0.6, 0.6)
    p.band("Accent", FRONT, sign, 1.15, 1.6, 0.7, 0.3)
    # The torn corner hangs on, bent forward.
    flap = on(FRONT, -0.1, 0, -7.6, -8.1) @ Matrix.Rotation(-0.16, 4, "X") @ Matrix.Rotation(0.14, 4, "Y")
    p.slab("Primary", flap, [(-1.9, -0.2), (-0.4, -1.5), (1.5, -1.5), (0.5, 0.9), (-1.9, 2.1)], 0.9, 0.2, both=True)
    # A fat arrow around a bend, cut from sheet and riveted on.
    arrow = [(-2.2, -7.2), (0.6, -7.2), (0.6, -0.4), (2.0, 1.2), (3.4, 1.2), (3.4, -1.0), (7.6, 2.7), (3.4, 6.4), (3.4, 4.2), (0.8, 4.2), (-2.2, 0.8)]
    p.slab("Accent", on(FRONT, 0.75), arrow, 0.6, 0.18)
    for x, y in ((-0.8, -6.4), (-0.8, -2.8), (0.1, 1.7), (3.0, 2.7), (6.1, 2.7)):
        p.rivet(on(FRONT, 1.35), x, y, 0, 0.22)
    # Two posts still hold it: a strap over the sheet at each height, with bolts.
    for y in (-5.0, 7.0):
        p.slab("Primary", on(FRONT, 0.7, 0, -5.6, y), box(-2.4, -0.6, 2.4, 0.6, 0.2), 0.7, 0.18)
        for x in (-7.2, -4.0):
            p.bolt(FRONT, x, y, 1.4, 0.36)
    # Shots went through. The metal curls up around each hole.
    for x, y, r in ((-6.6, 3.4, 0.85), (-4.5, 1.2, 0.6), (5.6, -3.4, 0.75), (7.2, 7.0, 0.6)):
        at = on(FRONT, 0.55, 0, x, y)
        p.turned("Detail", at.translation, at @ Vector((0.08, 0.05, 0.55)), [(0, r * 1.5), (0.5, r * 1.3), (1, r), (0.85, r * 0.75), (0.2, r * 0.7), (0.15, 0.1)], 14)
    # Half of another sign, over the worst dent.
    other = on(FRONT, 0.7, 0, 5.3, -6.4) @ Matrix.Rotation(0.14, 4, "Z")
    half = p.chipped(box(-3.2, -1.7, 3.2, 1.7, 0.6), 2, 0.5)
    p.slab("Primary", other, half, 0.7, 0.18)
    for s in (-1, 0, 1):
        p.slab("Accent", other @ Matrix.Translation((s * 1.75, 0, 0.6)), [(-0.75, -0.85), (-0.1, -0.85), (0.75, 0), (-0.1, 0.85), (-0.75, 0.85), (0.1, 0)], 0.3, 0.08)
    for x in (-2.8, 2.8):
        p.rivet(other, x, 1.2, 0.7, 0.2)
        p.rivet(other, x, -1.2, 0.7, 0.2)
    # A patch where it cracked.
    p.patch("Accent", on(FRONT, 0.7), -5.4, -2.0, 2.8, 2.6, 0.1, True)
    return p
