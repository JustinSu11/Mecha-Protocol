"""Fallout Whistle. Four barrels run through three fat warning rings. Two tall drums stand on the back like barrels of waste."""

import math

from kit.antiair import barrel, bearings, cartridge, pipe, receiver, start, wear

GRADE = "Cataclysm"
MUZZLE = (0, 14.9, 0)
COLORS = ("#3a3236", "#8c3a24", "#c79a4a", "#17191c", "#4b5056")
GLOW = "#b4dc28"


def build():
    p = start("CataclysmFlak3")
    with p.group("Housing"):
        receiver(p, 9, [(-13.4, 2.4, -3.2, 1.2), (-11.0, 3.1, -3.6, 1.6), (-3.2, 3.2, -3.6, 2.4), (1.0, 3.1, -3.1, 3.1)], 0.35)
    with p.group("Four barrels"):
        for x, z in ((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)):
            barrel(p, x, z, 0.0, 14.95, 0.8, 1.7, 2.4)
    with p.group("Warning rings"):
        for i, y in enumerate((1.8, 5.0, 8.2)):
            pipe(p, ("Primary", "Accent", "Primary")[i], y, y + 1.9, [(0, 3.0), (0.2, 3.5), (0.8, 3.5), (1, 3.0)], sides=8)
        for y in (4.1, 7.3):
            pipe(p, "Glow", y, y + 0.5, [(0, 2.9), (1, 2.9)], sides=8)
    with p.group("Waste drums"):
        for y in (-11.0, -6.6):
            p.turned("Secondary", (0, y, 1.0), (0, y, 5.6), [(0, 2.0), (0.04, 2.15), (0.32, 2.15), (0.34, 2.3), (0.38, 2.3), (0.4, 2.15), (0.62, 2.15), (0.64, 2.3), (0.68, 2.3), (0.7, 2.15), (0.96, 2.15), (1, 2.0)], 32)
            p.turned("Glow", (0, y, 5.3), (0, y, 5.75), [(0, 1.6), (1, 1.6)], 28)
            for i in range(4):
                a = math.tau * (i + 0.5) / 4
                cartridge(p, (math.cos(a) * 0.9, y + math.sin(a) * 0.9, 3.0), (math.cos(a) * 0.9, y + math.sin(a) * 0.9, 7.0), 0.55, 9, 12)
    with p.group("Bearings"):
        bearings(p, -1.8, 0.2)
    wear(p, 9)
    return p
