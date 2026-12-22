"""Three fat stubby pipes, each of a different color, that turn past one hammer."""

from kit.bazooka import around, grenade, hoop, saddle, start, tube, wear
from kit.kit import frame
from kit.scatter import pipe

GRADE = "Salvage"
MUZZLE = (0, 13.9, 0)
COLORS = ("#6f7d4a", "#a8502c", "#8d9092", "#17191c", "#6d6a66")


def build():
    p = start("SalvageLauncher3", 2)
    with p.group("Three pipes"):
        for (c, s), paint, y in zip(around(3, 90), ("Primary", "Secondary", "Accent"), (13.9, 12.8, 13.3)):
            x, h = c * 3.05, s * 3.05
            tube(p, paint, -4.6, y, 2.6, h, x, hole=2.15, deep=8)
            hoop(p, "Hardware", y - 1.6, y - 0.4, 2.9, 2.2, h, x, edge=0.25)
            grenade(p, (x, y - 8, h), (x, y - 3.4, h), 1.9, 2, 28)
    with p.group("Holders"):
        for y in (-3.4, 5.0):
            pipe(p, "Hardware", y, y + 1.5, [(0, 4.6), (0.2, 5.0), (0.8, 5.0), (1, 4.6)], z=0, sides=9)
    with p.group("Turntable"):
        pipe(p, "Primary", -9.6, -4.0, [(0, 3.6), (0.12, 4.9), (0.3, 5.3), (0.85, 5.3), (1, 4.8)], z=0)
        for y in (-8.2, -6.6):
            hoop(p, "Accent", y, y + 0.6, 5.55, 4.8)
        pipe(p, "Hardware", -13.0, -9.2, [(0, 2.6), (0.2, 3.2), (1, 3.4)], z=0, sides=8)
        pipe(p, "Accent", -13.95, -12.8, [(0, 1.2), (0.4, 1.6), (1, 1.6)], z=0, sides=6)
    wear(p, 2)
    with p.group("Hammer"):
        p.slab("Hardware", frame((-0.5, -10.6, 2.6), (0, 1, 0), (0, 0, 1)), [(-1.0, 0), (1.4, 0), (2.4, 2.6), (1.2, 3.2), (0.2, 1.8), (-1.6, 2.4), (-2.2, 1.7)], 1.0, 0.15)
    with p.group("Bearings"):
        saddle(p, 0.6, 0, 4.7, 2.0)
    return p
