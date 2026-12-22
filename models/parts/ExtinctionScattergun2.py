"""Two barrels side by side break out of a block of floating stone with fire in its cracks."""

import random

from kit.kit import frame
from kit.scatter import case, ring
from kit.shotgun import bearings, bore, clamp, saddle, start

GRADE = "Extinction"
MUZZLE = (0, 11.9, 1.0)
COLORS = ("#4a4440", "#c4522a", "#8e8377", "#17191c", "#4b5056")
GLOW = "#ffd2aa"


def build():
    p = start("ExtinctionScattergun2")
    z = 1.0
    with p.group("Barrels"):
        for x in (-1.5, 1.5):
            bore(p, "Hardware", -4.0, 11.95, 1.35, x, z)
            ring(p, "Accent", 10.7, 11.5, 1.55, 1.05, x, z, 8, 0.12)
        clamp(p, 5.2, 3.0, z - 1.6, z + 1.6, "Accent", 1.1, 0.5)
    with p.group("Stone"):
        case(p, "Glow", [(-10.6, 1.8, -1.4, 2.4), (-5.0, 2.9, -2.6, 3.4), (1.8, 2.9, -1.6, 2.6)], corner=0.6)
        dice = random.Random(4)
        for y, w, low, high in ((-11.2, 1.6, -1.2, 2.2), (-8.6, 2.5, -2.4, 3.2), (-5.8, 3.0, -3.0, 3.9), (-3.0, 3.2, -2.8, 3.8), (-0.4, 3.1, -2.2, 3.2), (2.0, 2.9, -1.4, 2.7)):
            for sx in (1, -1):
                for lo, hi in ((low, (low + high) / 2 - 0.18), ((low + high) / 2 + 0.18, high)):
                    long, j = 2.0 + dice.uniform(-0.3, 0.3), dice.uniform(-0.25, 0.25)
                    outline = [(y + j, lo), (y + long + j, lo + dice.uniform(0, 0.4)), (y + long + dice.uniform(-0.2, 0.3), hi), (y + dice.uniform(-0.1, 0.4), hi - dice.uniform(0, 0.4))]
                    p.slab("Primary", frame((0.2 if sx > 0 else -0.2 - w, 0, 0), (0, 1, 0), (0, 0, 1)), outline, w, 0.3)
    with p.group("Bearings"):
        bearings(p, -3.4, 0.4, 2.8)
    with p.group("Shells"):
        saddle(p, 2.9, -9.2, 3, 0.2, 1.45, 10)
    return p
