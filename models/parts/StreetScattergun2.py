"""One long cone that steps down from a wide collar to a tight mouth, with a lever breech."""

from kit.kit import box
from kit.scatter import around, barrel, flank, pipe, ring, start

GRADE = "Street"
MUZZLE = (0, 11.95, 0)
COLORS = ("#2f6f78", "#39424a", "#d1a53a", "#17191c", "#4b5056")


def build():
    p = start("StreetScattergun2", 3, [(-11.9, 2.9, -2.4, 3.4), (-10.0, 3.5, -3.6, 4.4), (-1.4, 3.7, -4.2, 4.6), (0.2, 3.5, -3.8, 3.9)], 0.4, clips=False, hold="round")
    with p.group("Cone"):
        pipe(p, "Primary", 0.0, 11.6, [(0, 4.3), (0.04, 4.6), (0.2, 4.6), (0.24, 4.05), (0.46, 3.65), (0.5, 3.15), (0.72, 2.8), (0.75, 2.4), (0.95, 2.1), (1, 1.9), (1, 1.5), (0, 1.5)], z=0, sides=32)
        barrel(p, 11.95, 1.6, z=0)
    with p.group("Bands"):
        for y, r in ((1.0, 4.75), (4.6, 3.95), (7.6, 3.1)):
            ring(p, "Secondary", y, y + 0.9, r, r - 0.9, 0, 0, 32, 0.15)
    with p.group("Cone bolts"):
        for a in range(0, 360, 45):
            with p.placed(around(a)):
                p.turned("Accent", (0, 1.45, 4.5), (0, 1.45, 4.95), [(0, 0.35), (0.6, 0.35), (1, 0.22)], 8)
    with p.group("Lever"):
        p.slab("Accent", flank(1, 3.4, 0, 0), [(-9.6, 1.8), (-4.8, 1.0), (-4.6, 2.2), (-9.4, 3.3)], 0.8, 0.12)
        p.turned("Hardware", (3.0, -5.2, 1.6), (4.9, -5.2, 1.6), [(0, 0.8), (0.9, 0.8), (1, 0.6)], 14)
        p.turned("Hardware", (3.6, -9.2, 2.5), (5.6, -9.2, 2.5), [(0, 0.45), (0.3, 0.45), (0.4, 0.65), (1, 0.55)], 12)
    with p.group("Shells"):
        for i in range(4):
            y = -9.2 + i * 1.6
            p.turned("Secondary", (-3.2, y, -1.8), (-3.9, y, 1.4), [(0, 0.55), (0.05, 0.68), (1, 0.68)], 14)
            p.turned("Accent", (-3.88, y, 1.3), (-4.1, y, 2.3), [(0, 0.7), (0.7, 0.7), (0.75, 0.82), (1, 0.7)], 14)
        p.slab("Hardware", flank(-1, 3.4, -6.8, -0.2), box(-3.0, -0.4, 3.0, 0.4, 0.15), 1.4, 0.1)
    return p
