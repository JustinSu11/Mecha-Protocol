"""A square block of steel with a hole in it: the widest mouth of its rarity, held by four bolts as thick as an arm."""

from kit.bazooka import around, hoop, loaded, roof, saddle, start, wear
from kit.kit import box, frame
from kit.scatter import case, pipe

GRADE = "Siege"
MUZZLE = (0, 13.9, 0)
COLORS = ("#56636f", "#9a3328", "#b0a48a", "#17191c", "#4b5056")
GLOW = "#ffd257"


def build():
    p = start("SiegeLauncher2", 6)
    with p.group("Block"):
        case(p, "Primary", [(-6.0, 4.4, -4.4, 4.4), (-4.4, 5.0, -5.0, 5.0), (0.0, 5.0, -5.0, 5.0)], corner=0.3)
        pipe(p, "Hardware", -1.0, 11.0, [(0, 4.3), (1, 4.3), (1, 3.7), (0.35, 3.7), (0.35, 0.03)], z=0)
        for y0, y1, w in ((0.6, 4.2, 5.0), (4.8, 8.4, 5.0)):
            hoop(p, "Primary", y0, y1, w * 1.08, 4.0, sides=4 * 2, edge=0.35)
        hoop(p, "Primary", 9.0, 13.95, 5.9, 3.65, sides=8, edge=0.7)
        hoop(p, "Accent", 13.2, 14.0, 4.6, 3.62, edge=0.2)
        loaded(p, 6, 12.2, 3.3, 0, 7.4)
    with p.group("Bolts"):
        for c, s in around(4, 45):
            x, z = c * 6.1, s * 6.1
            pipe(p, "Accent", -5.6, 12.0, [(0, 0.7), (1, 0.7)], x, z, sides=16)
            pipe(p, "Hardware", 12.0, 13.4, [(0, 1.1), (0.7, 1.1), (1, 0.8)], x, z, sides=6)
            pipe(p, "Hardware", -6.4, -5.2, [(0, 0.8), (0.3, 1.1), (1, 1.1)], x, z, sides=6)
    with p.group("Back"):
        case(p, "Secondary", [(-13.4, 2.6, -2.6, 2.6), (-11.8, 3.8, -3.8, 3.4), (-7.0, 4.2, -4.2, 3.6), (-5.4, 4.0, -4.0, 3.6)], corner=0.3)
        p.slab("Glow", frame((-4.15, -8.6, -1.0), (0, 1, 0), (0, 0, 1)), box(-1.8, -0.2, 1.8, 0.2), 8.3, 0.03)
        pipe(p, "Hardware", -13.95, -13.0, [(0, 1.4), (0.4, 1.8), (1, 1.8)], z=0, sides=6)
    wear(p, 6)
    with p.group("Bearings"):
        saddle(p, -2.6, 0, 4.7, 2.2, 8)
    with p.group("Grenades"):
        roof(p, 6, (-11.6, -9.2), 4.9, 1.15, 6.4)
    return p
