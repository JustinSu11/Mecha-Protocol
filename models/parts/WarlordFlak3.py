"""Beast Jaw. A long lower jaw of dark steel reaches under two fat barrels. A drum on each side feeds them."""

from kit.antiair import bearings, collars, drum, fin, pipe, receiver, slots, start, wear

GRADE = "Warlord"
MUZZLE = (0, 14.9, 0)
COLORS = ("#2d4030", "#8f7a3a", "#b7a68c", "#17191c", "#4b5056")
GLOW = "#7ddc3c"


def build():
    p = start("WarlordFlak3")
    with p.group("Housing"):
        receiver(p, 7, [(-13.4, 2.2, -2.4, 2.4), (-10.6, 2.8, -3.0, 3.2), (-3.0, 3.0, -3.0, 3.2), (1.0, 2.9, -2.4, 2.2)], 0.45)
    with p.group("Fat barrels"):
        for x in (-1.8, 1.8):
            pipe(p, "Hardware", 0.0, 12.0, [(0, 1.45), (1, 1.45)], x, 0, sides=32)
            collars(p, "Hardware", x, 0, 3.0, 10.4, 6, 1.7, 0.7)
            collars(p, "Glow", x, 0, 2.2, 2.6, 1, 1.6, 0.4)
            slots(p, x, 0, 11.0, 1.45, 7, 2, "Hardware", "Accent")
    with p.group("Lower jaw"):
        fin(p, "Primary", 0, [(-5.0, -2.4), (2.0, -1.4), (11.6, -1.7), (13.4, -0.9), (12.4, -3.0), (5.0, -4.8), (-3.0, -5.0)], 4.4, 0.5)
        fin(p, "Glow", 0, [(-2.0, -3.9), (4.6, -3.9), (9.0, -2.9), (4.6, -3.5), (-2.0, -3.5)], 4.56, 0.02)
    with p.group("Brow"):
        fin(p, "Primary", 1.9, [(-8.4, 2.6), (-0.6, 2.6), (4.2, 1.6), (0.6, 3.8), (-5.0, 5.0), (-9.6, 4.6)], 1.2, 0.3)
    with p.group("Drums"):
        for s in (1, -1):
            drum(p, s, 2.4, 5.0, -8.8, 0.2, 3.1, 7, "Secondary")
    with p.group("Bearings"):
        bearings(p, -2.0)
    wear(p, 7)
    return p
