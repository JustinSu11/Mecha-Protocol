"""Fire Hose. Four short barrels bundled in one round pierced cage, with a fat drum below the housing."""

import math

from kit.antiair import barrel, bearings, pipe, receiver, start, wear

GRADE = "Riot"
MUZZLE = (0, 14.9, 0)
COLORS = ("#2f3f55", "#d9dbd6", "#e0b23a", "#17191c", "#4b5056")
GLOW = "#4aa8ff"


def build():
    p = start("RiotFlak2")
    with p.group("Housing"):
        receiver(p, 4, [(-13.0, 2.2, -2.0, 2.6), (-10.8, 3.0, -2.8, 3.4), (-2.4, 3.2, -3.0, 3.4), (0.8, 3.0, -2.8, 2.8)], 0.4)
    with p.group("Four barrels"):
        for x, z in ((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)):
            barrel(p, x * 0.9, z * 0.95, 0.0, 14.95, 0.78, 1.5, 1.8, tip="Accent")
    with p.group("Round cage"):
        for y in (1.4, 5.2, 9.0):
            pipe(p, "Primary", y, y + 1.2, [(0, 3.1), (0.25, 3.4), (0.75, 3.4), (1, 3.1), (1, 0.4), (0, 0.4), (0, 3.1)], sides=36)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            c, s = math.cos(a) * 3.05, math.sin(a) * 3.05
            p.turned("Secondary", (c, 1.6, s), (c, 10.0, s), [(0, 0.42), (1, 0.42)], 8)
        pipe(p, "Glow", 5.6, 6.0, [(0, 3.46), (1, 3.46), (1, 3.0), (0, 3.0), (0, 3.46)], sides=36)
    with p.group("Drum below"):
        p.turned("Secondary", (-3.0, -7.4, -3.4), (3.0, -7.4, -3.4), [(0, 2.8), (0.06, 3.2), (0.94, 3.2), (1, 2.8)], 36)
        p.turned("Hardware", (-0.4, -7.4, -3.4), (0.4, -7.4, -3.4), [(0, 3.28), (1, 3.28)], 36)
        for s in (1, -1):
            for i in range(7):
                a = math.tau * i / 7
                at = (-7.4 + math.cos(a) * 2.0, -3.4 + math.sin(a) * 2.0)
                p.turned("Accent", (s * 2.9, *at), (s * 3.25, *at), [(0, 0.5), (0.6, 0.5), (1, 0.38)], 14)
    with p.group("Bearings"):
        bearings(p, -1.8, 0.2)
    wear(p, 4)
    return p
