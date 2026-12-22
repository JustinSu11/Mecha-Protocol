"""Roll Cage: thick gray cage bars around every edge, with a red panel set back between them."""

from kit.hull import OUT, block, corners, piece, sides, wedge, worn

GRADE = "Street"
COLORS = ("#93342c", "#b9b4a6", "#c79a3a", "#17191c", "#55524d")


def build():
    p = block("StreetFrame", 3, 8.4)
    for i, (a, b, c) in enumerate(sides()):
        piece(p, "Primary", [(a, 9.35), (-a, -8), (b, 6.5), (-b, 6.5), (c, 6.5), (-c, 6.5), (b + c, 10.6), (-b - c, 10.6), (b - c, 10.6), (c - b, 10.6)])
        # Four bars around the panel, mitered at the corners.
        for u, v in ((b, c), (-b, c), (c, b), (-c, b)):
            piece(p, "Secondary", wedge(a, b, c, 0) + [(-u, -7.0), (v - u, 0), (-v - u, 0)] + corners(2.8))
    return worn(p, 3)
