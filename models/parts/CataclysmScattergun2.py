"""Three barrels spin in an open cage, and a drum lies along the belly."""

import math

from kit.scatter import around, barrel, case, drum, pipe, ring, start
from kit.shell import shell

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 1.5)
COLORS = ("#7a2f4a", "#4a4650", "#e0a040", "#17191c", "#4b5056")
GLOW = "#ff5aa0"


def build():
    p = start("CataclysmScattergun2", 9, [(-11.9, 2.2, -1.0, 3.4), (-9.0, 3.6, -1.8, 4.8), (-2.4, 3.9, -2.0, 4.8), (0.4, 3.5, -1.8, 4.6)], 0.7, clips=False, hold="round")
    z = 1.5
    with p.group("Three barrels"):
        for a in (60, 180, 300):
            x, up = math.sin(math.radians(a)) * 1.6, math.cos(math.radians(a)) * 1.6 + z
            barrel(p, 11.9, 1.25, x, z=up)
            pipe(p, "Glow", 2.2, 8.2, [(0, 0.35), (1, 0.35)], -x * 1.1, 2 * z - up * 1.1 + z * 0.1, None, 8)
        pipe(p, "Glow", 0.4, 9.0, [(0, 0.75), (1, 0.75)], z=z, sides=12)
    with p.group("Cage"):
        for y, r in ((1.2, 3.4), (5.0, 3.3), (8.8, 3.2)):
            ring(p, "Primary", y, y + 1.3, r, r - 0.75, 0, z, 32, 0.2)
        for i in range(6):
            with p.placed(around(60 * i, z)):
                shell(p, "Accent", [(-1.6, 0.6, 2.75), (0.0, 5.6, 2.85), (1.6, 10.0, 2.65)], [(0.45, 0.4), (0.55, 0.45), (0.35, 0.35)], (0, 0, 1), side=(1, 0, 0))
    with p.group("Belly drum"):
        drum(p, "Secondary", (0, -8.6, -2.6), (0, 3.6, -2.6), 2.35, "Accent", 3)
        case(p, "Hardware", [(-6.6, 2.0, -2.8, 0.4), (-1.0, 2.0, -2.8, 0.4)], corner=0.25)
    return p
