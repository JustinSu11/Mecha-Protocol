"""Eight grenades are strapped around the outside of the barrel. They turn around it like a wheel."""

from kit.bazooka import around, grenade, hoop, loaded, saddle, start, wear
from kit.scatter import pipe

GRADE = "Cataclysm"
MUZZLE = (0, 13.9, 0)
COLORS = ("#4d5230", "#a33a2a", "#c7b23a", "#17191c", "#4b5056")
GLOW = "#b4dc28"


def build():
    p = start("CataclysmLauncher3", 9)
    with p.group("Barrel"):
        pipe(p, "Hardware", -9.0, 13.6, [(0, 3.0), (0.6, 3.0), (0.7, 3.5), (1, 4.0), (1, 3.4), (0.7, 3.4), (0.7, 0.03)], z=0)
        hoop(p, "Primary", 9.8, 13.95, 5.2, 3.35, sides=12, edge=0.7)
        hoop(p, "Primary", 5.2, 7.0, 4.4, 3.0, sides=12, edge=0.3)
        hoop(p, "Primary", 7.4, 9.2, 4.6, 3.0, sides=12, edge=0.3)
        for y in (6.95, 9.15):
            hoop(p, "Glow", y, y + 0.7, 4.0, 3.0, edge=0.05)
        loaded(p, 9, 12.4, 2.5)
    with p.group("Wheel of grenades"):
        for c, s in around(8, 22.5):
            grenade(p, (c * 4.75, -9.0, s * 4.75), (c * 4.75, -0.6, s * 4.75), 1.5, 9)
        for y in (-7.8, -4.6):
            hoop(p, "Hardware", y, y + 0.8, 5.3, 3.0, sides=8, edge=0.2)
        hoop(p, "Primary", -10.4, -8.6, 5.9, 2.8, sides=16, edge=0.5)
    with p.group("Back"):
        pipe(p, "Primary", -12.8, -10.0, [(0, 3.0), (0.25, 4.0), (1, 4.4)], z=0, sides=16)
        pipe(p, "Glow", -10.7, -10.2, [(0, 4.6), (1, 4.6)], z=0, sides=16)
        pipe(p, "Accent", -13.95, -12.6, [(0, 1.4), (0.4, 1.9), (1, 1.9)], z=0, sides=6)
    wear(p, 9)
    with p.group("Bearings"):
        saddle(p, 2.6, 0, 3.2, 3.6)
    return p
