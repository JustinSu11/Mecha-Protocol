"""Flare Gun. Four short barrels in a square block with a blue light bar on top and a curved magazine on each side."""

import math

from kit.antiair import barrel, bearings, cartridge, case, receiver, start, wear

GRADE = "Riot"
MUZZLE = (0, 14.9, 0)
COLORS = ("#c9cac5", "#2f5d8c", "#c8552a", "#17191c", "#4b5056")
GLOW = "#4aa8ff"


def build():
    p = start("RiotFlak")
    with p.group("Housing"):
        receiver(p, 4, [(-12.4, 2.6, -3.0, 3.0), (-10.4, 3.1, -3.5, 3.5), (-2.4, 3.2, -3.5, 3.5), (1.0, 3.1, -3.0, 3.0)], 0.3)
    with p.group("Four barrels"):
        for x, z in ((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)):
            barrel(p, x, z, 0.0, 14.95, 0.8, 1.65, 2.0)
        for y in (3.0, 8.4):
            case(p, "Secondary" if y < 5 else "Hardware", [(y, 2.9, -2.7, 2.7), (y + 1.6, 2.9, -2.7, 2.7)], corner=0.35)
    with p.group("Light bar"):
        case(p, "Hardware", [(-5.8, 2.6, 3.4, 4.1), (-4.0, 2.6, 3.4, 4.1)], corner=0.25)
        case(p, "Glow", [(-5.6, 2.4, 3.9, 4.9), (-4.2, 2.4, 3.9, 4.9)], corner=0.3)
    with p.group("Side magazines"):
        for s in (1, -1):
            for i in range(4):
                a = math.radians(14 + i * 17)
                cartridge(p, (s * (1.2 + math.cos(a) * 3.6), -12.0, -2.4 + math.sin(a) * 5.0), (s * (1.2 + math.cos(a) * 3.6), -5.6, -2.4 + math.sin(a) * 5.0), 0.68, 4)
            p.bent("Accent", [(s * (1.2 + math.cos(math.radians(d)) * 3.6), -9.6, -2.4 + math.sin(math.radians(d)) * 5.0) for d in (0, 20, 40, 60, 78)], [1.2] * 5, 1.6, (0, 1, 0), 0.1)
    with p.group("Bearings"):
        bearings(p, -1.8)
    wear(p, 4)
    return p
