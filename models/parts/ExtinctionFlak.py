"""Empty Sky. Two long thin barrels with burnt ribs around them and a hollow back full of embers."""

import math

from kit.antiair import barrel, bearings, cartridge, collars, fin, pipe, receiver, start

GRADE = "Extinction"
MUZZLE = (0, 14.9, 0)
COLORS = ("#5a5552", "#c9bc9c", "#8a5a34", "#17191c", "#4b5056")
GLOW = "#ff915f"


def build():
    p = start("ExtinctionFlak")
    with p.group("Housing"):
        receiver(p, 10, [(-9.0, 2.4, -2.4, 2.4), (-6.6, 2.9, -2.8, 2.8), (-2.0, 3.0, -2.8, 2.8), (1.2, 2.6, -1.8, 1.8)], 0.5)
    with p.group("Slim barrels"):
        for x in (-1.6, 1.6):
            barrel(p, x, 0, 0.0, 14.95, 0.72, 2.0, 2.6)
            collars(p, "Glow", x, 0, 2.6, 11.4, 5, 0.95, 0.4)
    with p.group("Ribs"):
        for s in (1, -1):
            for y in (2.2, 4.6, 7.0, 9.4):
                k = 1 - (y - 2.2) * 0.035
                p.horn("Secondary", [(s * 0.3, y - 0.9, 2.3 * k), (s * 2.9 * k, y - 0.3, 2.0 * k), (s * 3.3 * k, y + 0.3, -0.4), (s * 1.6 * k, y + 1.0, -1.7 * k)], [0.45, 0.5, 0.42, 0.12], 6, 0.8)
        fin(p, "Secondary", 0, [(-1.4, 2.2), (1.0, 1.7), (10.6, 1.2), (10.8, 1.7), (0.4, 2.9), (-1.8, 3.3)], 0.9, 0.2)
    with p.group("Hollow back"):
        p.turned("Glow", (0, -12.4, 0), (0, -8.6, 0), [(0, 1.6), (1, 1.6)], 28)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            c, s = math.cos(a), math.sin(a)
            cartridge(p, (c * 3.2, -14.2, s * 3.2), (c * 3.2, -7.2, s * 3.2), 0.78, 10)
        for y in (-13.4, -10.6):
            pipe(p, "Primary", y, y + 0.9, [(0, 3.8), (0.3, 4.2), (0.7, 4.2), (1, 3.8), (1, 1.4), (0, 1.4), (0, 3.8)], sides=8)
    with p.group("Bearings"):
        bearings(p, -2.0, 0, 2.8)
    return p
