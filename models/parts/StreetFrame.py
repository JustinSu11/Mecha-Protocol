"""Roll Cage: the Street frame. An open truss of race car tubes, with foam pads, drilled gussets and a tow strap."""

import math

from mathutils import Matrix, Vector

from kit.block import FACES, FRONT, on, skeleton
from kit.kit import Part

GRADE = "Street"


def build():
    p = Part("StreetFrame", (20, 20, 20), seed=643)
    skeleton(p)
    for face in FACES:
        # A bent tube on both sides of each dock, and drilled gussets in the corners.
        for s in (1, -1):
            arc = [(s * 8.0, -7.6, 8.2), (s * 5.6, -4.6, 8.6), (s * 4.7, 0, 8.7), (s * 5.6, 4.6, 8.6), (s * 8.0, 7.6, 8.2)]
            p.horn("Primary", [face @ Vector(v) for v in arc], [0.62], 12)
        for turn in range(4):
            at = on(face, 8.85, turn)
            p.slab("Accent", at, [(8.6, 4.4), (8.6, 7.6), (7.6, 8.6), (4.4, 8.6)], 0.45, 0.12, both=True)
            for x, y, r in ((6.5, 7.9, 0.4), (7.9, 6.5, 0.4), (7.45, 7.45, 0.5)):
                ring = [(0, r), (0.7, r), (1, r * 0.8), (1, r * 0.55), (0.5, r * 0.5)]
                p.turned("Detail", at @ Vector((x, y, 0.3)), at @ Vector((x, y, 0.62)), ring, 12)
    # Foam pads around the beams.
    for turn in range(4):
        m = Matrix.Rotation(turn * math.pi / 2, 4, "Z")
        for a, b in (((8.2, 8.2, -5.4), (8.2, 8.2, -0.8)), ((8.2, 8.2, 0.8), (8.2, 8.2, 5.4)), ((8.2, -4.4, 8.2), (8.2, 4.4, 8.2))):
            a, b = m @ Vector(a), m @ Vector(b)
            p.turned("Primary", a, b, [(0, 1.0), (0.04, 1.38), (0.46, 1.38), (0.5, 1.2), (0.54, 1.38), (0.96, 1.38), (1, 1.0)], 14)
            for t in (0.22, 0.78):
                p.turned("Accent", a.lerp(b, t - 0.04), a.lerp(b, t + 0.04), [(0, 1.3), (0.1, 1.46), (0.9, 1.46), (1, 1.3)], 14)
    # The tow strap.
    p.slab("Accent", on(FRONT, 8.6, 0, 5.9, -8.3), [(-0.8, -1.3), (0.8, -1.3), (0.8, 1.0), (-0.8, 1.0)], 1.1, 0.2, both=True)
    return p
