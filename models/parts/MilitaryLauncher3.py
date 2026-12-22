"""A field gun for grenades: the barrel slides in a cradle between two recoil cylinders, and a clip of three drops in from above."""

from kit.bazooka import grenade, hoop, saddle, start, tube, wear
from kit.kit import box, frame
from kit.scatter import case, pipe

GRADE = "Military"
MUZZLE = (0, 13.9, -1.0)
COLORS = ("#4e5b62", "#7a7050", "#b8793a", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = start("MilitaryLauncher3", 5)
    z = -1.0
    with p.group("Barrel"):
        tube(p, "Hardware", -4.0, 13.9, 2.7, z, hole=2.15, deep=8, steps=((-4.0, 3.0), (3.6, 2.7)))
        hoop(p, "Primary", 8.8, 10.2, 3.5, 2.4, z, sides=8, edge=0.3)
        hoop(p, "Primary", 10.8, 12.2, 3.5, 2.4, z, sides=8, edge=0.3)
        hoop(p, "Primary", 12.6, 13.95, 3.3, 2.1, z, sides=8, edge=0.3)
    with p.group("Cradle"):
        case(p, "Primary", [(-3.0, 3.0, z - 4.6, z - 2.0), (7.0, 2.4, z - 3.8, z - 2.0)], corner=0.4)
        for x in (-3.3, 3.3):
            pipe(p, "Secondary", -5.4, 3.0, [(0, 1.15), (0.9, 1.15), (0.92, 1.4), (1, 1.4)], x, z + 1.6, sides=20)
            pipe(p, "Detail", 2.8, 7.4, [(0, 0.65), (1, 0.65)], x, z + 1.6, sides=14)
        case(p, "Hardware", [(6.6, 4.3, z + 0.5, z + 2.8), (7.8, 4.3, z + 0.5, z + 2.8)], corner=0.3)
        hoop(p, "Hardware", 6.6, 7.8, 3.3, 2.4, z)
    with p.group("Breech"):
        case(p, "Primary", [(-13.6, 2.4, z - 2.4, z + 1.8), (-12.0, 3.6, z - 3.8, z + 2.8), (-5.0, 3.8, z - 4.2, z + 3.0), (-3.6, 3.4, z - 3.8, z + 2.8)], corner=0.3)
        p.slab("Glow", frame((-3.85, -9.2, z - 1.4), (0, 1, 0), (0, 0, 1)), box(-2.4, -0.2, 2.4, 0.2), 7.7, 0.03)
    wear(p, 5)
    with p.group("Clip"):
        for s in (1, -1):
            p.slab("Hardware", frame((s * 1.55 - 0.25, 0, z), (0, 1, 0), (0, 0, 1)), [(-12.0, 2.4), (-9.4, 2.4), (-9.4, 7.6), (-10.6, 7.6), (-12.0, 6.4)], 0.5, 0.1)
        for i, h in enumerate((3.8, 6.2)):
            grenade(p, (0, -12.2, z + h), (0, -4.6, z + h), 1.2, 5)
            for x in (-2.5, 2.5) if i == 0 else ():
                grenade(p, (x, -12.2, z + h), (x, -4.6, z + h), 1.2, 5)
        case(p, "Hardware", [(-7.4, 3.8, z + 2.4, z + 3.6), (-6.6, 3.8, z + 2.4, z + 3.6)], corner=0.2)
    with p.group("Bearings"):
        saddle(p, -1.6, z, 3.0, 2.8)
    return p
