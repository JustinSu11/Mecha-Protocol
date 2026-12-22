"""Lightkeeper: two long barrels in floating marble sleeves over a burning core, with a golden halo of rounds standing around the breech."""

import math

from kit.antiair import barrel, bearings, cartridge, case, pipe, receiver, start

GRADE = "God"
MUZZLE = (0, 14.9, 0)
COLORS = ("#e9e4d8", "#2f7f86", "#c08a2c", "#22252c", "#8d8a80")
GLOW = "#ffc800"


def build():
    p = start("GodFlak")
    with p.group("Housing"):
        receiver(p, 11, [(-7.4, 2.6, -2.6, 2.6), (-5.0, 3.2, -3.0, 3.0), (-0.4, 3.2, -2.8, 2.8), (2.2, 2.9, -2.0, 2.0)], 0.5)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, 1.0, 14.95, 1.0, 1.55, 2.2, tip="Accent")
            pipe(p, "Glow", 2.0, 11.9, [(0, 1.12), (1, 1.12)], x, 0, sides=28)
            for y0, y1 in ((2.6, 7.4), (7.9, 11.6)):
                pipe(p, "Primary", y0, y1, [(0, 1.45), (0.05, 1.62), (0.95, 1.5), (1, 1.36)], x, 0, sides=32)
        for y in (7.65,):
            case(p, "Accent", [(y - 0.2, 3.1, -0.4, 0.4), (y + 0.2, 3.1, -0.4, 0.4)], corner=0.4)
    with p.group("Halo of rounds"):
        for a, b in ((-13.4, -12.6), (-9.2, -8.4)):
            p.turned("Accent", (0, a, 0), (0, b, 0), [(0, 5.55), (0.3, 5.8), (0.7, 5.8), (1, 5.55), (1, 4.2), (0, 4.2), (0, 5.55)], 48)
        for i in range(12):
            a = math.tau * (i + 0.5) / 12
            x, z = math.cos(a) * 5.0, math.sin(a) * 5.0
            cartridge(p, (x, -13.8, z), (x, -6.6, z), 0.86, 11)
        p.turned("Glow", (0, -12.6, 0), (0, -7.0, 0), [(0, 1.5), (1, 1.5)], 28)
        for i in range(4):
            a = math.tau * (i + 0.5) / 4
            p.turned("Accent", (math.cos(a) * 1.2, -13.0, math.sin(a) * 1.2), (math.cos(a) * 4.6, -13.0, math.sin(a) * 4.6), [(0, 0.45), (1, 0.45)], 8)
        pipe(p, "Primary", -14.4, -12.2, [(0, 1.4), (0.3, 2.1), (1, 2.1)], 0, 0, sides=32)
    with p.group("Bearings"):
        bearings(p, -2.4, 0, 3.0)
    return p
