"""A short bombard with an eight-sided mouth. A belt of grenades runs over its back and into the side."""

import math

from kit.bazooka import grenade, hoop, loaded, saddle, start, wear
from kit.scatter import case, pipe

GRADE = "Warlord"
MUZZLE = (0, 13.9, -0.8)
COLORS = ("#4a1f2a", "#b7a68c", "#a5803f", "#17191c", "#4b5056")
GLOW = "#e0202e"


def build():
    p = start("WarlordLauncher2", 7)
    z = -0.8
    with p.group("Barrel"):
        pipe(p, "Hardware", -4.0, 13.6, [(0, 3.6), (0.7, 3.9), (1, 3.9), (1, 3.2), (0.45, 3.2), (0.45, 0.03)], z=z)
        pipe(p, "Glow", -2.0, 9.6, [(0, 4.0), (1, 4.1), (1, 3.6), (0, 3.5)], z=z)
        for y0, y1, r in ((-0.1, 3.4, 4.6), (3.8, 6.4, 4.7), (6.8, 9.4, 4.8)):
            hoop(p, "Primary", y0, y1, r, 3.8, z, sides=8, edge=0.35)
        hoop(p, "Primary", 10.0, 13.95, 5.6, 3.15, z, sides=8, edge=0.8)
        hoop(p, "Accent", 13.2, 14.0, 4.4, 3.12, z, edge=0.2)
        loaded(p, 7, 12.2, 2.8, z)
    with p.group("Breech"):
        case(p, "Primary", [(-13.8, 2.4, z - 2.6, z + 1.6), (-12.2, 3.8, z - 4.4, z + 2.4), (-9.0, 4.2, z - 4.8, z + 2.8)], corner=0.4)
        case(p, "Primary", [(-8.6, 4.2, z - 4.8, z + 2.8), (-4.0, 4.0, z - 4.6, z + 2.8)], corner=0.4)
        case(p, "Glow", [(-9.4, 3.8, z - 4.4, z + 2.4), (-8.2, 3.8, z - 4.4, z + 2.4)], corner=0.4)
    wear(p, 7)
    with p.group("Belt"):
        n = 9
        for i in range(n):
            a = math.radians(-28 + i * 28.5)
            x, h = math.cos(a) * 5.4, z + 0.2 + math.sin(a) * 5.2
            if h > z - 2.4 and h < 6.2:
                grenade(p, (x, -11.8, h), (x, -5.6, h), 1.15, 7)
        for y in (-10.4, -7.6):
            pts = [(math.cos(math.radians(a)) * 4.6, y, z + 0.2 + math.sin(math.radians(a)) * 4.4) for a in range(-28, 210, 14)]
            p.bent("Hardware", pts, [0.8] * len(pts), 0.5, (0, 1, 0), 0.08)
    with p.group("Bearings"):
        saddle(p, -1.4, z, 3.9, 2.4)
    return p
