"""Crane Cousin. Two fat barrels of different color in a yellow-striped yoke, fed from one big drum on the roof."""

import math

from kit.antiair import bearings, cartridge, case, pipe, receiver, slots, start, wear

GRADE = "Salvage"
MUZZLE = (0, 14.9, 0)
COLORS = ("#6f7d4a", "#a8502c", "#8d9092", "#17191c", "#6d6a66")


def build():
    p = start("SalvageFlak3")
    with p.group("Housing"):
        receiver(p, 2, [(-12.6, 2.4, -2.6, 1.4), (-10.0, 3.1, -3.0, 1.8), (-2.0, 3.2, -3.0, 2.0), (0.6, 3.1, -2.4, 2.0)], 0.3)
    with p.group("Drum on the roof"):
        p.turned("Secondary", (0, -7.0, 1.4), (0, -7.0, 4.8), [(0, 3.6), (0.1, 4.0), (0.85, 4.0), (1, 3.5)], 36)
        p.turned("Hardware", (0, -7.0, 2.8), (0, -7.0, 3.2), [(0, 4.08), (1, 4.08)], 36)
        for i in range(8):
            a = math.tau * i / 8
            cartridge(p, (math.cos(a) * 2.6, -7.0 + math.sin(a) * 2.6, 2.6), (math.cos(a) * 2.6, -7.0 + math.sin(a) * 2.6, 6.8), 0.72, 2)
        p.turned("Accent", (0, -7.0, 4.6), (0, -7.0, 5.4), [(0, 1.0), (0.6, 1.0), (1, 0.7)], 6)
    with p.group("Fat barrels"):
        for x, c in ((-1.8, "Primary"), (1.8, "Secondary")):
            pipe(p, c, 0.0, 12.4, [(0, 1.62), (0.55, 1.62), (0.56, 1.35), (1, 1.35)], x, 0, sides=32)
            slots(p, x, 0, 11.4, 1.4, 2, 3)
    with p.group("Yoke"):
        case(p, "Hardware", [(5.6, 3.6, -1.9, 1.9), (7.2, 3.6, -1.9, 1.9)], corner=0.4)
        for s in (1, -1):
            for y in (5.9, 6.7):
                p.turned("Accent", (s * 3.4, y, 0.8), (s * 3.9, y, 0.8), [(0, 0.36), (0.6, 0.36), (1, 0.24)], 6)
    with p.group("Bearings"):
        bearings(p, -1.6)
    wear(p, 2)
    return p
