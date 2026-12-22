"""Harvest Moon. A curved blade runs under two long barrels, and a second one over them, like two crescents."""

from kit.antiair import barrel, bearings, collars, drum, fin, pipe, receiver, start

GRADE = "Extinction"
MUZZLE = (0, 14.9, 0)
COLORS = ("#3a3f45", "#8a6f5a", "#b5703c", "#17191c", "#4b5056")
GLOW = "#46e678"


def build():
    p = start("ExtinctionFlak2")
    with p.group("Housing"):
        receiver(p, 10, [(-13.6, 1.4, -1.6, 1.6), (-10.4, 2.6, -2.6, 2.6), (-2.4, 2.9, -2.8, 2.8), (1.2, 2.6, -1.8, 1.8)], 0.55)
    with p.group("Slim barrels"):
        for x in (-1.6, 1.6):
            barrel(p, x, 0, 0.0, 14.95, 0.74, 1.9, 2.4)
            pipe(p, "Glow", 2.0, 6.0, [(0, 0.95), (1, 0.95)], x, 0, sides=24)
            collars(p, "Primary", x, 0, 2.2, 5.8, 3, 1.25, 0.7, 8)
    with p.group("Crescents"):
        fin(p, "Secondary", 0, [(-9.0, 2.2), (-2.0, 2.4), (3.0, 1.5), (10.4, 1.0), (5.0, 3.4), (-1.0, 5.0), (-6.6, 5.4), (-11.0, 4.8)], 0.8, 0.25)
        fin(p, "Secondary", 0, [(-4.0, -2.2), (2.0, -1.4), (11.0, -0.8), (5.6, -3.4), (0.0, -4.8), (-5.0, -5.0)], 0.8, 0.25)
        fin(p, "Glow", 0, [(-7.6, 3.0), (-1.6, 3.2), (3.4, 2.2), (-1.0, 3.7), (-7.0, 3.7)], 0.92, 0.02)
    with p.group("Drums"):
        for s in (1, -1):
            drum(p, s, 2.0, 4.8, -8.4, 0, 3.0, 7, "Primary")
    with p.group("Bearings"):
        bearings(p, -1.8, 0, 2.6)
    return p
