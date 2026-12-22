"""Scrap Whistle. Two pipes through a crooked plate cut from a truck door. One curved magazine stands on each side of the roof."""

from kit.antiair import barrel, bearings, boxes, collars, receiver, shield, start, wear

GRADE = "Junk"
MUZZLE = (0, 14.9, 0)
COLORS = ("#3f6b78", "#b0452c", "#c2913d", "#17191c", "#6d6a66")


def build():
    p = start("JunkFlak2")
    with p.group("Housing"):
        receiver(p, 1, [(-12.8, 2.6, -2.4, 2.0), (-10.6, 3.2, -2.8, 2.4), (-2.0, 3.2, -2.8, 2.4), (0.0, 2.9, -2.4, 2.0)], 0.35)
    with p.group("Barrels"):
        for x in (-1.75, 1.75):
            barrel(p, x, 0, -0.5, 14.9, 0.85, 2.0, 2.2, tip="Accent")
            collars(p, "Secondary" if x > 0 else "Hardware", x, 0, 4.4, 11.4, 5, 1.2, 0.7)
    with p.group("Truck door"):
        shield(p, "Secondary", 2.6, [(0, -4.4), (3.6, -4.0), (5.4, -1.6), (5.0, 3.6), (2.6, 5.0), (0, 4.6)], 0.8, lean=-8)
        for x, z in ((4.2, 2.6), (-4.2, 2.6), (3.6, -2.8), (-3.6, -2.8)):
            p.turned("Hardware", (x, 2.4, z), (x, 3.7, z), [(0, 0.5), (0.7, 0.5), (1, 0.35)], 8)
    with p.group("Magazines"):
        boxes(p, "Primary", (-1.7, 1.7), -9.0, 2.0, 2.8, 3.8, 1.8, 1.6, 1, 1)
    with p.group("Bearings"):
        bearings(p)
    wear(p, 1)
    return p
