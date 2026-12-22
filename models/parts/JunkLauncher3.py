"""A plain steam pipe with a round far too big for it stuck in the end. Two spare rounds are strapped on top."""

from kit.bazooka import around, fin, grenade, hoop, saddle, start, tube, wear
from kit.scatter import case, pipe

GRADE = "Junk"
MUZZLE = (0, 13.9, -1.4)
COLORS = ("#7c7a45", "#a84a2a", "#b9b3a2", "#17191c", "#6d6a66")


def build():
    p = start("JunkLauncher3", 1)
    z = -1.4
    with p.group("Pipe"):
        tube(p, "Primary", -11.0, 5.6, 2.5, z, hole=1.9, deep=3)
        for y in (-9.6, -3.4, 2.6):
            hoop(p, "Accent", y, y + 1.4, 3.1, 1.8, z, sides=8, edge=0.25)
        hoop(p, "Secondary", -1.6, 2.0, 2.85, 2.2, z)
    with p.group("Funnel at the back"):
        pipe(p, "Hardware", -13.95, -10.2, [(0, 3.7), (0.06, 3.8), (0.7, 2.6), (1, 2.6), (1, 1.8), (0.7, 1.8), (0.1, 3.2), (0, 3.3)], z=z)
        pipe(p, "Hardware", -11.6, -10.6, [(0, 0.03), (0, 2.0), (1, 2.0)], z=z)
    with p.group("Big round"):
        pipe(p, "Hardware", 4.0, 7.6, [(0, 1.8), (0.6, 1.8), (1, 3.0)], z=z)
        pipe(p, "Secondary", 6.8, 13.9, [(0, 2.6), (0.08, 3.6), (0.16, 4.2), (0.5, 4.2), (0.72, 3.5), (0.88, 2.2), (0.93, 1.2), (0.94, 0.9), (1, 0.7)], z=z)
        hoop(p, "Accent", 8.6, 9.6, 4.35, 3.8, z)
        for c, s in around(4, 45):
            fin(p, "Accent", c, s, 5.6, z, 1.7, [(-1.4, 0), (1.6, 0), (1.9, 1.6), (0.4, 2.2), (-1.4, 2.2)], 0.4)
    wear(p, 1)
    with p.group("Bearings"):
        saddle(p, -6.6, z, 2.5, 3.6)
    with p.group("Spare rounds"):
        for x in (-1.6, 1.6):
            grenade(p, (x, -8.6, z + 4.6), (x, -1.8, z + 4.4), 1.4, 1)
        for y in (-7.8, -4.0):
            case(p, "Hardware", [(y, 3.3, z + 2.2, z + 4.5), (y + 0.8, 3.3, z + 2.2, z + 4.5)], corner=0.3)
    return p
