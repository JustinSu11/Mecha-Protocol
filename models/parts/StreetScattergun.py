"""Street Sweeper: an over and under. Both barrels get narrower in two clear steps, and a comb runs along the top."""

from kit.scatter import case
from kit.shotgun import bar, bearings, choke, clamp, receiver, rib, saddle, start, wear

GRADE = "Street"
MUZZLE = (0, 11.9, 0.9)
COLORS = ("#2f6350", "#a3352a", "#d08a2a", "#17191c", "#4b5056")


def build():
    p = start("StreetScattergun")
    top, low = 2.2, -0.4
    with p.group("Receiver"):
        receiver(p, 3, [(-11.7, 1.4, -1.0, 2.2), (-9.8, 1.9, -2.4, 3.4), (-3.2, 2.0, -2.4, 3.7), (-1.6, 1.8, -2.0, 3.6)], 0.4)
    wear(p, 3)
    with p.group("Barrels"):
        for z in (top, low):
            choke(p, "Hardware", -2.2, 11.95, 1.3, 0, z, "Accent")
        clamp(p, 5.8, 1.45, low - 1.35, top + 1.3, "Accent", 0.8, 0.7)
    with p.group("Comb"):
        rib(p, "Primary", -1.4, 6.6, top + 0.95, 0.3, 8, 0.5)
    with p.group("Front"):
        case(p, "Primary", [(-1.4, 1.75, low - 1.5, 0.9), (2.4, 1.65, low - 1.4, 0.8), (5.2, 1.4, low - 1.1, 0.6)], corner=0.5)
        bar(p, "Accent", 1.72, -0.8, 3.2, low - 0.2, 0.4, 0.25)
    with p.group("Bearings"):
        bearings(p, -3.0, 0.4, 1.8)
    with p.group("Shells"):
        saddle(p, 1.8, -10.1, 4, 0.2, 1.45, 3)
    return p
