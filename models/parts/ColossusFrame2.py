"""Living Mountain: six-sided stone columns, as basalt grows, with teal light between them."""

import math

from kit.hull import OUT, block, corners, piece, worn

GRADE = "Colossus"
COLORS = ("#565d5e", "#6f6a5c", "#b08d57", "#17191c", "#4b5056")
GLOW = "#3cdcbe"


def build():
    p = block("ColossusFrame2", 8, 8.8)
    wide = 6.6
    for row in range(-2, 3):
        for column in range(-2, 3):
            x, y = wide * (column + row % 2 / 2) + 0.9, wide * 0.866 * row
            # Every column ends at its own height, but never outside of the block.
            low = 0.9 * ((column * 2 + row * 3) % 3) / 2
            planes = [((math.cos(math.radians(60 * i)), math.sin(math.radians(60 * i)), 0), wide / 2 - 0.36 + x * math.cos(math.radians(60 * i)) + y * math.sin(math.radians(60 * i))) for i in range(6)]
            if abs(x) - wide / 2 < OUT and abs(y) - wide / 2 < OUT:
                piece(p, "Secondary" if (row + column * 2) % 5 == 0 else "Primary", planes + [((0, 0, 1), OUT - low), ((0, 0, -1), OUT - low)] + corners(3.0))
    return worn(p, 8)
