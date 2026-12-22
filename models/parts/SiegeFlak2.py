"""Hook and Chain. Four barrels under a thick armored roof that slopes to the front, with belts on both sides."""

import math

from kit.antiair import barrel, bearings, cartridge, case, fin, receiver, start, wear

GRADE = "Siege"
MUZZLE = (0, 14.9, 0)
COLORS = ("#56636f", "#9a3328", "#b0a48a", "#17191c", "#4b5056")
GLOW = "#ffa436"


def build():
    p = start("SiegeFlak2")
    with p.group("Housing"):
        receiver(p, 6, [(-12.0, 2.6, -3.2, 2.8), (-10.0, 3.0, -3.6, 3.2), (-2.4, 3.1, -3.6, 3.2), (1.0, 3.0, -3.1, 3.1)], 0.3)
    with p.group("Four barrels"):
        for x, z in ((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)):
            barrel(p, x, z, 0.0, 14.95, 0.86, 1.55, 2.0)
        case(p, "Hardware", [(8.8, 2.9, -2.7, 2.7), (10.2, 2.9, -2.7, 2.7)], corner=0.3)
    with p.group("Armored roof"):
        fin(p, "Primary", 0, [(-9.0, 3.0), (2.0, 2.7), (8.4, 2.4), (8.2, 3.2), (2.0, 5.2), (-7.0, 5.8), (-10.0, 4.6)], 6.2, 0.5)
        fin(p, "Secondary", 2.0, [(-7.4, 5.0), (1.4, 4.6), (6.4, 3.4), (6.4, 3.9), (1.6, 5.8), (-6.6, 6.4)], 1.0, 0.2)
        fin(p, "Glow", 0, [(-6.0, 3.8), (2.0, 3.6), (6.0, 3.1), (2.0, 4.0), (-6.0, 4.2)], 6.36, 0.02)
    with p.group("Belts"):
        for s in (1, -1):
            for i in range(5):
                a = math.radians(-60 + i * 26)
                x, z = s * (1.6 + math.cos(a) * 3.0), -0.6 + math.sin(a) * 3.4
                cartridge(p, (x, -11.4, z), (x, -5.4, z), 0.72, 6)
            p.bent("Hardware", [(s * (1.6 + math.cos(math.radians(d)) * 3.0), -8.8, -0.6 + math.sin(math.radians(d)) * 3.4) for d in (-80, -50, -20, 10, 40, 66)], [0.9] * 6, 0.9, (0, 1, 0), 0.08)
    with p.group("Bearings"):
        bearings(p, -1.6)
    wear(p, 6)
    return p
