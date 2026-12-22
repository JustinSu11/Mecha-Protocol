"""Eruptor: a cylinder with five huge grenades behind a short barrel with thick shoulders, like the top of a volcano."""

from kit.bazooka import drum, hoop, loaded, saddle, spine, start, wear
from kit.scatter import case, pipe

GRADE = "Colossus"
MUZZLE = (0, 13.9, 0)
COLORS = ("#2f3a3d", "#a8452c", "#b5703c", "#17191c", "#4b5056")
GLOW = "#ff5a1e"


def build():
    p = start("ColossusLauncher", 8)
    with p.group("Barrel"):
        pipe(p, "Hardware", -1.6, 13.4, [(0, 4.6), (0.5, 3.9), (1, 3.3), (1, 2.7), (0.45, 2.7), (0.45, 0.03)], z=0)
        for y0, y1, a, b in ((-0.8, 2.6, 5.9, 5.3), (3.1, 6.3, 5.2, 4.6), (6.8, 9.8, 4.5, 4.0)):
            n = y1 - y0
            pipe(p, "Primary", y0, y1, [(0, a - 0.4), (0.4 / n, a), (1 - 0.4 / n, b), (1, b - 0.4), (1, 3.2), (0, 3.2)], z=0, sides=10)
        for y, r in ((2.7, 4.7), (6.4, 4.1), (9.9, 3.6)):
            hoop(p, "Glow", y, y + 0.35, r, r - 0.8, edge=0.05)
        hoop(p, "Primary", 10.4, 13.95, 4.4, 2.66, sides=10, edge=0.6)
        loaded(p, 8, 12.0, 2.4)
    with p.group("Cylinder"):
        drum(p, -12.4, -2.0, 0, 5.6, 5, 8, size=1.95)
        pipe(p, "Hardware", -13.95, -12.2, [(0, 2.2), (0.3, 3.0), (1, 3.0)], z=0, sides=10)
    with p.group("Frame"):
        spine(p, -13.0, 0.6, 1.3, 5.3, 6.8, "Primary", 3)
        spine(p, -13.0, 0.6, 1.1, -6.6, -5.3, "Hardware")
        case(p, "Hardware", [(-13.4, 1.3, -6.4, 6.0), (-12.3, 1.3, -6.4, 6.0)], corner=0.3)
    wear(p, 8)
    with p.group("Bearings"):
        saddle(p, 0.2, 0, 4.9, 1.8, 10)
    return p
