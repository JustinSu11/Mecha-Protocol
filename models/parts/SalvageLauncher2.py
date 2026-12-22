"""One barrel wrapped in a cooling coil, over a drum with six grenades."""

from kit.bazooka import drum, hoop, saddle, start, tube, wear
from kit.scatter import case

GRADE = "Salvage"
MUZZLE = (0, 13.9, 2.0)
COLORS = ("#4d7a78", "#b9552e", "#c2a04a", "#17191c", "#6d6a66")


def build():
    p = start("SalvageLauncher2", 2)
    z = 2.0
    with p.group("Barrel"):
        tube(p, "Hardware", -7.0, 13.9, 2.7, z, hole=2.1, deep=7, steps=((-7.0, 2.9), (10.2, 3.4)))
        for i in range(8):
            y = 1.6 + i * 0.95
            hoop(p, "Accent", y, y + 0.6, 3.4, 2.4, z, edge=0.25)
        hoop(p, "Primary", 9.6, 10.6, 3.8, 2.6, z)
        hoop(p, "Primary", 12.4, 13.9, 3.8, 2.2, z, edge=0.4)
    with p.group("Body"):
        case(p, "Primary", [(-13.6, 2.0, z - 1.2, z + 2.4), (-12.0, 3.0, z - 2.0, z + 3.4), (-5.6, 3.2, z - 2.0, z + 3.7), (-4.2, 2.9, z - 2.0, z + 3.3)], corner=0.45)
        case(p, "Hardware", [(-12.6, 1.6, z - 8.6, z - 1.4), (-11.4, 1.6, z - 8.6, z - 1.4)], corner=0.3)
        case(p, "Hardware", [(-1.8, 1.6, z - 6.0, z - 1.6), (-0.6, 1.6, z - 6.0, z - 1.6)], corner=0.3)
        hoop(p, "Hardware", 0.4, 1.4, 3.6, 2.5, z)
    wear(p, 2)
    with p.group("Drum"):
        drum(p, -11.2, -2.0, z - 5.1, 3.85, 6, 2)
    with p.group("Bearings"):
        saddle(p, -2.2, z, 3.0, 2.6)
    return p
