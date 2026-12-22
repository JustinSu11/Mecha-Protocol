"""Powder Keg: a barrel shaped like a barrel. Thick steel staves and hoops, and a mouth as wide as the keg."""

from mathutils import Vector

from kit.bazooka import around, grenade, hoop, loaded, saddle, start, wear
from kit.scatter import case, pipe

GRADE = "Siege"
MUZZLE = (0, 13.9, 0)
COLORS = ("#6a5646", "#56636f", "#b8793a", "#17191c", "#4b5056")
GLOW = "#ffd257"


def build():
    p = start("SiegeLauncher", 6)
    with p.group("Keg"):
        for i, (c, s) in enumerate(around(14)):
            side = Vector((-s, 0, c))
            path = [(c * r, y, s * r) for y, r in ((-6.4, 3.9), (-3.4, 4.7), (0.6, 5.2), (4.6, 5.0), (8.4, 4.4))]
            p.bent("Primary" if i % 2 else "Secondary", path, [1.6, 1.95, 2.2, 2.1, 1.85], 0.8, side, 0.1)
        pipe(p, "Hardware", -6.6, 8.6, [(0, 3.5), (0.5, 4.7), (1, 4.0), (1, 3.5), (0.4, 3.5), (0.4, 0.03)], z=0)
        for y, r in ((-5.4, 5.0), (5.4, 5.45)):
            hoop(p, "Accent", y, y + 1.0, r, r - 1.0, edge=0.25)
    with p.group("Mouth"):
        pipe(p, "Secondary", 8.2, 13.95, [(0, 4.4), (0.05, 4.7), (0.5, 4.9), (0.9, 5.4), (1, 5.1), (1, 4.2), (0, 3.6)], z=0)
        hoop(p, "Accent", 9.8, 10.8, 5.3, 4.4, edge=0.25)
        loaded(p, 6, 12.0, 3.2, 0, 7.4)
    with p.group("Back"):
        pipe(p, "Secondary", -10.6, -6.2, [(0, 3.3), (0.12, 3.9), (0.9, 4.3), (1, 4.0)], z=0, sides=12)
        pipe(p, "Hardware", -13.2, -10.2, [(0, 1.8), (0.2, 2.5), (1, 2.9)], z=0, sides=12)
        pipe(p, "Accent", -13.95, -13.0, [(0, 1.0), (0.4, 1.4), (1, 1.4)], z=0, sides=6)
        hoop(p, "Glow", -9.0, -8.6, 4.22, 3.8, edge=0.05)
    wear(p, 6)
    with p.group("Bearings"):
        saddle(p, -0.2, 0, 4.9, 2.4)
    with p.group("Grenades"):
        for x in (-1.5, 1.5):
            grenade(p, (x, -12.4, 5.0), (x, -6.0, 5.4), 1.3, 6)
        case(p, "Hardware", [(-10.4, 3.0, 2.6, 5.2), (-9.4, 3.0, 2.6, 5.2)], corner=0.3)
        case(p, "Hardware", [(-8.0, 3.0, 2.6, 5.4), (-7.2, 3.0, 2.6, 5.4)], corner=0.3)
    return p
