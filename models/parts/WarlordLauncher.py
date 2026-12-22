"""Warlord's Welcome: a revolver bazooka. A long barrel with vent holes behind a thick mouth, and six fat grenades in an open
cylinder."""

import math

from kit.bazooka import grenade, hoop, saddle, sleeve, start, tube, wear
from kit.kit import box, frame
from kit.scatter import case, pipe

GRADE = "Warlord"
MUZZLE = (0, 13.9, 0.8)
COLORS = ("#5e221c", "#4a3a3c", "#a5803f", "#17191c", "#4b5056")
GLOW = "#ff4fa0"


def build():
    p = start("WarlordLauncher", 7)
    z, axis = 0.8, -1.3
    with p.group("Barrel"):
        tube(p, "Hardware", -4.6, 13.9, 2.15, z, hole=1.75, deep=9)
        sleeve(p, 7, -3.0, 8.4, 2.65, z, cuts=4)
        for y in (0.9, 3.75, 6.6):
            for i in range(8):
                a = math.tau * i / 8
                c, s = math.cos(a), math.sin(a)
                p.turned("Hardware", (c * 2.5, y, z + s * 2.5), (c * 2.7, y, z + s * 2.7), [(0, 0.42), (1, 0.42)], 14)
    with p.group("Mouth"):
        hoop(p, "Primary", 9.2, 13.2, 3.3, 1.9, z, sides=8, edge=0.5)
        hoop(p, "Accent", 13.0, 13.9, 2.9, 1.8, z)
        hoop(p, "Accent", 8.5, 9.2, 3.0, 2.0, z)
    wear(p, 7)
    with p.group("Cylinder"):
        y0, y1, r = -11.4, -4.2, 4.2
        pipe(p, "Primary", y0, y0 + 1.4, [(0, r - 0.5), (0.3, r), (0.8, r), (1, r - 0.2)], z=axis, sides=36)
        pipe(p, "Primary", y1 - 1.2, y1, [(0, r - 0.2), (0.2, r), (0.7, r), (1, r - 0.5)], z=axis, sides=36)
        pipe(p, "Glow", y0 + 1, y1 - 1, [(0, 1.5), (1, 1.5)], z=axis)
        for i in range(6):
            a = math.tau * i / 6 + math.pi / 2
            x, up = math.cos(a) * 2.75, math.sin(a) * 2.75
            grenade(p, (x, y0 + 0.9, axis + up), (x, y1 - 0.4, axis + up), 1.25, 7)
        pipe(p, "Accent", y0 - 0.9, y0 + 0.2, [(0, 1.1), (0.3, 1.5), (1, 1.5)], z=axis, sides=6)
    with p.group("Frame"):
        case(p, "Primary", [(-12.6, 1.5, 3.1, 4.3), (-11.0, 1.7, 3.1, 4.9), (-3.4, 1.7, 2.9, 4.9), (-1.6, 1.4, 2.6, 4.2)], corner=0.4)
        case(p, "Hardware", [(-13.4, 1.6, -3.4, 4.0), (-12.0, 1.9, -4.4, 4.3)], corner=0.35)
        case(p, "Hardware", [(-13.0, 1.2, -6.1, -5.0), (-2.0, 1.2, -6.1, -5.0)], corner=0.3)
        case(p, "Hardware", [(-3.9, 1.6, -5.9, 1.5), (-2.4, 1.6, -5.9, 1.5)], corner=0.3)
        p.slab("Glow", frame((0, -7.2, 4.9), (0, 1, 0), (1, 0, 0)), box(-3.0, -0.2, 3.0, 0.2), 0.25, 0.03)
    with p.group("Bearings"):
        saddle(p, -0.9, z, 2.65, 3.0)
    return p
