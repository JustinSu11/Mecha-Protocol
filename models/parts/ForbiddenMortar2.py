"""Three Moons. Three barrels in the middle of two tilted rings that hang in the air around them."""

import math

from mathutils import Matrix

from kit.scatter import case
from kit.siege import barrel, hoop, leaning, ring, shell, spot, start

GRADE = "Forbidden"
STYLE = "Carpet"
COLORS = ("#1f2630", "#5a6a86", "#8b8a92", "#17191c", "#4b5056")
GLOW = "#af78ff"


def build():
    p = start("ForbiddenMortar2")
    with p.group("Dark disc"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -9.0), [(0, 6.4), (0.3, 7.0), (1, 7.0)], 48)
        p.turned("Primary", (0, 0, -9.1), (0, 0, -7.4), [(0, 7.7), (0.4, 7.7), (1, 5.6), (1, 3.2), (0.2, 2.6)], 48)
        p.turned("Glow", (0, 0, -8.6), (0, 0, -7.9), [(0, 3.4), (1, 3.4)], 32)
    with p.group("Three barrels"), p.placed(leaning(STYLE)):
        for x in (-3.5, 0, 3.5):
            barrel(p, "Primary", 12.6, 1.8, 1.42, x=x, sides=28, deep=5.5)
            for y in (-10.4, -7.6):
                hoop(p, "Glow", y, y + 0.4, 1.9, 1.5, 0, x, 28, 0.05)
            hoop(p, "Accent", -2.0, 0.06, 2.2, 1.44, 0, x, 28, 0.35)
        ring(p, "Hardware", -14.2, -12.0, [(0, 2.0), (0.4, 4.4), (1, 5.0)], sides=8)
        case(p, "Hardware", [(-6.2, 5.4, -1.5, 1.5), (-4.6, 5.4, -1.5, 1.5)], corner=0.45)
    with p.group("Tilted rings"), p.placed(Matrix.Translation(spot(STYLE, 7.6))):
        for turn, r, wide, c in ((62, 7.0, 0.8, "Secondary"), (-24, 6.6, 0.7, "Primary")):
            with p.placed(Matrix.Rotation(math.radians(turn), 4, "X")):
                p.turned(c, (0, 0, -wide), (0, 0, wide), [(0, r), (0.2, r + 0.6), (0.8, r + 0.6), (1, r), (1, r - 0.4), (0, r - 0.4), (0, r)], 48)
                p.turned("Glow", (0, 0, -0.15), (0, 0, 0.15), [(0, r + 0.68), (1, r + 0.68), (1, r), (0, r), (0, r + 0.68)], 48)
    with p.group("Pillar"):
        p.horn("Secondary", [(0, -4.6, -8.4), (0, -5.0, -6.4), spot(STYLE, 13.0, 0.6)], [2.0, 1.7, 1.5], 6, 0.8)
    with p.group("Shells"):
        for a in (25, 65, 115, 155):
            c, s = math.cos(math.radians(a)) * 6.4, math.sin(math.radians(a)) * 6.4
            shell(p, (c, s, -8.2), (c, s, -3.0), 1.05, 12)
    return p
