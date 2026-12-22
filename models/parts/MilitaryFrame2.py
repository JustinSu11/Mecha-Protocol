"""Thick tan bricks in even rows, like the reactive armor on a tank."""

from kit.hull import AXES, OUT, SIDES, block, corners, panel, piece, sides, worn

GRADE = "Military"
COLORS = ("#a08c62", "#565a45", "#cfc8ae", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = block("MilitaryFrame2", 5, 8.6)
    piece(p, "Secondary", corners(3.0) + [(a, 9.1) for a in AXES])
    for side in sides():
        rows = (-5.9, 0, 5.9) if side[0] in SIDES else (-4.4, 4.4)
        high = 2.6 if side[0] in SIDES else 3.9
        for v in rows:
            for u in (-4.4, 4.4):
                panel(p, "Primary", side, [(u - 3.9, v - high), (u + 3.9, v - high), (u + 3.9, v + high), (u - 3.9, v + high)], OUT, 8.8, seam=0)
        if side[0] in SIDES:
            panel(p, "Glow", side, [(-0.32, -1.6), (0.32, -1.6), (0.32, 1.6), (-0.32, 1.6)], 9.35, 8.8, seam=0)
    return worn(p, 5)
