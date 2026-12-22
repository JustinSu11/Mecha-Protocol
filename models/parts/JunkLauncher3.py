"""A piece of sewer pipe with a bolted flange as its mouth, so wide that you see the grenade in it. Two truck springs take the kick."""

from kit.bazooka import around, hoop, loaded, roof, saddle, start, wear
from kit.scatter import case, pipe

GRADE = "Junk"
MUZZLE = (0, 13.9, -1.0)
COLORS = ("#7c7a45", "#a84a2a", "#b9b3a2", "#17191c", "#6d6a66")


def build():
    p = start("JunkLauncher3", 1)
    z = -1.0
    with p.group("Pipe"):
        pipe(p, "Primary", -5.0, 12.4, [(0, 3.4), (0.03, 3.8), (0.3, 3.8), (0.34, 4.4), (1, 4.4), (1, 3.7), (0.42, 3.7), (0.42, 0.03)], z=z)
        hoop(p, "Secondary", 3.4, 6.4, 4.65, 4.0, z)
        for c, s in around(10):
            for y in (3.8, 6.0):
                p.turned("Hardware", (c * 4.55, y, z + s * 4.55), (c * 4.9, y, z + s * 4.9), [(0, 0.3), (0.6, 0.3), (1, 0.15)], 10)
    with p.group("Flange"):
        hoop(p, "Primary", 9.6, 11.2, 5.9, 4.0, z, edge=0.3)
        hoop(p, "Accent", 11.6, 13.4, 5.9, 3.62, z, edge=0.3)
        for c, s in around(8, 22.5):
            pipe(p, "Hardware", 9.0, 13.95, [(0, 0.45), (0.08, 0.62), (0.2, 0.62), (0.21, 0.32), (0.82, 0.32), (0.83, 0.62), (0.94, 0.62), (1, 0.4)], c * 5.15, z + s * 5.15, sides=6)
    with p.group("Loaded"):
        loaded(p, 1, 10.4, 3.0, z, 6.4)
    with p.group("Breech"):
        case(p, "Secondary", [(-11.6, 2.4, z - 2.4, z + 2.2), (-10.4, 3.2, z - 3.3, z + 3.0), (-6.0, 3.5, z - 3.6, z + 3.4), (-4.6, 3.3, z - 3.4, z + 3.2)], corner=0.3)
        pipe(p, "Hardware", -13.95, -11.2, [(0, 1.2), (0.2, 1.7), (0.5, 1.7), (0.55, 1.1), (0.8, 1.1), (0.85, 2.0), (1, 2.0)], z=z, sides=8)
        case(p, "Accent", [(-9.2, 3.6, z - 3.75, z + 3.5), (-8.2, 3.65, z - 3.8, z + 3.55)], corner=0.3)
    wear(p, 1)
    with p.group("Truck springs"):
        for x in (4.4, -4.4):
            pipe(p, "Hardware", -12.4, -4.2, [(0, 0.55), (1, 0.55)], x, z - 1.6, sides=14)
            for i in range(6):
                hoop(p, "Accent", -11.6 + i * 1.15, -11.6 + i * 1.15 + 0.6, 1.25, 0.5, z - 1.6, x, 20, 0.25)
            pipe(p, "Hardware", -4.8, -3.2, [(0, 1.3), (0.7, 1.3), (1, 1.0)], x, z - 1.6, sides=8)
        case(p, "Hardware", [(-13.0, 5.4, z - 2.5, z - 0.7), (-12.0, 5.4, z - 2.5, z - 0.7)], corner=0.3)
    with p.group("Bearings"):
        saddle(p, -1.6, z, 3.9, 2.8)
    with p.group("Grenades"):
        roof(p, 1, (-10.2, -7.8, -5.4), z + 4.9, 1.1, 6.6)
    return p
