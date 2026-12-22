"""Scrap Lobber: a square breech with a short ribbed barrel, and a belt of fat grenades that climbs out of an ammo can."""

from kit.kit import box, frame
from kit.scatter import case, flank, pipe
from kit.splash import grenade, jacket, start, tube, wear, yoke

GRADE = "Junk"
MUZZLE = (0, 13.9, -0.6)
COLORS = ("#7f8f6a", "#a4532f", "#c49a45", "#17191c", "#4b5056")


def build():
    p = start("JunkLauncher", 1)
    z = -0.6
    with p.group("Breech"):
        jacket(p, 1, [(-13.4, 3.0, z - 3.0, z + 2.6), (-12.4, 3.6, z - 3.7, z + 3.2), (-0.4, 3.6, z - 3.7, z + 3.2), (0.6, 3.2, z - 3.3, z + 2.8)], 0.22)
    with p.group("Front plate"):
        case(p, "Primary", [(0.2, 4.9, z - 4.9, z + 4.7), (1.5, 4.9, z - 4.9, z + 4.7), (4.2, 3.2, z - 3.2, z + 3.2)], corner=0.4)
    wear(p, 1)
    with p.group("Barrel"):
        tube(p, "Hardware", 3.0, 12.2, 2.6, 2.05, z, deep=4.0)
        pipe(p, "Hardware", 10.6, 13.95, [(0, 2.7), (0.3, 3.2), (0.62, 4.3), (0.94, 4.3), (1, 4.0), (1, 3.3), (0.35, 2.3), (0, 2.3)], z=z, sides=32)
        pipe(p, "Secondary", 10.4, 11.2, [(0, 2.8), (0.2, 3.3), (0.8, 3.3), (1, 3.0), (1, 2.5), (0, 2.5)], z=z, sides=28)
    with p.group("Cooling ribs"):
        for i in range(5):
            y = 4.9 + i * 1.2
            pipe(p, "Detail", y, y + 0.6, [(0, 2.9), (0.15, 3.25), (0.85, 3.25), (1, 2.9), (1, 2.5), (0, 2.5)], z=z, sides=28)
    with p.group("Bearings"):
        yoke(p, 3.4, z)
    with p.group("Ammo can"):
        p.slab("Secondary", flank(-1, 3.4, -8.9, z - 2.2), box(-3.5, -3.0, 3.5, 2.4, 0.35), 3.4, 0.2)
        for y in (-11.2, -6.6):
            p.slab("Hardware", flank(-1, 6.5, y, z - 2.2), box(-0.4, -3.1, 0.4, 2.5, 0.1), 0.5, 0.06)
    with p.group("Belt"):
        for x, up in ((-5.3, 0.3), (-5.2, 2.9), (-3.4, 4.7), (-0.8, 4.55)):
            grenade(p, (x, -12.0, z + up), (x, -5.0, z + up), 1.22, 1)
        for y in (-10.6, -8.8):
            p.hose([(-5.3, y, z - 0.6), (-6.2, y, z + 2.0), (-4.7, y, z + 5.6), (-1.6, y, z + 5.9), (1.0, y, z + 4.4)], 0.32, "Hardware")
    with p.group("Feed cover"):
        p.slab("Primary", frame((1.9, -8.5, z + 2.9), (0, 1, 0), (0, 0, 1)), box(-4.4, 0, 4.4, 2.7, 0.6), 3.0, 0.2)
        p.slab("Hardware", frame((1.9, -8.5, z + 5.4), (0, 1, 0), (0, 0, 1)), box(-1.6, 0, 1.6, 0.8, 0.25), 0.9, 0.1)
    with p.group("Back plate"):
        p.slab("Hardware", frame((0, -12.9, z - 0.2), (1, 0, 0), (0, 0, 1)), box(-2.2, -2.0, 2.2, 2.0, 0.4), 1.0, 0.15)
    return p
