"""Checkpoint. A giant white barrel behind a sloped riot shield with a slit. Two pistons tilt it."""

import math

from mathutils import Matrix

from kit.siege import FLOOR, barrel, box, frame, hoop, hub, leaning, piston, plate, ring, spot, start, turntable, wear

GRADE = "Riot"
STYLE = "Siege mortar"
COLORS = ("#c9cac5", "#2f5d8c", "#c8552a", "#17191c", "#4b5056")
GLOW = "#4aa8ff"


def build():
    p = start("RiotMortar")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.6, 12)
    with p.group("Barrel"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 13.0, 4.9, 4.05, deep=6, steps=((-13.0, 4.5), (-11.8, 4.9)), sides=40)
        hoop(p, "Secondary", -8.8, -6.4, 5.35, 4.4, sides=40, edge=0.25)
        hoop(p, "Hardware", -1.9, 0.06, 5.5, 4.07, sides=40, edge=0.4)
        hoop(p, "Accent", -2.9, -2.1, 5.2, 4.4, sides=40, edge=0.12)
        ring(p, "Hardware", -14.0, -12.6, [(0, 2.8), (0.4, 3.6), (1, 4.1)], sides=8)
    with p.group("Riot shield"):
        for s in (1, -1):
            plate(p, "Hardware", s * 3.6, [(3.0, FLOOR - 0.2), (7.4, FLOOR - 0.2), (7.4, -6.0), (5.8, -6.0)], 1.2)
        with p.placed(Matrix.Translation((0, 7.6, -5.4)) @ Matrix.Rotation(math.radians(14), 4, "X")):
            p.slab("Primary", frame((0, -0.6, 0), (1, 0, 0), (0, 0, 1)), [(-6.0, -3.2), (6.0, -3.2), (6.6, -1.6), (6.6, 3.4), (5.0, 5.2), (-5.0, 5.2), (-6.6, 3.4), (-6.6, -1.6)], -1.0, 0.25)
            p.slab("Glow", frame((0, 0.3, 0), (1, 0, 0), (0, 0, 1)), box(-4.0, 2.3, 4.0, 3.0, 0.2), -0.25, 0.04)
            p.slab("Secondary", frame((0, 0.3, 0), (1, 0, 0), (0, 0, 1)), box(-6.0, -1.4, 6.0, 0.8, 0.3), -0.3, 0.05)
    with p.group("Pistons"):
        for s in (1, -1):
            piston(p, (s * 6.2, -6.2, FLOOR + 0.8), spot(STYLE, 5.4, 1.6, s * 5.0), 0.95, 0.55)
    with p.group("Bearing"):
        for s in (1, -1):
            plate(p, "Hardware", s * 5.5, [(-3.6, FLOOR - 0.1), (4.4, FLOOR - 0.1), (2.2, -2.6), (-1.6, -2.6)], 1.3)
        hub(p, STYLE, 10.6, 4.6, 7.9, 2.0)
    wear(p, 4)
    return p
