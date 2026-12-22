"""Eye of the Gale. Four barrels twist slightly around a bright core, and a round ring of rounds circles the breech."""

import math

from kit.antiair import barrel, bearings, cartridge, pipe, receiver, start, wear

GRADE = "Cataclysm"
MUZZLE = (0, 14.9, 0)
COLORS = ("#2f3a4a", "#7a8894", "#c8a24a", "#17191c", "#4b5056")
GLOW = "#5fe6ff"


def build():
    p = start("CataclysmFlak2")
    with p.group("Housing"):
        receiver(p, 9, [(-8.4, 2.4, -2.6, 2.6), (-6.4, 3.0, -3.2, 3.2), (-1.6, 3.1, -3.3, 3.3), (1.0, 3.0, -3.0, 3.0)], 0.5)
    with p.group("Four barrels"):
        for x, z in ((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)):
            barrel(p, x, z, 0.0, 14.95, 0.8, 1.6, 2.0)
        pipe(p, "Glow", 0.6, 11.6, [(0, 1.0), (1, 0.8)], sides=28)
    with p.group("Turning vanes"):
        for i in range(4):
            points = []
            for k in range(7):
                a = math.radians(90 * i + k * 15)
                r = 3.0 + 0.35 * math.sin(math.pi * k / 6)
                points.append((math.cos(a) * r, 0.2 + k * 1.65, math.sin(a) * r))
            p.horn("Primary", points, [0.6, 1.0, 0.9, 0.3], 6, 0.6)
        pipe(p, "Hardware", 4.4, 5.4, [(0, 2.8), (0.3, 3.0), (0.7, 3.0), (1, 2.8), (1, 0.6), (0, 0.6), (0, 2.8)], sides=36)
        pipe(p, "Hardware", 9.6, 10.6, [(0, 2.8), (0.3, 3.0), (0.7, 3.0), (1, 2.8), (1, 0.6), (0, 0.6), (0, 2.8)], sides=36)
    with p.group("Ring of rounds"):
        pipe(p, "Secondary", -14.0, -7.6, [(0, 1.4), (0.2, 2.2), (0.9, 2.6), (1, 2.6)], sides=28)
        for i in range(9):
            a = math.tau * (i + 0.25) / 9
            c, s = math.cos(a) * 3.5, math.sin(a) * 3.5
            cartridge(p, (c, -14.0, s), (c, -7.0, s), 0.82, 9)
        for y in (-12.8, -10.0):
            pipe(p, "Primary", y, y + 0.9, [(0, 4.2), (0.3, 4.6), (0.7, 4.6), (1, 4.2), (1, 1.6), (0, 1.6), (0, 4.2)], sides=36)
    with p.group("Bearings"):
        bearings(p, -2.2)
    wear(p, 9)
    return p
