"""A riot shield stands in every side of a dark blue block, with a slit to look through."""

from kit.hull import AXES, OUT, SIDES, block, corners, panel, piece, sides, worn

GRADE = "Riot"
COLORS = ("#33445c", "#b7bcc0", "#c8552a", "#17191c", "#4b5056")
GLOW = "#5aa8ff"


def build():
    p = block("RiotFrame2", 4, 8.9)
    piece(p, "Primary", corners(3.4) + [(a, OUT - 0.6) for a in AXES])
    for side in sides(SIDES):
        panel(p, "Secondary", side, [(-6.4, 4.9), (6.4, 4.9), (5.0, 8.4), (-5.0, 8.4)], OUT, 8.5)
        panel(p, "Secondary", side, [(-6.4, 2.6), (-6.4, -4), (-3.4, -8.4), (3.4, -8.4), (6.4, -4), (6.4, 2.6)], OUT, 8.5)
        panel(p, "Hardware", side, [(-6.2, 2.6), (6.2, 2.6), (6.2, 4.9), (-6.2, 4.9)], OUT - 0.45, 8.5)
        panel(p, "Glow", side, [(-4.6, 3.2), (4.6, 3.2), (4.6, 4.3), (-4.6, 4.3)], OUT - 0.3, 8.5, seam=0)
    return worn(p, 4)
