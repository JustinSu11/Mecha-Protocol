"""Two bores in one thick wall: a flat ram face in front of a low, wide housing."""

from kit.kit import box
from kit.scatter import barrel, case, flank, ring, start

GRADE = "Siege"
MUZZLE = (0, 11.9, -0.2)
COLORS = ("#6d5f45", "#8c3a2c", "#9aa0a0", "#17191c", "#4b5056")
GLOW = "#ffd86b"


def build():
    p = start("SiegeScattergun2", 6, [(-11.9, 4.2, -3.6, 1.6), (-9.0, 4.8, -4.4, 3.2), (-1.0, 4.8, -4.4, 3.6), (1.6, 4.6, -3.8, 3.2)], 0.4, clips=False, hold="fork")
    z = -0.2
    with p.group("Two barrels"):
        for s in (1, -1):
            barrel(p, 11.9, 2.35, s * 2.75, z=z)
    with p.group("Ram face"):
        for s in (1, -1):
            for a, b, w in ((7.6, 9.4, 0), (9.7, 11.5, 0.15)):
                ring(p, "Primary", a, b, 3.05 + w, 2.3, s * 2.75, z, 8, 0.35)
        for up in (z + 3.0, z - 3.0):
            case(p, "Primary", [(7.6, 4.2, up - 0.9, up + 0.9), (11.3, 4.6, up - 1.1, up + 1.1)], corner=0.45)
    with p.group("Side guards"):
        for s in (1, -1):
            p.slab("Secondary", flank(s, 4.9, 7.0, z), box(-4.4, -1.1, 4.2, 1.1, 0.7), 0.95, 0.15)
    with p.group("Wedge"):
        case(p, "Hardware", [(1.0, 1.6, z + 0.6, z + 3.4), (7.8, 1.2, z + 0.9, z + 2.9)], corner=0.4)
    with p.group("Hoist"):
        for y in (-7.2, -4.2):
            case(p, "Hardware", [(y, 1.0, 2.8, 4.9), (y + 0.8, 1.0, 2.8, 4.9)], corner=0.35)
        p.turned("Accent", (0, -7.6, 4.2), (0, -3.0, 4.2), [(0, 0.4), (0.05, 0.55), (0.95, 0.55), (1, 0.4)], 14)
    with p.group("Light"):
        for s in (1, -1):
            p.slab("Glow", flank(s, 4.65, -8.4, 0.8), box(-1.3, -0.2, 1.3, 0.2), 0.35, 0.04)
    return p
