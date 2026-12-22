"""Feathered Choir. Layers of white feathers sweep back over the housing, and gold rounds stand between them."""

import math

from kit.antiair import barrel, bearings, cartridge, case, pipe, receiver, start

GRADE = "God"
MUZZLE = (0, 14.9, 0)
COLORS = ("#efe6d6", "#b06a4a", "#c9a13a", "#22252c", "#8d8a80")
GLOW = "#fff0d2"


def build():
    p = start("GodFlak2")
    with p.group("Housing"):
        receiver(p, 11, [(-10.6, 2.0, -2.2, 2.0), (-8.0, 2.9, -2.8, 2.6), (-1.6, 3.1, -2.8, 2.8), (1.4, 2.8, -1.9, 1.9)], 0.45)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, 0.0, 14.95, 0.9, 1.7, 2.4, tip="Accent")
            pipe(p, "Glow", 1.8, 12.0, [(0, 1.05), (1, 1.05)], x, 0, sides=28)
            for y0, y1 in ((2.0, 4.0), (4.5, 6.5), (7.0, 9.0), (9.5, 11.4)):
                pipe(p, "Primary", y0, y1, [(0, 1.15), (0.1, 1.5), (1, 1.2)], x, 0, sides=28)
    with p.group("Feathers"):
        for s in (1, -1):
            for i, (y, z, long, turn) in enumerate(((-1.0, 2.0, 11.6, 25), (-1.8, 1.2, 12.0, 11), (-2.2, 0.0, 11.6, -3), (-1.8, -1.2, 10.0, -22))):
                a = math.radians(turn)
                tip = (s * 5.0, y - long * math.cos(a), z + long * math.sin(a) * 0.9)
                mid = (s * 4.2, y - long * 0.5 * math.cos(a), z + long * 0.5 * math.sin(a))
                p.horn("Primary" if i % 2 == 0 else "Accent", [(s * 2.7, y, z), mid, tip], [0.9, 1.3, 0.2], 6, 0.4, (0, math.sin(a), math.cos(a)))
    with p.group("Rounds"):
        for x in (-1.5, 0, 1.5):
            cartridge(p, (x, -12.6, 1.4), (x, -4.6, 3.4), 0.78, 11)
        case(p, "Accent", [(-9.6, 2.3, 1.4, 2.6), (-8.8, 2.3, 1.4, 2.6)], corner=0.3)
    with p.group("Bearings"):
        bearings(p, -1.6, 0, 2.9)
    return p
