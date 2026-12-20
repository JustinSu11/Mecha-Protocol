"""Broken Axis: the Forbidden beam. A slate girder that snapped in the middle, with wild compass lines between the two halves."""

import math

from mathutils import Matrix, Vector

from kit.block import BACK, BOTTOM, FRONT, TOP, on
from kit.kit import Part, inset
from kit.panel import spine

GRADE = "Forbidden"
GLOW = "#3df0d0"


def build():
    p = Part("ForbiddenBeam", (40, 12, 8), seed=787)
    spine(p)
    # Two halves, each twisted a little the other way. The torn edges fit into each other.
    tears = {1: [(3.6, 3.5), (5.4, 2.0), (3.9, 0.9), (5.9, -0.6), (4.3, -1.8), (6.2, -3.5)], -1: [(-5.6, 3.5), (-4.2, 1.9), (-6.0, 0.7), (-4.0, -0.5), (-5.6, -2.0), (-3.8, -3.5)]}
    for s, tear in tears.items():
        twist = Matrix.Rotation(s * 0.05, 4, "X")
        for face, flip in ((FRONT, 1), (BACK, -1)):
            edge = [(x * flip, y) for x, y in tear]
            end = [(s * 18.4 * flip, -3.5), (s * 19.4 * flip, -2.4), (s * 19.4 * flip, 2.4), (s * 18.4 * flip, 3.5)]
            hull = edge + end
            hull = hull if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(hull, hull[1:] + hull[:1])) > 0 else hull[::-1]
            p.slab("Primary", twist @ on(face, 3.2), hull, 1.5, 0.2, both=True)
            x = s * 12.6 * flip
            cover = [(x - 5.4, -2.0), (x - 4.4, -2.8), (x + 4.6, -2.8), (x + 5.6, -1.6), (x + 5.6, 1.6), (x + 4.6, 2.8), (x - 4.4, 2.8), (x - 5.4, 2.0)]
            p.slab("Primary", twist @ on(face, 4.6), p.chipped(cover, 2), 0.7, 0.25)
            p.band("Accent", twist @ face, [(v.x, v.y) for v in inset(cover, 0.5)], 0, 0.3, 5.2, 0.15)
            # Claws reach for the other half. They come out from under the cover, so no cut end shows.
            for y in (2.6, 0.2, -2.6):
                q = [(s * flip * 8.9, y * 0.82, 4.7), (s * flip * 7.4, y * 0.94, 4.85), (s * flip * 5.4, y * 1.05, 5.5), (s * flip * 3.2, y * 0.9, 5.2), (s * flip * 2.0, y * 0.7, 4.3)]
                p.horn("Accent", [twist @ face @ Vector(v) for v in q], [0.42, 0.42, 0.42, 0.28, 0.05], 8, 0.8)
        for face in (TOP, BOTTOM):
            for x in (7.6, 18.0) if face is BOTTOM else (7.6, 12.8, 18.0):
                p.slab("Primary", twist @ on(face, 1.9, 0, s * x), [(-1.1, -3.9), (1.1, -3.9), (1.1, 3.9), (-1.1, 3.9)], 1.3, 0.25, both=True)
    # The compass: three rings around the axis at odd angles, and needles that point everywhere.
    for k, (tilt, turn, radius) in enumerate(((0.3, 0.2, 3.3), (-0.42, 1.2, 3.2), (0.12, 2.3, 2.9))):
        m = Matrix.Rotation(turn, 4, "X") @ Matrix.Rotation(tilt, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
        rings = []
        for i in range(40):
            c, s = math.cos(math.pi * i / 20), math.sin(math.pi * i / 20)
            rings.append([((radius + dx * 0.16) * c, (radius + dx * 0.16) * s, dz * 0.16) for dx, dz in ((1, 0), (0, 1), (-1, 0), (0, -1))])
        p.loft("Glow", m, rings, caps=False)
    for i, (a, lean, long) in enumerate(((0.1, 1.6, 5.4), (0.9, -2.4, 4.0), (2.2, 2.9, 4.0), (3.0, -1.2, 5.5), (3.9, 2.2, 4.2), (5.4, -2.6, 4.2))):
        out = Vector((0, math.cos(a), math.sin(a) * 0.72))
        tip = out * long + Vector((lean, 0, 0))
        p.horn("Glow", [out * 1.8, (out * 1.8 + tip) / 2, tip], [0.1, 0.34, 0.03], 4)
    return p
