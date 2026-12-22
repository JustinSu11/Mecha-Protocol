"""Rolling Boulder. A heavy round stone wheel of rounds sits in the middle of the gun, between two thick cheeks."""

from kit.antiair import barrel, bearings, bridge, collars, fin, pipe, receiver, start, wear, wheel

GRADE = "Colossus"
MUZZLE = (0, 14.9, 0)
COLORS = ("#6a5c3a", "#33404d", "#d0a03c", "#17191c", "#4b5056")
GLOW = "#3cdcbe"


def build():
    p = start("ColossusFlak2")
    with p.group("Housing"):
        receiver(p, 8, [(-12.0, 2.2, -2.8, 1.4), (-9.6, 3.0, -3.4, 1.8), (-2.4, 3.2, -3.4, 2.4), (1.0, 2.9, -2.6, 2.2)], 0.45)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, 0.0, 14.95, 1.0, 1.55, 2.0)
            pipe(p, "Primary", 1.4, 5.0, [(0, 1.3), (0.1, 1.6), (0.9, 1.6), (1, 1.3)], x, 0, sides=8)
            pipe(p, "Primary", 5.6, 8.6, [(0, 1.2), (0.1, 1.5), (0.9, 1.5), (1, 1.2)], x, 0, sides=8)
            collars(p, "Glow", x, 0, 5.1, 5.5, 1, 1.25, 0.4)
        bridge(p, "Hardware", 9.4, 1.0, 2.9)
    with p.group("Wheel of rounds"):
        wheel(p, -7.2, 2.6, 4.3, 10, 8, 0.85, 0, "Secondary")
        fin(p, "Primary", 1.75, [(-11.4, 0.6), (-3.2, 0.6), (-3.6, 2.6), (-5.4, 4.4), (-9.0, 4.4), (-10.8, 2.6)], 0.8, 0.2)
    with p.group("Bearings"):
        bearings(p)
    wear(p, 8)
    return p
