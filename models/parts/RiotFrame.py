"""Barricade Frame: solid white armor with one slanted orange stripe across every side, like a road barrier."""

from kit.hull import AXES, OUT, block, corners, piece, sides, worn

GRADE = "Riot"
COLORS = ("#c2beb4", "#6d7884", "#c8552a", "#17191c", "#55524d")


def build():
    p = block("RiotFrame", 4, 9.0)
    piece(p, "Primary", corners(3.4) + [(a, OUT - 0.4) for a in AXES])
    for a, b, c in sides():
        piece(p, "Accent", [(a, OUT), (-a, -9), (b + c, 5.2), (-b - c, 5.2)] + corners(3.4))
    return worn(p, 4)
