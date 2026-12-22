"""Barrage Watch. Two long barrels behind a sloped armor plate with a wide slit, as on the deck of a warship."""

from kit.antiair import barrel, bearings, pipe, receiver, shield, start, tray, wear

GRADE = "Military"
MUZZLE = (0, 14.9, 0)
COLORS = ("#7a7050", "#4e5b62", "#c7a552", "#17191c", "#4b5056")
GLOW = "#ffd25a"


def build():
    p = start("MilitaryFlak2")
    with p.group("Housing"):
        receiver(p, 5, [(-13.4, 2.0, -2.0, 1.8), (-11.0, 2.8, -2.6, 2.4), (-2.6, 3.0, -2.6, 2.4), (0.6, 2.6, -1.8, 1.7)], 0.35)
    with p.group("Slim barrels"):
        for x in (-1.6, 1.6):
            barrel(p, x, 0, 0.0, 14.95, 0.74, 1.9, 2.6)
            pipe(p, "Primary", 3.0, 7.4, [(0, 1.0), (0.08, 1.2), (0.92, 1.2), (1, 1.0)], x, 0, sides=24)
    with p.group("Deck plate"):
        shield(p, "Primary", 2.4, [(0, -4.8), (4.0, -4.8), (5.6, -2.6), (5.6, 2.6), (3.8, 5.2), (0, 5.2)], 0.8, ((1.4, 4.4, 2.9, 3.2),), 12)
        shield(p, "Secondary", 2.75, [(0, -3.8), (3.4, -3.8), (4.4, -2.4), (4.4, 1.6), (0, 1.6)], 0.8, lean=12)
        for x in (-3.4, 3.4):
            p.turned("Hardware", (x, -1.4, 1.2), (x, 2.4, 2.4), [(0, 0.4), (1, 0.4)], 10)
    with p.group("Rounds"):
        tray(p, -10.4, 4, 3.2, 5, 0.78, 7.6, 1.75)
    with p.group("Bearings"):
        bearings(p, -1.8)
    wear(p, 5)
    return p
