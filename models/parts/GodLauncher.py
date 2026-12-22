"""Chorus of Suns: a revolving cylinder with six suns in its chambers, turning under one short, wide barrel."""

import math

from kit.scatter import around, case, pipe
from kit.splash import ball, cone, start, tube, yoke

GRADE = "God"
MUZZLE = (0, 13.9, 2.7)
COLORS = ("#dcd8cc", "#5fa79b", "#b48a35", "#17191c", "#4b5056")
GLOW = "#fff050"


def build():
    p = start("GodLauncher", 11)
    z, up = -0.6, 2.7
    with p.group("Barrel"):
        tube(p, "Hardware", 3.0, 13.9, 2.7, 2.2, up, lip=0.5)
        for y0, y1, r in ((4.6, 7.0, 3.6), (7.5, 9.7, 3.5), (10.2, 12.2, 3.45)):
            pipe(p, "Primary", y0, y1, [(0, r - 0.3), (0.08, r), (0.92, r), (1, r - 0.3), (1, 2.95), (0, 2.95)], z=up, sides=28)
        pipe(p, "Glow", 4.4, 12.0, [(0, 3.05), (1, 3.05)], z=up, sides=28)
        pipe(p, "Accent", 12.5, 13.5, [(0, 3.2), (0.2, 3.7), (0.8, 3.7), (1, 3.4), (1, 2.9), (0, 2.9)], z=up, sides=28)
    with p.group("Cylinder"):
        pipe(p, "Hardware", -5.6, 3.6, [(0, 4.6), (0.05, 5.0), (0.95, 5.0), (1, 4.7)], z=z, sides=36)
        for i in range(6):
            with p.placed(around(60 * i, z)):
                pipe(p, "Accent", 3.0, 4.3, [(0, 1.75), (0.8, 1.75), (1, 1.6), (1, 1.3), (0.2, 1.3), (0.2, 0.03)], 0, 3.25, sides=20)
                if i:
                    ball(p, "Glow", 0, 3.9, 3.25, 1.2)
    with p.group("Marble plates"):
        for i in range(6):
            with p.placed(around(60 * i + 30, z)):
                for y0, y1 in ((-5.4, -1.3), (-0.8, 3.0)):
                    case(p, "Primary", [(y0, 2.5, 5.05, 6.0), (y1, 2.3, 5.05, 5.9)], corner=0.45)
                pipe(p, "Glow", -5.0, 2.6, [(0, 0.45), (1, 0.45)], 2.9, 4.75, sides=8)
    with p.group("Back plate"):
        pipe(p, "Accent", -7.0, -5.4, [(0, 4.2), (0.2, 5.3), (0.8, 5.3), (1, 4.8)], z=z, sides=12)
        case(p, "Primary", [(-10.6, 2.6, z - 2.6, z + 2.6), (-8.8, 3.8, z - 3.8, z + 3.8), (-6.8, 4.2, z - 4.2, z + 4.2)], corner=0.58)
    with p.group("Yoke"):
        yoke(p, 5.0, z, -1.2)
    with p.group("Blast cone"):
        cone(p, "Accent", -13.9, -10.0, 3.0, 2.0, z, 0, "Glow")
    return p
