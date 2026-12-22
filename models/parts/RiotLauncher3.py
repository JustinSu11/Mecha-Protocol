"""A long tube with open windows. Three grenades wait in it, one behind the other."""

from kit.bazooka import around, grenade, hoop, saddle, start, tube, wear
from kit.kit import box, frame
from kit.scatter import case, pipe

GRADE = "Riot"
MUZZLE = (0, 13.9, 0)
COLORS = ("#c8552a", "#3c3f45", "#d9dbd6", "#17191c", "#4b5056")
GLOW = "#ffe9b0"


def build():
    p = start("RiotLauncher3", 4)
    with p.group("Tube ends"):
        tube(p, "Primary", 6.8, 13.9, 3.4, 0, hole=2.7, deep=6.9)
        hoop(p, "Secondary", 11.4, 13.95, 3.9, 2.8, edge=0.4)
        pipe(p, "Primary", -13.0, -9.4, [(0, 2.6), (0.2, 3.4), (1, 3.4)], z=0)
        pipe(p, "Secondary", -13.95, -12.4, [(0, 1.6), (0.4, 2.3), (1, 2.3)], z=0, sides=8)
    with p.group("Windows"):
        for c, s in around(4, 45):
            p.slab("Primary", frame((c * 2.75 + s * 0.85, 0, s * 2.75 - c * 0.85), (0, 1, 0), (c, 0, s)), box(-9.8, 0, 7.4, 0.75), 1.7, 0.12)
        for y in (-9.8, -4.0, 1.6, 6.8):
            hoop(p, "Secondary", y, y + 1.1, 3.75, 2.2, edge=0.25)
    with p.group("Grenades in a row"):
        for y in (-8.9, -3.1, 2.5):
            grenade(p, (0, y, 0), (0, y + 5.1, 0), 2.3, 4, 32)
    wear(p, 4)
    with p.group("Bearings"):
        saddle(p, -3.4, 0, 3.4, 2.2)
    with p.group("Sight"):
        case(p, "Hardware", [(-12.0, 0.9, 3.0, 4.6), (-6.4, 0.9, 3.0, 4.6)], corner=0.2)
        case(p, "Secondary", [(-11.6, 1.4, 4.4, 6.2), (-7.2, 1.4, 4.4, 6.6)], corner=0.3)
        p.slab("Glow", frame((-0.9, -7.15, 5.0), (1, 0, 0), (0, 0, 1)), box(0, 0, 1.8, 0.9, 0.1), 0.15, 0.02)
    return p
