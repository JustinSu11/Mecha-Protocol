"""A flat pan magazine lies on top of a slim finned barrel."""

import math

from kit.kit import box, frame
from kit.scatter import barrel, case, flank, ring, start

GRADE = "Riot"
MUZZLE = (0, 11.9, -1.2)
COLORS = ("#2f5d8c", "#d9dbd6", "#e0b23a", "#17191c", "#4b5056")
GLOW = "#6fb4ff"


def build():
    p = start("RiotScattergun2", 4, [(-11.9, 3.0, -3.4, 0.4), (-10.0, 3.8, -4.2, 1.4), (-1.6, 4.0, -4.4, 1.6), (0.8, 3.2, -3.6, 1.0)], 0.35, clips=False, hold="fork")
    z = -1.2
    with p.group("Barrel"):
        barrel(p, 11.9, 1.7, z=z)
        for i in range(6):
            ring(p, "Secondary", 1.6 + i * 1.25, 2.3 + i * 1.25, 2.6, 1.65, 0, z, less=0.15)
    with p.group("Muzzle"):
        ring(p, "Accent", 9.6, 11.4, 2.5, 1.65, 0, z, 8, 0.3)
    with p.group("Pan magazine"):
        p.turned("Secondary", (0, -4.6, 1.8), (0, -4.6, 4.6), [(0, 3.2), (0.1, 4.6), (0.35, 4.85), (0.7, 4.85), (0.85, 4.5), (1, 3.4)], 36)
        p.turned("Accent", (0, -4.6, 4.3), (0, -4.6, 4.95), [(0, 1.6), (0.7, 1.6), (1, 1.3)], 6)
        p.turned("Hardware", (0, -4.6, 0.8), (0, -4.6, 2.2), [(0, 2.6), (1, 2.6)], 20)
        for i in range(8):
            a = math.tau * i / 8
            p.slab("Hardware", frame((math.cos(a) * 3.1, -4.6 + math.sin(a) * 3.1, 4.3), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)), box(-0.85, -0.3, 0.85, 0.3, 0.12), 0.35, 0.05)
    with p.group("Under rail"):
        case(p, "Primary", [(0.6, 1.5, z - 3.5, z - 1.4), (6.8, 1.2, z - 2.9, z - 1.4)], corner=0.4)
    with p.group("Light"):
        for s in (1, -1):
            p.slab("Glow", flank(s, 3.75, -8.6, -1.4), box(-1.5, -0.2, 1.5, 0.2), 0.35, 0.04)
    return p
