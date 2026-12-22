"""Three barrels in a ring, with one big drum hanging behind them."""

import math

from kit.kit import box, frame
from kit.scatter import around, barrel, case, drum, flank, pipe, start

GRADE = "Riot"
MUZZLE = (0, 11.9, 1.4)
COLORS = ("#3c3f45", "#b8bcb8", "#c8372e", "#17191c", "#4b5056")
GLOW = "#ff7a6a"


def build():
    p = start("RiotScattergun3", 4, [(-11.4, 3.4, -1.0, 4.0), (-9.6, 4.0, -1.8, 4.7), (-1.0, 4.1, -2.0, 4.8), (0.8, 3.7, -1.6, 4.4)], 0.6, clips=False, hold="round")
    z = 1.4
    with p.group("Three barrels"):
        for a in (0, 120, 240):
            x, up = math.sin(math.radians(a)) * 1.75, math.cos(math.radians(a)) * 1.75 + z
            barrel(p, 11.9, 1.45, x, z=up)
        pipe(p, "Hardware", 0.4, 11.0, [(0, 0.8), (1, 0.6)], z=z, sides=12)
    with p.group("Clamps"):
        for y in (1.2, 5.4, 9.4):
            for a in (60, 180, 300):
                with p.placed(around(a, z)):
                    p.slab("Accent" if y > 9 else "Secondary", frame((0, y, 2.15), (1, 0, 0), (0, 1, 0)), box(-1.95, 0, 1.95, 1.4, 0.2), 0.8, 0.12)
    with p.group("Drum"):
        drum(p, "Secondary", (0, -9.2, -2.2), (0, -1.0, -2.2), 2.75)
        case(p, "Hardware", [(-7.4, 2.4, -2.6, 0.6), (-2.8, 2.4, -2.6, 0.6)], corner=0.2)
    with p.group("Feed"):
        case(p, "Secondary", [(-1.4, 1.5, -2.8, -0.4), (2.6, 1.2, -1.6, 0.0)], corner=0.35)
    with p.group("Light"):
        for s in (1, -1):
            p.slab("Glow", flank(s, 3.9, -8.2, 2.4), box(-1.4, -0.2, 1.4, 0.2), 0.35, 0.04)
    return p
