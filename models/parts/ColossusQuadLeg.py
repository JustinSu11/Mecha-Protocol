"""Hanging Mountain: a crag carries the leg. Teal crystals grow down out of the thigh, and a jet in the sole holds it up."""

import math

from mathutils import Vector

from kit import quadleg

GRADE = "Colossus"
COLORS = ("#66735a", "#4d5257", "#c2a66b", "#1c1f22", "#8f9490")
GLOW = "#38dcc4"


def crystal(p, root, tip, r):
    """A six-sided crystal with a slanted point."""
    root, tip = Vector(root), Vector(tip)
    p.turned("Glow", root, tip, [(0, r * 0.75), (0.15, r), (0.68, r * 0.9), (1, r * 0.08)], 6)


def build():
    p = quadleg.new("ColossusQuadLeg")
    with p.piece("Thigh"):
        quadleg.thigh(p, 8)
        # Crags on the thigh, and the crystals below it.
        for center, size in (((-6.6, 1.6, 16.0), (2.4, 2.2, 1.8)), ((-5.2, -2.0, 15.8), (2.0, 1.8, 1.7)), ((-6.2, 0, 9.8), (2.6, 3.0, 1.3))):
            p.boulder("Secondary", center, size)
        for x, y, long, r in ((-7.4, 0.2, 5.6, 1.0), (-5.6, 1.5, 4.2, 0.8), (-5.4, -1.4, 6.6, 1.05), (-8.2, 2.0, 3.2, 0.65), (-8.0, -2.0, 3.8, 0.7), (-4.0, 0.4, 3.4, 0.7)):
            crystal(p, (x, y, 10.0), (x + 0.12 * long * math.sin(x), y * 1.25, 9.6 - long), r)
    with p.piece("Shin"):
        place = quadleg.shin(p, 8)
        # Ledges of rock break through the shell, each lower one wider.
        for t, s, size in ((0.42, 1, 1.7), (0.6, 1, 2.1), (0.5, -1, 1.9), (0.7, -1, 2.0), (0.88, 1, 1.8)):
            p.boulder("Secondary", place(t, s) @ Vector((0.3 * s, 0, 0.1)), (size * 0.95, size * 0.62, size * 1.25))
        for t, x in ((0.46, -1.2), (0.52, 0.9), (0.42, 0.1)):
            root = place(t)
            p.turned("Accent", root @ Vector((x, 0, -0.4)), root @ Vector((x * 1.5, -1.6, 2.2 - abs(x))), [(0, 0.8), (0.6, 0.6), (1, 0.08)], 5)
    with p.piece("Foot"):
        quadleg.foot(p, 8)
        for i in range(5):
            a = math.tau * (i + 0.3) / 5
            p.boulder("Secondary", (7 + math.cos(a) * 2.7, math.sin(a) * 2.7, -16.4), (1.5, 1.5, 1.3))
        p.turned("Hardware", (7, 0, -18.2), (7, 0, -20.8), [(0, 1.7), (0.5, 1.6), (1, 2.1), (1, 1.7), (0.5, 1.0)], 20)
        p.turned("Glow", (7, 0, -19.2), (7, 0, -20.4), [(0, 1.2), (1, 1.6)], 16)
    return p
