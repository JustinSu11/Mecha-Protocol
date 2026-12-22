"""Drain Lobber. A square concrete-drain pipe in a rusty sled. One jack in front pushes it up, and a shell hangs ready behind it."""

from kit.siege import FLOOR, arm, barrel, box, frame, hoop, leaning, piston, plate, shell, spot, start, strut, turntable, wear

GRADE = "Junk"
STYLE = "Mortar"
COLORS = ("#7c7a45", "#a84a2a", "#b9b3a2", "#17191c", "#6d6a66")


def build():
    p = start("JunkMortar3")
    with p.group("Turntable"):
        turntable(p, "Hardware", 7.2, 8)
    with p.group("Sled"), p.placed(leaning(STYLE)):
        for s in (1, -1):
            plate(p, "Secondary", s * 3.4, [(-15.6, -4.0), (-3.4, -3.4), (-2.6, -1.0), (-4.6, 0.6), (-14.6, 2.2), (-15.8, 0.6)], 0.9)
        for y in (-14.4, -9.4, -4.4):
            p.slab("Hardware", frame((0, y - 0.5, -3.4), (1, 0, 0), (0, 0, 1)), box(-4.4, -0.9, 4.4, 0.5, 0.2), -1.0, 0.1)
    with p.group("Drain pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 14.8, 3.6, 2.6, sides=8, deep=6)
        for y in (-13.6, -9.8, -6.0):
            hoop(p, "Primary", y - 0.6, y + 0.6, 4.15, 3.3, sides=8, edge=0.25)
        hoop(p, "Accent", -2.4, 0.06, 4.5, 2.62, sides=8, edge=0.4)
    with p.group("Jack"):
        at = spot(STYLE, 5.0, -3.4)
        for s in (1, -1):
            strut(p, "Hardware", (s * 3.9, -2.6, FLOOR - 0.2), spot(STYLE, 14.0, 0, s * 3.9), 0.8)
        piston(p, (0, 6.7, FLOOR + 0.8), at, 1.25, 0.5)
        p.slab("Secondary", frame((0, 0, FLOOR - 0.1), (1, 0, 0), (0, 1, 0)), box(-2.6, 4.6, 2.6, 8.4, 0.8), 0.9, 0.15)
    with p.group("Next shell"):
        arm(p, (0, -6.0, -9.0), (0, -8.6, -1.0), (0, -6.4, 5.6), 1, 1.55, 7.4)
    with p.group("Spare shells"):
        for s in (1, -1):
            shell(p, (s * 6.3, 1.6, FLOOR - 0.1), (s * 6.3, 1.6, FLOOR + 6.6), 1.35, 1)
    wear(p, 1)
    return p
