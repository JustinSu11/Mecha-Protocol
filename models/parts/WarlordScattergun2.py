"""Two round drums stand on both sides like tusked shields, and curved guards run along two stacked barrels."""

import math

from kit.scatter import ring
from kit.shotgun import bearings, bore, clamp, receiver, start, wear

GRADE = "Warlord"
MUZZLE = (0, 11.9, 1.1)
COLORS = ("#6b2f1c", "#b7a68c", "#8f7a3a", "#17191c", "#4b5056")
GLOW = "#ff782d"


def build():
    p = start("WarlordScattergun2")
    top, low = 2.3, -0.1
    with p.group("Receiver"):
        receiver(p, 7, [(-11.8, 1.4, -1.0, 2.2), (-9.6, 1.9, -2.4, 3.4), (-3.4, 2.0, -2.4, 3.9), (-1.4, 1.8, -1.6, 3.7)], 0.45)
    wear(p, 7)
    with p.group("Barrels"):
        for z in (top, low):
            bore(p, "Hardware", -2.0, 11.95, 1.2, 0, z)
            ring(p, "Accent", 10.9, 11.6, 1.42, 0.95, 0, z, less=0.1)
        clamp(p, 0.0, 1.7, low - 1.5, top + 1.5, "Primary", 1.4, 0.6)
        clamp(p, 5.6, 1.6, low - 1.4, top + 1.4, "Primary", 1.2, 0.6)
    with p.group("Tusks"):
        for s in (1, -1):
            p.horn("Secondary", [(s * 1.7, -1.0, low - 1.2), (s * 2.6, 3.4, low - 1.6), (s * 2.5, 7.4, low - 0.6), (s * 1.9, 10.6, low + 1.4)], [0.75, 0.7, 0.5, 0.12], 10)
    with p.group("Drums"):
        for s in (1, -1):
            p.turned("Primary", (s * 1.8, -7.4, 0.2), (s * 3.9, -7.4, 0.2), [(0, 2.6), (0.15, 3.0), (0.85, 3.0), (1, 2.6)], 36)
            p.turned("Glow", (s * 2.7, -7.4, 0.2), (s * 3.0, -7.4, 0.2), [(0, 3.05), (1, 3.05)], 36)
            p.turned("Accent", (s * 3.8, -7.4, 0.2), (s * 4.4, -7.4, 0.2), [(0, 0.9), (0.6, 0.9), (1, 0.7)], 6)
            for i in range(8):
                a = math.tau * i / 8
                y, z = -7.4 + math.cos(a) * 1.9, 0.2 + math.sin(a) * 1.9
                p.turned("Accent", (s * 3.8, y, z), (s * 4.1, y, z), [(0, 0.5), (0.7, 0.5), (1, 0.4)], 14)
    with p.group("Bearings"):
        bearings(p, -2.2, 0.8, 1.8)
    return p
