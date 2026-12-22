"""Bunker Block: four massive corner towers around slate walls that sit deep between them, each with a slit."""

from kit.hull import OUT, SIDES, block, corners, piece, sides, worn

GRADE = "Siege"
COLORS = ("#4b5765", "#6a5646", "#8a2f2a", "#17191c", "#55524d")
GLOW = "#ffd9a0"


def build():
    p = block("SiegeFrame", 6, 8.0)
    for x, y in ((SIDES[0], SIDES[2]), (SIDES[2], SIDES[1]), (SIDES[1], SIDES[3]), (SIDES[3], SIDES[0])):
        piece(p, "Primary", [(-x, -4.3), (-y, -4.3)] + corners(3.4))
    for a, b, c in sides():
        if a.z:
            # The lid and the floor fill the cross between the towers.
            piece(p, "Secondary", [(a, 9.6), (-a, -7), (b, 9.2), (-b, 9.2), (c, 3.9), (-c, 3.9)])
            piece(p, "Secondary", [(a, 9.6), (-a, -7), (b, 3.9), (-b, 3.9), (c, 9.2), (-c, -4.3)])
            piece(p, "Secondary", [(a, 9.6), (-a, -7), (b, 3.9), (-b, 3.9), (-c, 9.2), (c, -4.3)])
            continue
        for low, high in ((-9.2, 1.4), (3.0, 9.2)):
            piece(p, "Secondary", [(a, 8.9), (-a, -7), (b, 3.9), (-b, 3.9), (c, high), (-c, -low)])
        piece(p, "Glow", [(a, 8.3), (-a, -7), (b, 2.4), (-b, 2.4), (c, 2.5), (-c, -1.9)])
    return worn(p, 6)
