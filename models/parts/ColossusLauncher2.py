"""A wide barrel stands on a drum that is bigger than the gun itself. Four pillars hold them together."""

from kit.bazooka import drum, hoop, saddle, start, tube, wear
from kit.scatter import case, flank, pipe

GRADE = "Colossus"
MUZZLE = (0, 13.9, 2.6)
COLORS = ("#6a5c3a", "#33404d", "#d0a03c", "#17191c", "#4b5056")
GLOW = "#f0b93c"


def build():
    p = start("ColossusLauncher2", 8)
    z, low = 2.6, -2.6
    with p.group("Barrel"):
        tube(p, "Hardware", -9.0, 13.6, 3.0, z, hole=2.45, deep=8)
        for y0, y1 in ((-8.0, -4.6), (4.4, 6.6), (7.2, 9.4)):
            hoop(p, "Primary", y0, y1, 3.7, 2.8, z, sides=8, edge=0.4)
        hoop(p, "Glow", 6.55, 7.25, 3.35, 2.8, z, edge=0.05)
        hoop(p, "Primary", 10.4, 13.95, 4.2, 2.4, z, sides=8, edge=0.6)
        hoop(p, "Accent", 9.6, 10.6, 3.5, 2.8, z)
        pipe(p, "Accent", -10.6, -8.8, [(0, 1.8), (0.4, 2.6), (1, 2.6)], z=z, sides=8)
    with p.group("Drum"):
        drum(p, -11.6, 2.6, low, 4.35, 6, 8, size=1.35)
        hoop(p, "Primary", -5.1, -3.9, 4.35, 3.9, low, edge=0.25)
    with p.group("Pillars"):
        for y in (-11.0, 1.4):
            for s in (1, -1):
                p.slab("Secondary", flank(s, 2.6, y, z), [(-0.9, -4.4), (0.9, -4.4), (0.9, 1.0), (0.3, 1.8), (-0.3, 1.8), (-0.9, 1.0)], 0.9, 0.18)
        case(p, "Hardware", [(-13.6, 1.6, low - 2.0, z + 1.4), (-11.4, 2.2, low - 2.6, z + 2.0)], corner=0.35)
    wear(p, 8)
    with p.group("Bearings"):
        saddle(p, -1.8, z, 3.0, 3.2)
    return p
