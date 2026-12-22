"""Chorus of Suns: one short barrel with a huge mouth, rays of gold around it like a sun, and five giant grenades in an open drum."""

import math

from kit.bazooka import grenade, hoop, saddle, start
from kit.kit import box, frame
from kit.scatter import case, pipe

GRADE = "God"
MUZZLE = (0, 13.9, 0)
COLORS = ("#e9e4d8", "#2f7f86", "#c08a2c", "#22252c", "#8d8a80")
GLOW = "#ffb52a"


def build():
    p = start("GodLauncher", 11)
    with p.group("Barrel"):
        # The wall is thin, so the mouth is as wide as it can be, and the next grenade shows in it.
        pipe(p, "Hardware", -0.8, 13.7, [(0, 4.0), (0.9, 4.3), (1, 4.3), (1, 3.75), (0.45, 3.75), (0.45, 0.03)], z=0, sides=40)
        pipe(p, "Glow", -0.4, 10.2, [(0, 4.35), (1, 4.55), (1, 4.1), (0, 4.0)], z=0, sides=40)
        for y0, y1, r in ((-0.6, 1.4, 4.75), (4.0, 6.3, 4.95), (6.9, 9.3, 5.1)):
            hoop(p, "Primary", y0, y1, r, 4.2, sides=40, edge=0.35)
    with p.group("Mouth"):
        hoop(p, "Accent", 10.0, 11.0, 5.0, 4.2, sides=40, edge=0.3)
        hoop(p, "Primary", 11.4, 13.95, 5.6, 3.9, sides=40, edge=0.6)
        hoop(p, "Accent", 13.2, 14.0, 4.6, 3.75, sides=40, edge=0.2)
    with p.group("Grenade in the barrel"):
        grenade(p, (0, 5.6, 0), (0, 12.2, 0), 3.2, 11, 32)
    with p.group("Sun rays"):
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            c, s = math.cos(a), math.sin(a)
            p.slab("Accent", frame((c * 4.9 + s * 0.3, 9.6, s * 4.9 - c * 0.3), (0, 1, 0), (c, 0, s)), [(1.2, -0.2), (1.8, 0.8), (-0.4, 1.35), (-3.2, 1.7), (-1.6, 0.7), (-1.2, -0.2)], 0.6, 0.12)
    with p.group("Bearings"):
        saddle(p, 2.7, 0, 4.7, 2.2, 40)
    with p.group("Drum"):
        for a, b in ((-12.6, -11.2), (-2.6, -1.2)):
            pipe(p, "Primary", a, b, [(0, 4.9), (0.3, 5.4), (0.7, 5.4), (1, 4.9)], z=0, sides=40)
            hoop(p, "Accent", (a + b) / 2 - 0.25, (a + b) / 2 + 0.25, 5.6, 5.0, sides=40, edge=0.12)
        pipe(p, "Glow", -11.6, -2.0, [(0, 1.7), (1, 1.7)], z=0, sides=24)
        for i in range(5):
            a = math.tau * i / 5 + math.pi / 2
            x, z = math.cos(a) * 3.35, math.sin(a) * 3.35
            grenade(p, (x, -11.4, z), (x, -2.3, z), 1.75, 11, 28)
    with p.group("Back"):
        pipe(p, "Hardware", -13.4, -12.2, [(0, 2.6), (0.3, 3.3), (1, 3.3)], z=0, sides=40)
        pipe(p, "Accent", -13.95, -13.0, [(0, 1.5), (0.4, 1.9), (1, 1.9)], z=0, sides=6)
    with p.group("Spine"):
        case(p, "Hardware", [(-13.2, 1.0, 4.6, 5.9), (3.8, 1.0, 4.6, 5.9)], corner=0.35)
        for y0, y1 in ((-12.4, -8.4), (-7.7, -3.7), (-3.0, 1.0)):
            case(p, "Primary", [(y0, 1.7, 5.4, 6.7), (y1, 1.4, 5.4, 6.5)], corner=0.45)
        p.slab("Glow", frame((0, -5.8, 6.55), (0, 1, 0), (1, 0, 0)), box(-6.2, -0.2, 6.2, 0.2), 0.4, 0.03)
    return p
