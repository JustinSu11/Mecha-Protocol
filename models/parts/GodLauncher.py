"""Judgment: two great cannons side by side out of one breech, fed by a round drum on top. The armor floats over the light."""

import math

from kit.kit import box, frame
from kit.scatter import case, pipe
from kit.splash import grenade, jacket, recoil, start, tube, yoke

GRADE = "God"
MUZZLE = (0, 13.9, -0.6)
COLORS = ("#ece6d6", "#3a3f4a", "#d2a03c", "#17191c", "#4b5056")
GLOW = "#ffb02e"


def build():
    p = start("GodLauncher", 11)
    z = -0.6
    with p.group("Breech"):
        jacket(p, 11, [(-11.6, 2.8, z - 3.6, z + 3.2), (-10.4, 3.6, z - 4.6, z + 3.8), (-3.6, 3.9, z - 4.8, z + 3.8), (-2.4, 3.8, z - 4.4, z + 3.6)], 0.4)
    with p.group("Front plate"):
        case(p, "Hardware", [(-2.8, 5.6, z - 3.4, z + 3.4), (-1.8, 5.6, z - 3.4, z + 3.4)], corner=0.4)
        for s in (1, -1):
            p.slab("Primary", frame((0, -2.0, z), (1, 0, 0), (0, 0, 1)), [(s * a, b) for a, b in ((0.4, -4.4), (4.4, -4.4), (6.5, -2.2), (6.5, 2.2), (4.4, 4.4), (0.4, 4.4))[::s]], 1.4, 0.3)
    for s in (1, -1):
        x = s * 3.35
        with p.group("Right cannon" if s > 0 else "Left cannon"):
            tube(p, "Hardware", -3.2, 13.9, 2.1, 1.7, z, x, deep=7.0)
            pipe(p, "Glow", -0.6, 9.4, [(0, 2.45), (1, 2.45)], x, z, sides=24)
            for y0, y1, r in ((-0.2, 3.6, 3.15), (4.2, 7.0, 2.95), (7.6, 9.6, 2.75)):
                pipe(p, "Primary", y0, y1, [(0, r - 0.2), (0.06, r), (0.94, r - 0.1), (1, r - 0.3), (1, 2.35), (0, 2.35)], x, z, sides=8)
            for y0, y1 in ((10.2, 11.3), (11.8, 12.7), (13.1, 13.95)):
                pipe(p, "Accent", y0, y1, [(0, 2.7), (0.15, 3.0), (0.85, 3.0), (1, 2.75), (1, 2.0), (0, 2.0)], x, z, sides=28)
            for a in (45, 135, 225, 315):
                c, d = math.cos(math.radians(a)) * 2.45, math.sin(math.radians(a)) * 2.45
                pipe(p, "Hardware", 10.0, 13.8, [(0, 0.35), (1, 0.35)], x + c, z + d, sides=8)
        with p.group("Right breech drum" if s > 0 else "Left breech drum"):
            pipe(p, "Secondary", -13.0, -3.0, [(0, 1.6), (0.05, 2.4), (0.12, 2.75), (0.4, 2.75), (0.43, 2.45), (0.5, 2.45), (0.53, 2.75), (0.88, 2.75), (0.95, 2.4), (1, 2.0)], x, z, sides=28)
            pipe(p, "Accent", -13.6, -12.4, [(0, 1.1), (0.2, 1.5), (1, 1.7)], x, z, sides=8)
    with p.group("Recoil cylinders"):
        recoil(p, 0, z + 2.7, -2.6, 9.0, 0.8)
        recoil(p, 0, z - 2.7, -2.6, 9.0, 0.8)
    with p.group("Bearings"):
        yoke(p, 4.0, z - 0.4, -7.2)
    with p.group("Drum"):
        p.turned("Hardware", (0, -7.6, z + 3.0), (0, -7.6, z + 7.2), [(0, 2.2), (0.2, 2.2), (0.22, 1.8), (1, 1.8)], 28)
        for i in range(8):
            a = math.radians(45 * i + 22.5)
            c, d = math.cos(a), math.sin(a)
            grenade(p, (c * 1.2, -7.6 + d * 1.2, z + 5.5), (c * 5.0, -7.6 + d * 5.0, z + 5.5), 1.05, 11)
        for low, high in ((3.9, 4.6), (6.5, 7.2)):
            p.turned("Accent", (0, -7.6, z + low), (0, -7.6, z + high), [(0, 3.9), (0.25, 4.3), (0.75, 4.3), (1, 3.9)], 36)
        p.turned("Primary", (0, -7.6, z + 7.0), (0, -7.6, z + 7.6), [(0, 2.8), (0.6, 2.8), (1, 2.4)], 8)
    with p.group("Back light"):
        case(p, "Glow", [(-12.2, 1.5, z + 1.2, z + 3.0), (-11.0, 1.5, z + 1.2, z + 3.0)], corner=0.4)
    p.slab("Secondary", frame((-1.5, -11.2, z + 2.6), (0, 1, 0), (0, 0, 1)), box(0, 0, 3.0, 1.0, 0.2), 3.0, 0.1)
    return p
