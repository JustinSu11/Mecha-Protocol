"""Unsaid. Three barrels in a dark frame like an open book. Thin plates fan out behind them like pages."""

import math

from mathutils import Matrix

from kit.scatter import case
from kit.siege import FLOOR, barrel, cheeks, frame, hoop, leaning, shine, start, turntable

GRADE = "Forbidden"
STYLE = "Carpet"
COLORS = ("#3a1f1c", "#6b6460", "#a5803f", "#17191c", "#4b5056")
GLOW = "#ff46e6"


def build():
    p = start("ForbiddenMortar3")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.4, 6)
        p.turned("Glow", (0, 0, FLOOR - 0.1), (0, 0, FLOOR + 0.3), [(0, 4.8), (1, 4.8)], 6)
    with p.group("Three barrels"), p.placed(leaning(STYLE)):
        for x in (-3.5, 0, 3.5):
            barrel(p, "Hardware", 13.0, 1.75, 1.42, x=x, sides=6, deep=5.5)
            hoop(p, "Accent", -1.6, 0.06, 2.25, 1.44, 0, x, 6, 0.35)
            shine(p, -7.6, -2.2, 1.85, x, sides=6)
            for y in (-6.6, -4.4):
                hoop(p, "Hardware", y, y + 1.3, 2.1, 1.5, 0, x, 6, 0.2)
    with p.group("Covers"), p.placed(leaning(STYLE)):
        case(p, "Glow", [(-13.6, 5.0, -2.0, 1.8), (-8.0, 5.3, -2.1, 1.8)], corner=0.3)
        for s in (1, -1):
            with p.placed(Matrix.Rotation(math.radians(s * 14), 4, "Y")):
                p.slab("Primary", frame((0, 0, -2.4), (1, 0, 0), (0, 1, 0)), [(s * a, b) for a, b in ([(0.5, -14.4), (5.6, -13.8), (6.0, -8.6), (0.5, -7.4)][:: s])], -1.0, 0.0)
                p.slab("Accent", frame((0, 0, -3.35), (1, 0, 0), (0, 1, 0)), [(s * a, b) for a, b in ([(1.2, -13.0), (4.8, -12.7), (5.1, -9.6), (1.2, -8.8)][:: s])], -0.25, 0.0)
        case(p, "Secondary", [(-14.8, 0.8, -3.6, -1.6), (-7.2, 0.8, -3.6, -1.6)], corner=0.3)
    with p.group("Pages"), p.placed(leaning(STYLE)):
        for s in (1, -1):
            for i in range(3):
                with p.placed(Matrix.Translation((s * 0.8, 0, 1.5)) @ Matrix.Rotation(math.radians(-s * (18 + 24 * i)), 4, "Y")):
                    p.slab("Secondary", frame((0, 0, -0.2), (1, 0, 0), (0, 1, 0)), [(s * a, b) for a, b in ([(0.6, -13.4), (5.2 - 0.4 * i, -12.4), (5.6 - 0.4 * i, -5.0 + i * 0.8), (0.6, -6.4)][:: s])], 0.4, 0.1)
    with p.group("Stand"):
        cheeks(p, STYLE, "Primary", 5.9, [(-5.6, FLOOR - 0.1), (5.8, FLOOR - 0.1), (4.4, -4.8), (1.4, -0.4), (-0.6, -0.4), (-4.0, -4.6)], 1.0, 10.4, 1.9)
    return p
