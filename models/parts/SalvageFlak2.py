"""Muffler Twins. Two pierced exhaust covers over fat barrels. Curved magazines hang below like banana clips."""

from kit.antiair import bearings, boxes, jacket, pipe, receiver, slots, start, wear

GRADE = "Salvage"
MUZZLE = (0, 14.9, 0)
COLORS = ("#4d7a78", "#b9552e", "#c2a04a", "#17191c", "#6d6a66")


def build():
    p = start("SalvageFlak2")
    with p.group("Housing"):
        receiver(p, 2, [(-13.2, 2.2, -1.8, 2.2), (-11.0, 3.0, -2.6, 3.0), (-2.0, 3.2, -2.6, 3.0), (0.4, 3.0, -2.2, 2.4)], 0.35)
    with p.group("Fat barrels"):
        for x in (-1.8, 1.8):
            pipe(p, "Hardware", 0.0, 12.4, [(0, 1.2), (1, 1.2)], x, 0, sides=28)
            jacket(p, "Accent", x, 0, 1.6, 10.2, 1.68, 5, 7, 20)
            slots(p, x, 0, 11.2, 1.4, 2, 2, "Hardware", "Secondary")
    with p.group("Magazines"):
        boxes(p, "Secondary", (-1.6, 1.6), -10.0, -2.0, 3.0, 4.6, 2.0, 1.8, -1, 2)
    with p.group("Handle"):
        p.bent("Hardware", [(0, -9.6, 2.8), (0, -9.0, 4.6), (0, -5.0, 4.6), (0, -4.4, 2.8)], [0.9] * 4, 0.6, (1, 0, 0), 0.1)
    with p.group("Bearings"):
        bearings(p)
    wear(p, 2)
    return p
