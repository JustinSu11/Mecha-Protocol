"""Four Sirens. Two pairs of barrels stand far apart, with a clear shield between them and rounds on the roof."""

from kit.antiair import barrel, bearings, receiver, shield, spring, start, tray, wear

GRADE = "Riot"
MUZZLE = (0, 14.9, 0)
COLORS = ("#c8552a", "#3c3f45", "#d9dbd6", "#17191c", "#4b5056")
GLOW = "#4aa8ff"


def build():
    p = start("RiotFlak3")
    with p.group("Housing"):
        receiver(p, 4, [(-11.6, 2.8, -3.2, 2.4), (-9.6, 3.2, -3.6, 2.8), (-2.4, 3.2, -3.6, 3.0), (0.8, 3.1, -3.2, 2.8)], 0.25)
    with p.group("Four barrels"):
        for x, z in ((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)):
            barrel(p, x, z, 0.0, 14.95, 0.72, 1.85, 2.0, tip="Accent")
            spring(p, x, z, 4.6, 9.8, 0.98, 6, 0.22)
    with p.group("Shield"):
        shield(p, "Secondary", 2.4, [(0, -5.2), (4.4, -4.8), (5.4, -3.6), (5.4, 3.6), (4.4, 4.8), (0, 5.2)], 0.8, ((1.0, 4.4, 3.5, 3.9), (1.0, 4.4, -3.9, -3.5)))
    with p.group("Rounds"):
        tray(p, -9.6, 4, 3.9, 4, 0.76, 7.4, 1.7)
    with p.group("Bearings"):
        bearings(p, -1.8)
    wear(p, 4)
    return p
