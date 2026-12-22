"""Shrapnel Storm: a giant revolver. Its six chambers turn under a finned barrel."""

import math

from kit.scatter import band, barrel, case, pipe, start

GRADE = "Cataclysm"
MUZZLE = (0, 11.9, 2.4)
COLORS = ("#24474a", "#4a4c50", "#a8482f", "#17191c", "#4b5056")
GLOW = "#5fe6ff"


def build():
    p = start("CataclysmScattergun", 9, [(-11.9, 3.0, -3.4, 2.0), (-10.0, 3.9, -4.4, 4.2), (-3.0, 4.2, -4.6, 4.8), (0.2, 3.6, -4.4, 4.8)], 0.8, clips=False)
    z, low = 2.4, -1.55
    with p.group("Intake"):
        pipe(p, "Hardware", -11.95, -9.6, [(0, 2.5), (0.1, 2.8), (0.5, 2.8), (0.6, 2.5), (1, 2.5)], z=0, sides=28)
        for s in (1, -1):
            p.turned("Hardware", (s * 3.0, -7.4, 0.2), (s * 4.7, -7.4, 0.2), [(0, 2.1), (0.7, 2.1), (0.8, 1.9), (1, 1.9), (1, 1.5), (0.8, 1.4), (0.8, 0.03)], 24)
            p.turned("Accent", (s * 4.2, -7.4, 0.2), (s * 4.95, -7.4, 0.2), [(0, 0.8), (0.8, 0.8), (1, 0.6)], 6)
    with p.group("Barrel"):
        barrel(p, 11.9, 1.85, z=z)
    with p.group("Fins"):
        steps = [(0, 1.8)]
        for i in range(5):
            steps += [(0.02 + i * 0.2, 1.8), (0.03 + i * 0.2, 2.45), (0.13 + i * 0.2, 2.45), (0.14 + i * 0.2, 1.8)]
        pipe(p, "Primary", 7.4, 11.2, [*steps, (1, 1.8), (0, 1.8)], z=z)
    with p.group("Cylinder"):
        pipe(p, "Primary", 0.9, 7.0, [(0, 2.2), (0.02, 2.9), (0.07, 3.2), (0.9, 3.2), (0.96, 3.0), (1, 2.6)], z=low, sides=36)
        for i in range(6):
            a = math.tau * i / 6
            x, up = math.cos(a) * 2.0, math.sin(a) * 2.0 + low
            pipe(p, "Accent", 6.7, 7.45, [(0, 0.82), (0.7, 0.82), (1, 0.7), (1, 0.5), (0.5, 0.5), (0.5, 0.03)], x, up, sides=16)
            x, up = math.cos(a) * 3.12, math.sin(a) * 3.12 + low
            pipe(p, "Glow", 2.0, 5.9, [(0, 0.28), (1, 0.28)], x, up, sides=8)
    with p.group("Axle"):
        pipe(p, "Hardware", 0.2, 8.6, [(0, 0.9), (0.93, 0.9), (1, 0.6)], z=low, sides=12)
        band(p, 7.5, 8.3, 1.0, low - 0.9, z, "Hardware")
    with p.group("Bridge"):
        case(p, "Accent", [(-0.2, 2.6, 2.6, 4.98), (6.8, 2.1, 2.4, 4.8)], corner=0.6)
    return p
