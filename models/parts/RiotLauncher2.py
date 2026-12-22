"""A pump launcher: a fat barrel over a fat tube of grenades, with a big ribbed slide."""

from kit.bazooka import grenade, hoop, saddle, start, tube, wear
from kit.kit import box
from kit.scatter import case, flank, pipe

GRADE = "Riot"
MUZZLE = (0, 13.9, 1.8)
COLORS = ("#2f3f55", "#d9dbd6", "#e0b23a", "#17191c", "#4b5056")
GLOW = "#ffd27a"


def build():
    p = start("RiotLauncher2", 4)
    z, low = 1.8, -3.0
    with p.group("Barrel"):
        tube(p, "Hardware", -6.0, 13.9, 2.7, z, hole=2.15, deep=8)
        hoop(p, "Accent", 11.4, 13.0, 3.15, 2.3, z, edge=0.3)
        hoop(p, "Primary", 0.0, 4.6, 3.05, 2.5, z)
    with p.group("Tube of grenades"):
        pipe(p, "Hardware", -6.0, 10.6, [(0, 2.0), (1, 2.0)], z=low)
        pipe(p, "Accent", 10.4, 11.6, [(0, 2.3), (0.6, 2.3), (1, 1.8)], z=low, sides=8)
        case(p, "Hardware", [(8.6, 2.4, low - 2.3, z + 1.0), (10.0, 2.4, low - 2.3, z + 1.0)], corner=0.5)
    with p.group("Slide"):
        for i in range(5):
            y = 0.2 + i * 1.6
            case(p, "Secondary", [(y, 2.9, low - 2.7, low + 2.3), (y + 1.15, 2.7, low - 2.55, low + 2.3)], corner=0.5)
        case(p, "Hardware", [(0.3, 2.45, low - 2.3, low + 2.0), (7.6, 2.4, low - 2.3, low + 2.0)], corner=0.5)
    with p.group("Body"):
        case(p, "Primary", [(-13.8, 2.0, -2.0, z + 1.4), (-11.6, 3.2, -4.8, z + 2.8), (-4.6, 3.5, -5.6, z + 3.5), (-2.8, 3.2, -5.4, z + 3.1)], corner=0.4)
        for s in (1, -1):
            p.slab("Hardware", flank(s, 3.35, -7.4, 1.4), box(-2.8, -1.25, 2.8, 1.25, 0.4), 0.4, 0.06)
            grenade(p, (s * 3.4, -9.8, 1.4), (s * 3.4, -5.0, 1.4), 0.95, 4)
            p.slab("Glow", flank(s, 3.35, -8.0, -1.0), box(-2.4, -0.2, 2.4, 0.2), 0.3, 0.03)
    wear(p, 4)
    with p.group("Bearings"):
        saddle(p, -1.6, z, 3.0, 2.4)
    return p
