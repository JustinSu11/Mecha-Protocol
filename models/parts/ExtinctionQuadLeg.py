"""Mammoth Leg: bone plates float around a column of pale ice with a dark beast frozen in it, between two long tusks."""

import math

from mathutils import Vector

from kit import quadleg

GRADE = "Extinction"
COLORS = ("#d6c8ab", "#5a3d2a", "#a87f45", "#1d1c20", "#e9dfc6")
GLOW = "#a9e2ff"


def build():
    p = quadleg.new("ExtinctionQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 10)
    with p.piece("Shin"):
        place = quadleg.shin(p, 10, points=[q + Vector((-0.4, 0, -0.5)) for q in quadleg.SHIN])
        for s in (1, -1):
            # The tusk of a mammoth: far out, down, and back in at the tip.
            root = Vector((0.6, s * 4.8, 12.2))
            p.turned("Hardware", root + Vector((-1.4, 0, 1.6)), root + Vector((0.6, 0, -0.7)), [(0, 1.5), (0.5, 1.95), (0.8, 1.95), (1, 1.6)], 16)
            p.turned("Accent", root + Vector((0.4, 0, -0.5)), root + Vector((1.0, s * 0.1, -1.3)), [(0, 1.6), (0.2, 1.8), (0.8, 1.7), (1, 1.4)], 16)
            p.horn("Primary", [root, (3.8, s * 7.2, 5.0), (8.6, s * 7.7, 1.6), (12.0, s * 6.2, 5.4), (12.2, s * 3.6, 10.4)], [1.45, 1.35, 1.1, 0.75, 0.12], 14)
            # What is frozen in there: a rib cage that shows through the ice in the gaps.
            for t in (0.44, 0.475, 0.66, 0.695, 0.86, 0.885):
                rib = place(t, s)
                p.hose([rib @ Vector((s * 1.6, 0.3, -0.5)), rib @ Vector((s * 0.4, 0, 0.12)), rib @ Vector((s * -1.4, -0.4, 0.0))], 0.2, "Hardware", clamps=False)
        # Icicles hang from the plates.
        for t, x, long in ((0.44, -1.6, 2.2), (0.46, 0.8, 3.0), (0.67, 1.7, 2.4), (0.67, -0.6, 3.2), (0.85, 0.4, 2.2)):
            top = place(t) @ Vector((x, 0, 0.1))
            p.turned("Glow", top, top + Vector((0.2, 0, -long)), [(0, 0.55), (0.5, 0.32), (1, 0.04)], 6)
    with p.piece("Foot"):
        quadleg.foot(p, 10, toes=(0.8, -0.8, 2.2, -2.2))
        # Shaggy fur over the foot, in three layers of locks.
        for row, (z, r, long) in enumerate(((-14.2, 2.9, 2.8), (-15.4, 3.3, 2.7), (-16.6, 3.6, 2.6))):
            for i in range(11):
                a = math.tau * (i + 0.5 * (row % 2)) / 11
                o = Vector((math.cos(a), math.sin(a), 0))
                root = Vector((7, 0, z)) + o * r * 0.85
                p.horn("Secondary", [root, root + o * 0.75 + Vector((0, 0, -long * 0.5)), root + o * (0.45 + 0.25 * (i % 2)) + Vector((0, 0, -long))], [0.85, 0.7, 0.08], 6, 0.6)
    return p
