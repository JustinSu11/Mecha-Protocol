"""Icebreaker Row. A wedge like the bow of an icebreaker splits the air between two barrels. Drums hang low on both sides."""

from kit.antiair import barrel, bearings, collars, drum, fin, receiver, start, wear

GRADE = "Colossus"
MUZZLE = (0, 14.9, 0)
COLORS = ("#2f3a3d", "#a8452c", "#b5703c", "#17191c", "#4b5056")
GLOW = "#6ea5eb"


def build():
    p = start("ColossusFlak3")
    with p.group("Housing"):
        receiver(p, 8, [(-13.4, 1.8, -2.0, 1.8), (-10.8, 2.8, -3.0, 2.8), (-2.6, 3.0, -3.0, 3.0), (1.2, 2.8, -2.0, 2.2)], 0.4)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, 0.0, 14.95, 0.9, 1.8, 2.4)
            collars(p, "Hardware", x, 0, 8.6, 11.6, 4, 1.2, 0.45)
    with p.group("Bow"):
        fin(p, "Primary", 0, [(-6.0, 2.0), (2.0, 1.4), (10.6, 0.4), (5.0, 3.4), (-1.0, 5.6), (-6.6, 5.2), (-8.0, 3.0)], 1.7, 0.45)
        fin(p, "Glow", 0, [(-4.0, 2.4), (3.0, 1.8), (6.6, 1.7), (3.6, 3.0), (-1.4, 4.6), (-5.0, 4.4)], 1.85, 0.03)
        fin(p, "Primary", 0, [(-1.0, -2.0), (4.0, -3.4), (10.6, -0.5), (2.0, -1.2)], 1.6, 0.35)
    with p.group("Drums"):
        for s in (1, -1):
            drum(p, s, 2.4, 5.2, -9.0, -1.6, 3.0, 7, "Secondary")
    with p.group("Bearings"):
        bearings(p, -1.8, 0.4)
    wear(p, 8)
    return p
