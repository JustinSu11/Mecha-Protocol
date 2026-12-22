"""Bulkhead Four. A low wide gun behind a wall of three thick plates. Four barrels stick out of two square ports."""

from kit.antiair import barrel, bearings, box, boxes, frame, receiver, shield, start, wear

GRADE = "Siege"
MUZZLE = (0, 14.9, 0)
COLORS = ("#4a5240", "#a7793a", "#7c2f28", "#17191c", "#4b5056")
GLOW = "#ffa436"


def build():
    p = start("SiegeFlak3")
    with p.group("Housing"):
        receiver(p, 6, [(-13.0, 2.6, -2.8, 2.8), (-11.0, 3.1, -3.4, 3.4), (-2.4, 3.2, -3.4, 3.4), (1.0, 3.1, -3.1, 3.1)], 0.3)
    with p.group("Four barrels"):
        for x, z in ((-1.65, 1.5), (1.65, 1.5), (-1.65, -1.5), (1.65, -1.5)):
            barrel(p, x, z, 0.0, 14.95, 0.84, 1.6, 2.2, tip="Accent")
    with p.group("Ports"):
        for x in (-1.65, 1.65):
            p.slab("Hardware", frame((x, 6.6, 0), (1, 0, 0), (0, 0, 1)), box(-1.4, -2.9, 1.4, 2.9, 0.4), -3.0, 0.2)
    with p.group("Wall"):
        shield(p, "Primary", 2.6, [(0, -4.6), (5.0, -4.6), (5.8, -3.4), (5.8, 3.0), (4.4, 5.0), (0, 5.0)], 1.3)
        shield(p, "Secondary", 4.1, [(0, -3.8), (4.2, -3.8), (4.8, -3.0), (4.8, 3.0), (4.2, 3.7), (0, 3.7)], 0.9, ((3.7, 4.4, -2.0, 2.0),))
    with p.group("Magazines"):
        boxes(p, "Secondary", (-1.65, 1.65), -9.6, 2.8, 3.2, 3.0, 2.2, 1.4, 1, 6)
    with p.group("Bearings"):
        bearings(p, -1.8)
    wear(p, 6)
    return p
