"""A heavy barrel on three recoil rods, with a muzzle brake as big as an engine block."""

from kit.bazooka import around, hoop, loaded, saddle, start, tray, tube, wear
from kit.kit import box, frame
from kit.scatter import case, flank, pipe

GRADE = "Siege"
MUZZLE = (0, 13.9, 0.4)
COLORS = ("#4a5240", "#a7793a", "#7c2f28", "#17191c", "#4b5056")
GLOW = "#ffd257"


def build():
    p = start("SiegeLauncher3", 6)
    z = 0.4
    with p.group("Barrel"):
        tube(p, "Hardware", -5.0, 11.0, 3.3, z, hole=2.7, deep=5, steps=((-5.0, 3.7), (2.0, 3.3)))
    with p.group("Muzzle brake"):
        for y0, y1, r in ((6.4, 8.0, 5.0), (8.8, 10.4, 5.2), (11.2, 13.95, 5.4)):
            hoop(p, "Primary", y0, y1, r, 2.8 if y1 < 11 else 3.3, z, sides=8, edge=0.45)
        for c, s in around(4, 0):
            p.slab("Accent", frame((c * 4.1 + s * 1.1, 0, z + s * 4.1 - c * 1.1), (0, 1, 0), (c, 0, s)), box(6.6, 0, 13.4, 1.6, 0.4), 2.2, 0.15)
        loaded(p, 6, 12.4, 2.6, z)
    with p.group("Rods"):
        for c, s in around(3, 90):
            x, h = c * 4.6, z + s * 4.6
            pipe(p, "Secondary", -6.4, 1.6, [(0, 1.0), (0.05, 1.25), (0.9, 1.25), (1, 1.0)], x, h, sides=20)
            pipe(p, "Detail", 1.2, 6.8, [(0, 0.7), (1, 0.7)], x, h, sides=14)
        for y in (-5.6, 0.0):
            hoop(p, "Hardware", y, y + 1.2, 4.7, 3.3, z, sides=12, edge=0.25)
    with p.group("Breech"):
        case(p, "Primary", [(-13.6, 2.6, z - 2.8, z + 2.6), (-11.6, 4.2, z - 4.2, z + 4.0), (-7.4, 4.4, z - 4.4, z + 4.3), (-6.0, 4.0, z - 4.0, z + 4.0)], corner=0.45)
        for s in (1, -1):
            p.slab("Glow", flank(s, 4.3, -9.4, z + 1.4), box(-1.6, -0.2, 1.6, 0.2), 0.3, 0.03)
    wear(p, 6)
    with p.group("Bearings"):
        saddle(p, -2.6, z, 3.7, 2.4)
    with p.group("Grenades"):
        tray(p, 6, 5.1, (-11.4, -9.1), z - 2.4, 1.1, 4.4)
    return p
