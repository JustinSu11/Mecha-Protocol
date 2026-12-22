"""Paint Can: a gunpowder cannon from the scrapyard. A cast barrel that gets thinner in steps, with hoops, a knob at the back and
a swollen mouth black with soot."""

from kit.bazooka import grenade, hoop, saddle, start, tube, wear
from kit.kit import frame
from kit.scatter import case, pipe

GRADE = "Junk"
MUZZLE = (0, 13.9, -0.6)
COLORS = ("#8a4a2c", "#5f7f62", "#c2913d", "#17191c", "#6d6a66")


def build():
    p = start("JunkLauncher", 1)
    z = -0.6
    with p.group("Barrel"):
        pipe(p, "Primary", -11.8, 8.2, [(0, 1.6), (0.03, 3.0), (0.07, 3.9), (0.1, 4.1), (0.3, 4.05), (0.31, 3.6), (0.62, 3.3), (0.63, 2.95), (1, 2.65), (1, 2.0), (0.7, 2.0), (0.7, 0.03)], z=z, sides=36)
    with p.group("Mouth"):
        tube(p, "Hardware", 7.6, 13.9, 2.7, z, steps=((7.6, 2.75), (10.6, 2.95), (11.5, 3.5), (12.6, 3.85)), hole=2.5, deep=5.8)
    with p.group("Hoops"):
        for y, r in ((-9.6, 4.4), (-6.0, 4.35), (0.6, 3.55), (4.6, 3.1)):
            hoop(p, "Accent" if y in (-6.0, 4.6) else "Hardware", y, y + 0.9, r, r - 0.8, z)
    with p.group("Patch"):
        hoop(p, "Secondary", 1.7, 4.4, 3.38, 2.6, z)
        for s in (1, -1):
            for y in (2.1, 4.0):
                for h in (-1.2, 0, 1.2):
                    x = (3.38**2 - h * h) ** 0.5
                    p.turned("Hardware", (s * (x - 0.1), y, z + h), (s * (x + 0.2), y, z + h), [(0, 0.26), (0.6, 0.26), (1, 0.12)], 10)
    wear(p, 1)
    with p.group("Knob"):
        pipe(p, "Hardware", -13.95, -11.4, [(0, 0.5), (0.12, 1.2), (0.3, 1.45), (0.5, 1.2), (0.62, 0.8), (0.75, 0.8), (0.8, 1.9), (1, 2.1)], z=z, sides=24)
    with p.group("Fuse"):
        p.slab("Hardware", frame((-0.45, -10.4, z + 4.0), (0, 1, 0), (0, 0, 1)), [(-1.0, -0.4), (1.2, -0.4), (0.9, 0.9), (-0.2, 1.3), (-1.2, 2.3), (-1.7, 2.0), (-0.9, 0.8)], 0.9, 0.12)
        p.turned("Accent", (0, -8.3, z + 3.8), (0, -8.3, z + 5.0), [(0, 0.8), (0.7, 0.8), (1, 0.55)], 16)
    with p.group("Bearings"):
        saddle(p, -2.6, z, 3.75, 3.4)
    with p.group("Grenades"):
        for x in (-1.35, 1.35):
            grenade(p, (x, -5.4, z + 5.1), (x, 0.0, z + 4.9), 1.15, 1)
        for y in (-4.3, -1.9):
            case(p, "Hardware", [(y, 2.75, z + 3.3, z + 5.0), (y + 0.7, 2.75, z + 3.3, z + 5.0)], corner=0.3)
    return p
