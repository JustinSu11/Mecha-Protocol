"""Warhammer: a huge revolver cylinder with six chambers between two armor plates, and one wide barrel on top."""

import math

from kit.kit import box, frame
from kit.scatter import case, pipe
from kit.splash import grenade, jacket, start, tube, wear, yoke

GRADE = "Warlord"
MUZZLE = (0, 13.9, 1.6)
COLORS = ("#7c2f24", "#2b2624", "#c79a4a", "#17191c", "#4b5056")
GLOW = "#ff782d"


def build():
    p = start("WarlordLauncher", 7)
    r = 3.35
    with p.group("Cylinder"):
        pipe(p, "Hardware", -10.6, -0.4, [(0, 1.6), (1, 1.6)], z=0, sides=20)
        pipe(p, "Glow", -9.8, -1.0, [(0, 2.6), (1, 2.6)], z=0, sides=20)
        for i in range(6):
            a = math.radians(90 + 60 * i)
            x, z = math.cos(a) * r, math.sin(a) * r
            pipe(p, "Secondary", -9.4, -2.6, [(0, 1.75), (0.04, 1.95), (0.3, 1.95), (0.34, 1.75), (0.6, 1.75), (0.64, 1.95), (0.96, 1.95), (1, 1.75)], x, z, sides=24)
            grenade(p, (x, -10.0, z), (x, -0.9, z), 1.5, 7)
    with p.group("Back plate"):
        jacket(p, 7, [(-13.9, 2.8, -3.2, 3.6), (-12.8, 4.4, -5.0, 5.4), (-10.6, 5.2, -5.8, 6.4), (-9.9, 5.0, -5.6, 6.2)], 0.45)
    with p.group("Straps"):
        case(p, "Primary", [(-11.0, 1.9, 5.3, 6.9), (1.6, 1.9, 5.3, 6.9)], corner=0.4)
        case(p, "Primary", [(-11.0, 2.4, -6.9, -5.4), (1.6, 2.4, -6.9, -5.4)], corner=0.4)
    with p.group("Front plate"):
        case(p, "Hardware", [(-0.7, 4.7, -5.6, 5.8), (0.2, 4.7, -5.6, 5.8)], corner=0.45)
        case(p, "Primary", [(0.3, 5.0, -6.0, 6.4), (1.8, 5.0, -6.0, 6.4), (5.2, 3.3, -2.9, 5.0)], corner=0.45)
        case(p, "Glow", [(4.8, 2.9, -2.2, 4.6), (5.6, 2.9, -1.6, 4.6)], corner=0.45)
    with p.group("Barrel"):
        tube(p, "Hardware", 4.0, 13.9, 2.7, 2.2, 1.6, deep=6.0)
        pipe(p, "Primary", 5.8, 9.2, [(0, 3.1), (0.06, 3.4), (0.94, 3.2), (1, 2.9), (1, 2.6), (0, 2.6)], z=1.6, sides=8)
        pipe(p, "Glow", 9.1, 9.6, [(0, 2.85), (1, 2.85), (1, 2.6), (0, 2.6)], z=1.6, sides=24)
        pipe(p, "Primary", 9.6, 12.2, [(0, 2.9), (0.08, 3.2), (0.92, 3.1), (1, 2.85), (1, 2.6), (0, 2.6)], z=1.6, sides=8)
        for a in range(8):
            c, d = math.cos(math.radians(45 * a + 22.5)), math.sin(math.radians(45 * a + 22.5))
            p.turned("Hardware", (c * 2.7, 10.9, 1.6 + d * 2.7), (c * 3.12, 10.9, 1.6 + d * 3.12), [(0, 0.75), (1, 0.75)], 16)
        pipe(p, "Accent", 12.0, 13.95, [(0, 3.0), (0.35, 3.9), (0.85, 4.2), (1, 3.9), (1, 3.0), (0.3, 2.4), (0, 2.4)], z=1.6, sides=28)
    with p.group("Lower brace"):
        p.slab("Secondary", frame((-1.5, 0, 0), (0, 1, 0), (0, 0, 1)), [(3.0, -4.6), (6.0, -4.2), (11.4, -1.4), (11.4, -0.4), (4.0, -1.2)], 3.0, 0.3)
    wear(p, 7)
    with p.group("Bearings"):
        yoke(p, 4.2, -0.6, 1.0)
    with p.group("Bolts"):
        for x in (1, -1):
            for z in (-4.1, 4.3):
                p.turned("Accent", (x * 3.0, 0.8, z * 1.2), (x * 3.0, 2.9, z), [(0, 0.6), (0.7, 0.6), (1, 0.4)], 6)
    p.slab("Secondary", frame((-0.6, -5.0, 6.7), (0, 1, 0), (0, 0, 1)), box(-4.0, -0.2, 4.0, 0.3, 0.1), 1.2, 0.08)
    return p
