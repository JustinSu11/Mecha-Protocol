"""Chorus of Suns: two long mortar cannons side by side that get thinner in steps, each with a grenade drum at its back."""

import math

from kit.bazooka import grenade, hoop, start, tube
from kit.kit import box, frame
from kit.scatter import case, pipe

GRADE = "God"
MUZZLE = (0, 13.9, 0.2)
COLORS = ("#e9e4d8", "#3a3f4c", "#c08a2c", "#22252c", "#8d8a80")
GLOW = "#ffb52a"


def build():
    p = start("GodLauncher", 11)
    z, x = 0.2, 2.75
    for s, name in ((1, "Right barrel"), (-1, "Left barrel")):
        with p.group(name):
            tube(p, "Hardware", -6.5, 13.9, 1.75, z, s * x, hole=1.4, deep=8)
            pipe(p, "Glow", -5.6, 9.6, [(0, 2.0), (1, 1.85), (1, 1.5), (0, 1.5)], s * x, z)
            for y0, y1, r in ((-5.8, -3.4, 2.65), (-2.9, 0.4, 2.6), (0.9, 4.0, 2.4), (4.5, 7.0, 2.2), (7.5, 9.6, 2.05)):
                hoop(p, "Primary", y0, y1, r, 1.6, z, s * x, edge=0.25)
            hoop(p, "Accent", 10.2, 11.2, 2.3, 1.5, z, s * x)
            hoop(p, "Accent", 11.7, 13.9, 2.6, 1.5, z, s * x, edge=0.35)
    for s, name in ((1, "Right drum"), (-1, "Left drum")):
        with p.group(name):
            pipe(p, "Primary", -13.4, -12.2, [(0, 2.4), (0.4, 3.0), (1, 3.0)], s * x, z, sides=36)
            pipe(p, "Primary", -7.4, -6.0, [(0, 3.0), (0.6, 3.0), (1, 2.5)], s * x, z, sides=36)
            pipe(p, "Glow", -12.4, -7.2, [(0, 1.1), (1, 1.1)], s * x, z)
            for i in range(6):
                a = math.tau * (i + 0.5) / 6
                grenade(p, (s * x + math.cos(a) * 1.95, -12.4, z + math.sin(a) * 1.95), (s * x + math.cos(a) * 1.95, -7.0, z + math.sin(a) * 1.95), 0.93, 11, 16)
            pipe(p, "Accent", -13.95, -13.2, [(0, 0.9), (0.4, 1.2), (1, 1.2)], s * x, z, sides=6)
    with p.group("Bridge"):
        for y0, y1 in ((-2.4, -0.2), (4.8, 6.6)):
            case(p, "Hardware", [(y0, x, z - 1.2, z + 1.2), (y1, x, z - 1.2, z + 1.2)], corner=0.3)
        case(p, "Primary", [(-4.8, 0.7, z + 1.4, z + 3.0), (-2.0, 1.0, z + 1.4, z + 3.6), (5.0, 0.6, z + 1.2, z + 2.8)], corner=0.45)
        p.slab("Glow", frame((0, -0.8, z + 3.45), (0, 1, 0), (1, 0, 0)), box(-2.2, -0.16, 1.4, 0.16), 0.3, 0.03)
    with p.group("Bearings"):
        for s in (1, -1):
            p.turned("Hardware", (s * 4.6, -1.3, z), (s * 6.8, -1.3, z), [(0, 1.7), (0.4, 1.7), (0.42, 2.3), (0.92, 2.3), (1, 2.1)], 28)
            p.turned("Accent", (s * 6.6, -1.3, z), (s * 7, -1.3, z), [(0, 1.25), (0.7, 1.25), (1, 1.05)], 6)
    return p
