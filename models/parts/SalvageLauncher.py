"""Popcorn Maker: a hopper full of grenades on top of a fat short barrel, with a crank on the side."""

from kit.bazooka import grenade, hoop, loaded, saddle, start, tube, wear
from kit.kit import box, frame
from kit.scatter import FLAT, case, pipe

GRADE = "Salvage"
MUZZLE = (0, 13.9, -2.4)
COLORS = ("#b03a2e", "#d8c9a0", "#c9943a", "#17191c", "#6d6a66")


def build():
    p = start("SalvageLauncher", 2)
    z = -2.4
    with p.group("Barrel"):
        tube(p, "Hardware", -3.0, 13.6, 3.4, z, hole=2.75, deep=7, steps=((-3.0, 3.6), (5.0, 3.4)))
        hoop(p, "Primary", 0.6, 4.4, 4.05, 3.0, z)
        hoop(p, "Accent", 5.4, 6.4, 3.8, 3.0, z)
        hoop(p, "Primary", 11.0, 13.95, 4.2, 2.8, z, edge=0.5)
        loaded(p, 2, 11.4, 2.4, z)
    with p.group("Breech"):
        case(p, "Primary", [(-13.2, 2.8, z - 3.0, z + 2.6), (-11.8, 3.8, z - 4.0, z + 3.4), (-3.4, 4.0, z - 4.2, z + 3.6), (-2.2, 3.6, z - 3.8, z + 3.4)], corner=0.4)
        hoop(p, "Hardware", -3.0, -1.4, 4.1, 3.0, z)
        pipe(p, "Hardware", -13.95, -12.8, [(0, 1.6), (0.3, 2.1), (1, 2.1)], z=z, sides=8)
    wear(p, 2)
    with p.group("Hopper"):
        rings = [[(x * w, -7.4 + y * w, h) for x, y in ((1, 0.72), (0.72, 1), (-0.72, 1), (-1, 0.72), (-1, -0.72), (-0.72, -1), (0.72, -1), (1, -0.72))] for w, h in ((2.6, z + 3.2), (4.6, z + 6.6), (4.6, z + 7.2), (4.1, z + 7.2), (4.1, z + 6.6), (2.2, z + 4.6))]
        p.loft("Secondary", FLAT, rings)
        for i, (x, y) in enumerate(((0, 0), (2.5, 0.3), (-2.5, -0.2), (1.2, 2.4), (-1.4, 2.3), (1.3, -2.4), (-1.2, -2.5))):
            grenade(p, (x * 0.8, -7.4 + y * 0.8, z + 4.2), (x, -7.4 + y, z + 9.0 - 0.25 * (i % 3)), 1.2, 2)
    with p.group("Crank"):
        p.turned("Accent", (3.6, -9.2, z - 0.4), (5.0, -9.2, z - 0.4), [(0, 1.2), (0.7, 1.2), (1, 0.9)], 6)
        p.slab("Hardware", frame((4.8, -9.2, z - 0.4), (0, 1, 0), (0, 0, 1)), box(-0.5, -2.8, 0.5, 0.7, 0.3), 0.5, 0.08)
        p.turned("Accent", (5.2, -9.2, z - 2.8), (6.9, -9.2, z - 2.8), [(0, 0.5), (1, 0.6)], 12)
    with p.group("Bearings"):
        saddle(p, -0.4, z, 3.6, 2.2)
    return p
