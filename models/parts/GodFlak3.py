"""Wanderer's Lantern. A lantern of light hangs in a gold cage behind two long white barrels."""

import math

from kit.antiair import barrel, bearings, cartridge, collars, pipe, receiver, start

GRADE = "God"
MUZZLE = (0, 14.9, 0)
COLORS = ("#e4e8ea", "#4a7fb0", "#c19a45", "#22252c", "#8d8a80")
GLOW = "#5af0c8"


def build():
    p = start("GodFlak3")
    with p.group("Housing"):
        receiver(p, 11, [(-6.6, 2.4, -2.2, 2.2), (-4.6, 3.1, -2.9, 2.9), (-0.6, 3.1, -2.8, 2.8), (1.8, 2.8, -2.0, 2.0)], 0.5)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, 0.0, 14.95, 0.9, 1.75, 2.8, tip="Accent")
            pipe(p, "Primary", 2.0, 10.8, [(0, 1.4), (0.05, 1.55), (0.95, 1.3), (1, 1.1)], x, 0, sides=8)
            collars(p, "Accent", x, 0, 3.8, 9.6, 3, 1.6, 0.5, 8)
    with p.group("Lantern"):
        p.turned("Glow", (0, -13.0, 0), (0, -7.4, 0), [(0, 0.8), (0.15, 2.2), (0.5, 2.8), (0.85, 2.2), (1, 0.8)], 32)
        for a, b, r in ((-14.6, -13.0, 2.6), (-7.8, -6.2, 3.2)):
            pipe(p, "Primary", a, b, [(0, r - 0.4), (0.3, r), (0.7, r), (1, r - 0.4)], sides=8)
        for i in range(6):
            a = math.tau * (i + 0.5) / 6
            c, s = math.cos(a), math.sin(a)
            p.horn("Accent", [(c * 2.2, -13.6, s * 2.2), (c * 4.0, -11.6, s * 4.0), (c * 4.0, -8.8, s * 4.0), (c * 2.7, -6.9, s * 2.7)], [0.4, 0.45, 0.45, 0.4], 8)
    with p.group("Rounds"):
        for i in range(6):
            a = math.tau * i / 6
            c, s = math.cos(a) * 4.7, math.sin(a) * 4.7
            cartridge(p, (c, -13.6, s), (c, -6.8, s), 0.72, 11)
        for y in (-12.4, -9.6):
            pipe(p, "Accent", y, y + 0.6, [(0, 4.2), (0, 4.9), (1, 4.9), (1, 4.2), (0, 4.2)], sides=36)
    with p.group("Bearings"):
        bearings(p, -2.4, 0, 3.0)
    return p
