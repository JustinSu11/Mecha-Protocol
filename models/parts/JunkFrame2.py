"""A crushed bale: three slabs of different wrecks pressed together, none of them straight."""

from kit.hull import block, corners, piece, split, worn

GRADE = "Junk"
COLORS = ("#55684a", "#b9ad8e", "#8a3b2c", "#17191c", "#4b5056")


def build():
    p = block("JunkFrame2", 1, 8.7)
    hull = corners(2.2)
    left, rest = split(hull, [((1, 0.14, 0.2), -3.4)], 0.6)
    middle, right = split(rest[0], [((1, -0.16, -0.12), 3.6)], 0.6)
    piece(p, "Secondary", middle[0])
    for planes, side in split(left[0], [((0.1, 0.2, 1), 2.6)], 0.6):
        piece(p, "Primary" if side[0] < 0 else "Accent", planes)
    for planes, _ in split(right[0], [((0.1, 1, -0.25), -2.0)], 0.6):
        piece(p, "Primary", planes)
    return worn(p, 1)
