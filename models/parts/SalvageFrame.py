"""Patched Frame: a worn yellow shell, cut slantwise, with one gray sheet welded over the damage on every side."""

from kit.hull import OUT, block, corners, piece, sides, split, worn

GRADE = "Salvage"
COLORS = ("#a87a2c", "#7c7f80", "#c9c6bd", "#17191c", "#4a3a26")


def build():
    p = block("SalvageFrame", 2, 8.9)
    for planes, _ in split(corners(2.4), [((1, 0.35, 0.8), 1.0)], 0.55):
        piece(p, "Primary", [*planes, *[(a, OUT - 0.35) for a, _, _ in sides()]])
    for i, (a, b, c) in enumerate(sides()):
        x, y = (2.6, -2.8) if i % 2 else (-2.4, 2.6)
        sheet = [(b, x + 4.2), (-b, 4.2 - x), (c, y + 3.4), (-c, 3.4 - y), (b + c, x + y + 6.2), (-b - c, 6.2 - x - y)]
        piece(p, "Secondary", [(a, OUT), (-a, -9), *sheet])
    return worn(p, 2)
