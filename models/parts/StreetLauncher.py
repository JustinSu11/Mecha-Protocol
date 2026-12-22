"""Party Popper: a trumpet of a barrel that opens in three steps, with one giant grenade in it."""

from kit.bazooka import grenade, hoop, loaded, saddle, start, wear
from kit.scatter import case, pipe

GRADE = "Street"
MUZZLE = (0, 13.9, 0)
COLORS = ("#c23a5a", "#2f7fb0", "#e0b13a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetLauncher", 3)
    with p.group("Trumpet"):
        pipe(p, "Primary", -4.6, 3.4, [(0, 2.6), (0.04, 2.8), (0.9, 3.0), (1, 3.4)], z=0)
        pipe(p, "Secondary", 3.2, 8.4, [(0, 3.4), (0.06, 3.7), (0.9, 4.3), (1, 4.1), (1, 3.5), (0.3, 3.4), (0.3, 0.03)], z=0)
        pipe(p, "Primary", 8.0, 13.95, [(0, 4.3), (0.1, 4.6), (0.92, 6.3), (1, 6.2), (1, 5.6), (0, 3.6)], z=0)
        hoop(p, "Accent", 7.7, 8.6, 4.75, 3.5)
        hoop(p, "Accent", 13.0, 13.95, 6.6, 5.7, edge=0.3)
        hoop(p, "Accent", 2.8, 3.6, 3.9, 3.0)
        loaded(p, 3, 12.8, 3.3, 0, 7.4)
    with p.group("Body"):
        case(p, "Secondary", [(-13.4, 2.2, -2.4, 2.4), (-11.6, 3.3, -3.4, 3.6), (-6.0, 3.5, -3.5, 3.8), (-4.0, 2.9, -3.0, 3.0)], corner=0.6)
        pipe(p, "Hardware", -13.95, -12.8, [(0, 1.4), (0.3, 1.8), (1, 1.8)], z=0, sides=8)
        case(p, "Primary", [(-10.6, 3.65, -1.4, 3.95), (-9.6, 3.65, -1.4, 3.95)], corner=0.5)
        case(p, "Primary", [(-8.8, 3.7, -1.4, 4.05), (-7.8, 3.7, -1.4, 4.05)], corner=0.5)
    wear(p, 3)
    with p.group("Bearings"):
        saddle(p, -1.6, 0, 2.8, 3.2)
    with p.group("Grenades"):
        for x in (-1.5, 1.5):
            grenade(p, (x, -7.8, 5.2), (x, -0.8, 4.7), 1.35, 3)
        for y in (-6.8, -3.0):
            case(p, "Hardware", [(y, 3.0, 2.6, 5.0), (y + 0.8, 3.0, 2.6, 5.0)], corner=0.3)
    return p
