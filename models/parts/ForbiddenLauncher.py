"""Singularity Seed: the barrel is gone. Five thick rings float in a line, and one burning grenade hangs in the middle."""

from kit.bazooka import around, grenade, hoop, saddle, start
from kit.scatter import case, pipe

GRADE = "Forbidden"
MUZZLE = (0, 13.9, 0)
COLORS = ("#25232c", "#4a3a6a", "#8b8a92", "#17191c", "#4b5056")
GLOW = "#af78ff"


def build():
    p = start("ForbiddenLauncher", 12)
    with p.group("Rings"):
        for i, (y, long, r) in enumerate(((-1.6, 2.4, 4.6), (1.9, 2.2, 4.9), (5.2, 2.0, 5.2), (8.2, 1.9, 5.5), (11.4, 2.5, 5.8))):
            hoop(p, "Primary", y, y + long, r, r - 1.5, sides=9, edge=0.5)
            hoop(p, "Glow", y + long * 0.35, y + long * 0.65, r - 1.35, r - 1.75, edge=0.04)
    with p.group("Seed"):
        grenade(p, (0, 3.4, 0), (0, 12.6, 0), 2.7, 12, 32)
        pipe(p, "Glow", -2.4, 3.6, [(0, 1.7), (0.5, 0.7), (1, 1.5)], z=0, sides=24)
    with p.group("Rails"):
        for c, s in around(3, 90):
            path = [(c * r, y, s * r) for y, r in ((-3.4, 4.2), (2.0, 5.5), (8.0, 6.1), (13.0, 6.4))]
            p.bent("Secondary", path, [1.6, 1.4, 1.2, 0.5], 0.6, (-s, 0, c), 0.12)
    with p.group("Body"):
        for y0, y1, w in ((-13.4, -11.0, 3.0), (-10.4, -7.8, 3.8), (-7.2, -4.6, 4.2), (-4.0, -2.0, 4.3)):
            case(p, "Primary", [(y0, w - 0.4, -w + 0.4, w - 0.4), (y1, w, -w, w)], corner=0.65)
        pipe(p, "Glow", -13.0, -2.2, [(0, 2.2), (1, 3.4)], z=0)
        pipe(p, "Accent", -13.95, -13.0, [(0, 1.0), (0.4, 1.5), (1, 1.5)], z=0, sides=6)
    with p.group("Bearings"):
        saddle(p, -0.6, 0, 3.9, 2.0, 9)
    with p.group("Grenades"):
        for x in (-1.5, 1.5):
            grenade(p, (x, -12.4, 5.3), (x, -4.8, 5.5), 1.35, 12)
        for y in (-10.0, -6.8):
            case(p, "Hardware", [(y, 3.0, 3.0, 5.4), (y + 0.8, 3.0, 3.0, 5.4)], corner=0.3)
    return p
