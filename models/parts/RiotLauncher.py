"""Tear Gasser: a straight tube with a square sleeve full of holes, a slanted magazine below and a sight on top."""

from kit.bazooka import hoop, saddle, start, tube, wear
from kit.kit import box, frame
from kit.scatter import case, pipe

GRADE = "Riot"
MUZZLE = (0, 13.9, 1.6)
COLORS = ("#c9cac5", "#2f5d8c", "#c8552a", "#17191c", "#4b5056")
GLOW = "#8fe3ff"


def build():
    p = start("RiotLauncher", 4)
    z = 1.6
    with p.group("Tube"):
        tube(p, "Hardware", -11.0, 13.9, 2.5, z, hole=2.0, deep=8)
        hoop(p, "Accent", 11.8, 13.9, 3.2, 2.1, z, edge=0.35)
    with p.group("Square sleeve"):
        case(p, "Primary", [(-1.4, 3.2, z - 3.2, z + 3.2), (0.4, 3.2, z - 3.2, z + 3.2)], corner=0.25)
        case(p, "Primary", [(8.8, 3.2, z - 3.2, z + 3.2), (10.6, 3.2, z - 3.2, z + 3.2)], corner=0.25)
        for x in (1, -1):
            for h in (1, -1):
                p.slab("Primary", frame((x * 2.55 - 0.65, 0, z + h * 2.55), (0, 1, 0), (0, 0, 1)), box(0.0, -0.65, 9.2, 0.65, 0.2), 1.3, 0.15)
        for y in (2.6, 5.0, 7.4):
            hoop(p, "Primary", y - 0.5, y + 0.5, 3.15, 2.4, z, edge=0.2)
    with p.group("Body"):
        case(p, "Primary", [(-13.4, 2.2, z - 2.0, z + 2.2), (-12.0, 3.2, z - 3.0, z + 3.2), (-4.6, 3.4, z - 3.2, z + 3.4), (-3.4, 3.0, z - 3.0, z + 3.0)], corner=0.2)
        p.slab("Glow", frame((-3.45, -7.8, z + 1.6), (0, 1, 0), (0, 0, 1)), box(-3.0, -0.2, 3.0, 0.2), 6.9, 0.03)
    wear(p, 4)
    with p.group("Magazine"):
        p.slab("Secondary", frame((-2.0, 0, z), (0, 1, 0), (0, 0, 1)), [(-10.6, -2.6), (-4.8, -2.6), (-3.2, -8.3), (-9.2, -8.3)], 4.0, 0.3)
        for h in (-4.4, -6.6):
            p.slab("Hardware", frame((-2.15, 0, z + h), (0, 1, 0), (0, 0, 1)), [(-10.3 - h * 0.25 - 0.9, -0.3), (-4.1 - h * 0.25 - 0.8, -0.3), (-4.2 - h * 0.25 - 0.8, 0.3), (-10.4 - h * 0.25 - 0.9, 0.3)], 4.3, 0.08)
    with p.group("Sight"):
        case(p, "Hardware", [(-9.0, 0.7, z + 3.0, z + 4.2), (-5.4, 0.7, z + 3.0, z + 4.2)], corner=0.2)
        pipe(p, "Hardware", -9.8, -4.6, [(0, 0.7), (0.06, 0.95), (0.8, 0.95), (0.84, 1.15), (1, 1.15), (1, 0.85), (0.92, 0.85), (0.92, 0.03)], z=z + 4.5, sides=20)
        pipe(p, "Glow", -5.1, -4.9, [(0, 0.84), (1, 0.84)], z=z + 4.5, sides=20)
    with p.group("Bearings"):
        saddle(p, -2.4, z, 2.8, 2.6)
    return p
