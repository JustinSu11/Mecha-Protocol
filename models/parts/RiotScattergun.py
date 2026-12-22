"""Dispersal Order: a square barrel jacket over two drums that hang side by side."""

from kit.kit import box
from kit.scatter import band, barrel, case, flank, pipe, start

GRADE = "Riot"
MUZZLE = (0, 11.9, 1.9)
COLORS = ("#c9cac5", "#5f7183", "#c8552a", "#17191c", "#4b5056")
GLOW = "#6fb4ff"


def build():
    p = start("RiotScattergun", 4, [(-11.9, 4.0, -1.8, 3.4), (-11.0, 4.4, -2.4, 4.2), (-1.0, 4.4, -2.4, 4.9), (0.6, 4.0, -1.8, 4.6)], 0.25, clips=False)
    z = 1.9
    with p.group("Barrel"):
        barrel(p, 11.9, 1.95, z=z, floor=0.88)
    with p.group("Jacket"):
        case(p, "Primary", [(1.6, 2.85, z - 2.6, z + 2.75), (9.6, 2.55, z - 2.3, z + 2.45)], corner=0.3)
        for s in (1, -1):
            for i in range(3):
                p.slab("Hardware", flank(s, 2.62, 3.7 + i * 2.1, z), box(-0.65, -1.0, 0.65, 1.0, 0.3), 0.22, 0.05)
    with p.group("Collar"):
        band(p, 0.7, 2.0, 3.5, z - 3.2, z + 3.05, corner=0.3)
        band(p, 9.2, 10.5, 2.8, z - 2.55, z + 2.7, corner=0.3)
    with p.group("Vents"):
        for s in (1, -1):
            for i in range(4):
                p.slab("Hardware", flank(s, 4.25, -10.2 + i * 1.2, 0.9), box(-0.35, -1.9, 0.35, 1.9, 0.2), 0.35, 0.06)
            p.slab("Glow", flank(s, 4.3, -8.4, -1.6), box(-2.0, -0.2, 2.0, 0.2), 0.3, 0.04)
    with p.group("Two drums"):
        for x in (-2.55, 2.55):
            pipe(p, "Secondary", 2.2, 8.0, [(0, 1.4), (0.03, 2.1), (0.08, 2.35), (0.3, 2.35), (0.33, 2.1), (0.42, 2.1), (0.45, 2.35), (0.7, 2.35), (0.73, 2.1), (0.82, 2.1), (0.85, 2.35), (0.94, 2.35), (0.98, 2.1), (1, 1.3)], x, -2.6, sides=28)
            pipe(p, "Accent", 7.8, 8.5, [(0, 1.0), (0.7, 1.0), (1, 0.8)], x, -2.6, sides=6)
        band(p, 3.4, 6.8, 1.5, -3.6, 0.2, "Hardware")
    return p
