"""Cloudbreaker. A long stone-grey gun with four steps in its armor, like a tower on its side. Rounds stand upright on both flanks."""

from kit.antiair import barrel, bearings, case, receiver, sidesaddle, start, wear

GRADE = "Colossus"
MUZZLE = (0, 14.9, 0)
COLORS = ("#8fa3ad", "#2d4456", "#c8603a", "#17191c", "#4b5056")
GLOW = "#4a8dff"


def build():
    p = start("ColossusFlak")
    with p.group("Housing"):
        receiver(p, 8, [(-14.0, 2.0, -2.6, 2.4), (-11.6, 2.8, -3.4, 3.4), (-3.0, 3.1, -3.2, 3.6), (0.8, 2.9, -2.6, 2.6)], 0.4)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, 0.0, 14.95, 0.95, 1.7, 2.6, tip="Accent")
    with p.group("Stepped armor"):
        for y0, y1, w, h in ((1.2, 4.2, 3.2, 2.0), (4.6, 7.4, 3.0, 1.7), (7.8, 10.4, 2.85, 1.45)):
            case(p, "Primary", [(y0, w, -h, h), (y1, w - 0.1, -h + 0.1, h - 0.1)], corner=0.4)
        case(p, "Glow", [(1.4, 2.8, -1.2, 1.2), (10.2, 2.7, -1.1, 1.1)], corner=0.4)
        case(p, "Secondary", [(1.0, 1.2, 1.6, 3.0), (6.0, 1.0, 1.5, 2.2)], corner=0.3)
    with p.group("Rounds"):
        sidesaddle(p, 2.9, (-10.6, -9.0, -7.4), 0.2, 8, 0.72, 6.6)
    with p.group("Bearings"):
        bearings(p)
    wear(p, 8)
    return p
