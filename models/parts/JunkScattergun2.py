"""Three old pipes tied together in a triangle, in front of a round boiler."""

from kit.kit import box, frame
from kit.scatter import around, band, barrel, ring, start

GRADE = "Junk"
MUZZLE = (0, 11.9, 0.4)
COLORS = ("#5b5f58", "#8a4a2b", "#3f6b5e", "#17191c", "#4b5056")


def build():
    p = start("JunkScattergun2", 1, [(-11.6, 2.8, -2.8, 2.8), (-10.2, 4.3, -4.3, 4.3), (-1.4, 4.4, -4.4, 4.4), (0.6, 3.9, -3.9, 3.9)], 0.6, clips=False, hold="round")
    with p.group("Three pipes"):
        for x, z, y in ((0, 2.45, 11.9), (-2.15, -1.3, 10.9), (2.15, -1.3, 11.5)):
            barrel(p, y, 1.95, x, z=z)
            ring(p, "Secondary", y - 1.4, y - 0.3, 2.2, 1.7, x, z)
    with p.group("Straps"):
        for y in (2.4, 7.0):
            for a in (0, 120, 240):
                with p.placed(around(a)):
                    p.slab("Accent", frame((0, y, -3.05), (1, 0, 0), (0, 1, 0)), box(-2.4, -0.65, 2.4, 0.65, 0.15), 0.9, 0.1)
    with p.group("Boiler bands"):
        for y in (-8.8, 0.0):
            band(p, y, y + 0.9, 4.65, -4.65, 4.65, corner=0.6)
    with p.group("Valve"):
        p.turned("Hardware", (0, -5.6, 4.0), (0, -5.6, 4.7), [(0, 0.6), (1, 0.6)], 12)
        p.turned("Accent", (0, -5.6, 4.55), (0, -5.6, 4.98), [(0, 1.3), (0.3, 1.5), (0.7, 1.5), (1, 1.3)], 10)
    return p
