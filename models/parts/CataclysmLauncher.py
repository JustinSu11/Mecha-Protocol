"""Firebloom: a barrel that opens into eight thick petals, with one glowing grenade in the middle."""

from kit.bazooka import around, grenade, hoop, loaded, saddle, start, wear
from kit.scatter import case, pipe

GRADE = "Cataclysm"
MUZZLE = (0, 13.9, 0)
COLORS = ("#7a2438", "#2f2b3a", "#e0a040", "#17191c", "#4b5056")
GLOW = "#ff4678"


def build():
    p = start("CataclysmLauncher", 9)
    with p.group("Barrel"):
        pipe(p, "Hardware", -4.6, 9.4, [(0, 3.2), (0.6, 3.6), (1, 4.2), (1, 3.7), (0.6, 3.0), (0.5, 0.03)], z=0)
        for y0, y1, r in ((-0.6, 1.8, 4.2), (2.3, 4.7, 4.5), (5.2, 7.6, 4.8)):
            hoop(p, "Primary", y0, y1, r, 3.4, sides=8, edge=0.4)
        for y, r in ((1.75, 3.75), (4.65, 4.05), (7.55, 4.4)):
            hoop(p, "Glow", y, y + 0.6, r, 3.0, edge=0.05)
    with p.group("Petals"):
        for i, (c, s) in enumerate(around(8, 22.5)):
            path = [(c * r, y, s * r) for y, r in ((7.8, 4.2), (9.6, 4.5), (11.8, 5.2), (13.8, 6.5))]
            p.bent("Primary" if i % 2 else "Secondary", path, [2.6, 3.0, 2.9, 0.9], 0.6, (-s, 0, c), 0.12)
        hoop(p, "Accent", 7.9, 8.8, 5.0, 3.8, edge=0.25)
        hoop(p, "Hardware", 9.0, 12.0, 4.7, 3.0, edge=0.5)
        loaded(p, 9, 10.6, 2.8, 0, 7.0)
    with p.group("Body"):
        case(p, "Primary", [(-13.8, 2.2, -2.4, 2.2), (-11.8, 3.6, -3.6, 3.4), (-9.4, 3.8, -3.8, 3.6)], corner=0.55)
        case(p, "Primary", [(-8.8, 3.8, -3.8, 3.6), (-4.0, 3.8, -3.8, 3.6)], corner=0.55)
        case(p, "Glow", [(-9.8, 3.3, -3.3, 3.1), (-8.4, 3.3, -3.3, 3.1)], corner=0.55)
    wear(p, 9)
    with p.group("Bearings"):
        saddle(p, -2.4, 0, 3.6, 2.4)
    with p.group("Grenades"):
        for x in (-1.45, 1.45):
            grenade(p, (x, -12.2, 4.7), (x, -4.8, 4.9), 1.3, 9)
        for y in (-10.8, -7.0):
            case(p, "Hardware", [(y, 2.9, 3.0, 5.0), (y + 0.8, 2.9, 3.0, 5.0)], corner=0.3)
    return p
