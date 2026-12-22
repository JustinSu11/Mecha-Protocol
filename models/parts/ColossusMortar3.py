"""Titan's Grip. Two giant steel hands close around a six-sided pipe and lift it off the ground."""

from mathutils import Vector

from kit.siege import FLOOR, barrel, frame, hoop, leaning, ring, shell, spot, start, turntable, wear

GRADE = "Colossus"
STYLE = "Mortar"
COLORS = ("#2f3a3d", "#a8452c", "#b5703c", "#17191c", "#4b5056")
GLOW = "#f0b93c"


def build():
    p = start("ColossusMortar3")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.6, 12)
    with p.group("Six-sided pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 14.2, 3.7, 2.6, sides=6, deep=6, steps=((-14.2, 4.3), (-9.6, 3.9), (-4.6, 3.6)))
        hoop(p, "Glow", -9.9, -9.4, 4.25, 3.4, sides=6, edge=0.1)
        hoop(p, "Secondary", -3.0, 0.06, 4.7, 2.62, sides=6, edge=0.45)
        hoop(p, "Accent", -3.6, -3.0, 4.3, 3.2, sides=6, edge=0.1)
        ring(p, "Hardware", -15.4, -14.0, [(0, 2.6), (0.4, 3.2), (1, 3.4)], sides=6)
    with p.group("Steel hands"):
        for s in (1, -1):
            p.horn("Secondary", [(s * 5.2, -1.6, FLOOR), (s * 6.4, -1.8, -4.6), (s * 5.6, -0.6, -0.8)], [2.0, 1.7, 1.9], 6, 0.8)
            with p.placed(leaning(STYLE)):
                p.slab("Secondary", frame((s * 4.5 - 0.5, 0, 0), (0, 1, 0), (0, 0, 1)), [(-11.6, -0.6), (-4.4, 0.2), (-4.0, 1.8), (-5.0, 2.8), (-11.0, 2.8)], 1.0, 0.2)
            for back in (9.6, 7.4, 5.2):
                a, b, c = (spot(STYLE, back, z, s * x) for z, x in ((1.6, 4.5), (-1.6, 4.9), (-3.9, 2.2)))
                p.horn("Accent", [a, b, c], [0.95, 0.95, 0.6], 6, 0.85)
                for q in (b,):
                    p.turned("Hardware", q - Vector((0.0, 0.5, 0.9)), q + Vector((0.0, 0.5, 0.9)), [(0, 0.85), (0.2, 1.1), (0.8, 1.1), (1, 0.85)], 14)
    with p.group("Shells"):
        for x in (-3.4, 0, 3.4):
            shell(p, (x, 7.0 if x else 7.4, FLOOR - 0.1), (x, 7.0 if x else 7.4, FLOOR + 5.4), 1.3, 8)
    wear(p, 8)
    return p
