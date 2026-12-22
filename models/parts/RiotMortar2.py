"""Crowd Breaker. An eight-sided barrel as wide as a car on a low sled, with a shell on a loading arm."""

from kit.siege import arm, barrel, box, frame, hoop, hub, leaning, plate, sector, start, wear

GRADE = "Riot"
STYLE = "Siege mortar"
COLORS = ("#2f3f55", "#d9dbd6", "#e0b23a", "#17191c", "#4b5056")
GLOW = "#4aa8ff"


def build():
    p = start("RiotMortar2")
    with p.group("Sled"):
        for s in (1, -1):
            plate(p, "Secondary", s * 5.2, [(-8.0, -10), (7.6, -10), (8.6, -8.6), (7.6, -6.4), (3.4, -5.4), (-6.2, -5.4), (-8.6, -7.6)], 2.0, 0.3)
            plate(p, "Glow", s * 7.1, [(-5.6, -8.0), (5.6, -8.0), (5.4, -7.5), (-5.4, -7.5)], 0.3, 0.04)
        for y in (-6.0, 0.0, 6.0):
            p.slab("Hardware", frame((0, y - 0.8, -8.6), (1, 0, 0), (0, 0, 1)), box(-5.6, -1.2, 5.6, 0.8, 0.2), -1.6, 0.1)
    with p.group("Eight-sided barrel"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 12.6, 5.2, 4.05, sides=8, deep=6, steps=((-12.6, 4.6), (-11.4, 5.2)))
        hoop(p, "Primary", -3.6, 0.06, 6.0, 4.07, sides=8, edge=0.5)
        hoop(p, "Accent", -4.6, -3.9, 5.6, 4.8, sides=8, edge=0.15)
        hoop(p, "Hardware", -10.4, -7.6, 5.7, 4.6, sides=8, edge=0.3)
    with p.group("Toothed arc"):
        for s in (1, -1):
            plate(p, "Hardware", s * 5.4, [(-2.8, -5.8), (2.4, -5.8), (1.2, -0.2), (-1.8, -0.2)], 1.0)
            sector(p, s * 6.4, -1.4, -2.6, 4.6, 190, 350, 11, "Accent", 0.8, 1.3)
        hub(p, STYLE, 9.0, 4.8, 7.9, 2.0)
    with p.group("Next shell"):
        arm(p, (-3.6, -7.2, -8.0), (-3.4, -8.4, -1.8), (0, -6.6, 4.4), 4, 2.0, 7.6)
    wear(p, 4)
    return p
