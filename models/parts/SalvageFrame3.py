"""A green shell held together by a steel strap on every side, each with a lock."""

from kit.hull import AXES, OUT, SIDES, around, block, corners, panel, piece, sides, split, worn

GRADE = "Salvage"
COLORS = ("#5b7050", "#8b8d8c", "#c0913a", "#17191c", "#4b5056")


def build():
    p = block("SalvageFrame3", 2, 8.8)
    for planes, _ in split(corners(2.6) + [(a, OUT - 0.55) for a in AXES], [((1, 0.3, 0.5), -5.5)], 0.55):
        piece(p, "Primary", planes)
    for side in sides(SIDES):
        panel(p, "Secondary", side, [(-2.4, -12), (2.4, -12), (2.4, 12), (-2.4, 12)], 9.7, 8.4)
        panel(p, "Accent", side, around((0, -1), 3.9, 6), 9.85, 8)
        panel(p, "Hardware", side, around((0, -1), 1.5, 6), OUT, 8)
    return worn(p, 2)
