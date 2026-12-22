"""A cut-down double barrel in chrome: two wide barrels side by side that step down at the tips, with a curved lever."""

from kit.kit import box, frame
from kit.scatter import case
from kit.shotgun import bearings, choke, receiver, saddle, start, wear

GRADE = "Street"
MUZZLE = (0, 11.9, 1.0)
COLORS = ("#5d4a72", "#c8a24a", "#9aa39f", "#17191c", "#4b5056")


def build():
    p = start("StreetScattergun3")
    z = 1.0
    with p.group("Receiver"):
        receiver(p, 3, [(-11.6, 1.5, -0.8, 1.6), (-9.6, 2.6, -2.2, 2.6), (-4.2, 2.9, -2.5, 2.9), (-2.4, 2.9, -2.0, 2.6)], 0.6)
    wear(p, 3)
    with p.group("Barrels"):
        for x in (-1.5, 1.5):
            choke(p, "Accent", -3.0, 11.95, 1.42, x, z, "Hardware")
        p.slab("Primary", frame((0, 1.8, z + 1.5), (0, 1, 0), (1, 0, 0)), box(-4.6, -0.6, 4.6, 0.6, 0.3), 0.8, 0.1)
    with p.group("Front"):
        case(p, "Primary", [(-2.2, 2.9, -2.0, 0.6), (1.5, 2.7, -1.7, 0.6), (6.4, 1.2, -0.7, 0.5)], corner=0.7)
        case(p, "Secondary", [(6.2, 1.5, -0.9, 0.6), (7.0, 1.3, -0.7, 0.6)], corner=0.6)
    with p.group("Lever"):
        p.horn("Accent", [(0, -6.0, 2.7), (0, -7.4, 3.6), (0, -9.6, 3.7), (0, -11.4, 2.9)], [0.6, 0.5, 0.42, 0.55], 8, wide=(1, 0, 0))
    with p.group("Bearings"):
        bearings(p, -3.4, 0.4, 2.7)
    with p.group("Shells"):
        saddle(p, 2.55, -9.8, 4, -0.2, 1.4, 3)
    return p
