"""Ashfall: a long tapered barrel in overlapping plates, burnt at the seams, with a wide smoking back."""

from kit.bazooka import grenade, hoop, saddle, start
from kit.scatter import case, pipe

GRADE = "Extinction"
MUZZLE = (0, 13.9, 0)
COLORS = ("#5a5552", "#c9bc9c", "#8a5a34", "#17191c", "#4b5056")
GLOW = "#ff915f"


def build():
    p = start("ExtinctionLauncher", 10)
    with p.group("Barrel"):
        pipe(p, "Hardware", -10.0, 13.4, [(0, 3.4), (0.5, 3.1), (1, 2.6), (1, 2.1), (0.65, 2.1), (0.65, 0.03)], z=0)
        pipe(p, "Glow", -7.0, 10.4, [(0, 3.5), (1, 2.95), (1, 2.4), (0, 2.8)], z=0)
        for i, y in enumerate((-7.4, -4.6, -0.7, 2.2, 5.1, 7.9)):
            r = 4.5 - i * 0.22
            pipe(p, "Primary", y, y + 2.75, [(0, r - 0.5), (0.06, r - 0.3), (0.9, r + 0.25), (1, r), (1, r - 0.75), (0, r - 1.0)], z=0, sides=9)
    with p.group("Mouth"):
        hoop(p, "Primary", 11.2, 13.95, 3.8, 2.06, sides=9, edge=0.5)
        hoop(p, "Accent", 10.6, 11.4, 3.3, 2.4)
    with p.group("Back"):
        pipe(p, "Primary", -13.95, -8.2, [(0, 5.0), (0.05, 5.2), (0.5, 4.3), (0.9, 4.2), (1, 3.8), (1, 2.8), (0.5, 3.0), (0.06, 4.4), (0, 4.6)], z=0, sides=9)
        pipe(p, "Glow", -12.0, -10.0, [(0, 0.03), (0, 2.9), (1, 3.1)], z=0)
    with p.group("Bearings"):
        saddle(p, -2.0, 0, 3.4, 2.4, 9)
    with p.group("Grenades"):
        for x in (-1.6, 1.6):
            grenade(p, (x, -8.6, 5.55), (x, -1.0, 5.2), 1.4, 10)
        for y in (-7.4, -3.6):
            case(p, "Hardware", [(y, 3.1, 2.8, 5.4), (y + 0.8, 3.1, 2.8, 5.3)], corner=0.3)
    return p
