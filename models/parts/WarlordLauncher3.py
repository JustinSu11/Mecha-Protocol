"""Two round magazines stand on both sides of one thick ribbed barrel with a cut-off mouth."""

import math

from kit.bazooka import hoop, saddle, spine, start, tube, wear, wheel
from kit.scatter import FLAT, case, pipe

GRADE = "Warlord"
MUZZLE = (0, 13.9, 0)
COLORS = ("#2d4030", "#8f7a3a", "#b7a68c", "#17191c", "#4b5056")
GLOW = "#7ddc3c"


def build():
    p = start("WarlordLauncher3", 7)
    with p.group("Barrel"):
        tube(p, "Hardware", -6.0, 13.0, 2.9, 0, hole=2.4, deep=8)
        for i in range(5):
            y = -0.4 + i * 1.6
            hoop(p, "Primary", y, y + 1.05, 3.9 - i * 0.1, 2.7, sides=10, edge=0.3)
        pipe(p, "Glow", 0.2, 7.0, [(0, 3.05), (1, 3.05)], z=0)
    with p.group("Cut mouth"):
        rings = []
        for r, k in ((4.0, 0), (4.3, 0.5), (4.3, 1), (3.0, 1), (2.6, 0)):
            rings.append([(math.cos(math.tau * i / 36) * r, 8.0 + k * (4.0 + 1.9 * math.sin(math.tau * i / 36)), math.sin(math.tau * i / 36) * r) for i in range(36)])
        p.loft("Primary", FLAT, rings, caps=False)
        hoop(p, "Accent", 7.4, 8.4, 4.4, 2.7, edge=0.25)
    with p.group("Body"):
        case(p, "Primary", [(-13.8, 1.8, -2.0, 2.2), (-12.0, 2.8, -3.2, 3.8), (-8.4, 3.0, -3.4, 4.2)], corner=0.4)
        case(p, "Primary", [(-8.0, 3.0, -3.4, 4.2), (-2.6, 3.0, -3.4, 4.0)], corner=0.4)
        case(p, "Glow", [(-8.8, 2.7, -3.1, 3.9), (-7.6, 2.7, -3.1, 3.9)], corner=0.4)
        spine(p, -11.6, -1.4, 0.8, 3.8, 5.2, "Secondary", 3)
    wear(p, 7)
    with p.group("Magazines"):
        for s in (1, -1):
            wheel(p, s, 5.3, -8.4, 0.2, 4.0, 7)
    with p.group("Bearings"):
        saddle(p, -2.2, 0, 3.0, 2.4)
    return p
