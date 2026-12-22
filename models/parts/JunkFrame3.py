"""A block with two of its panels gone, so that the rim and the strut inside show."""

from kit.hull import WHOLE, block, corners, panel, piece, sides, wedge, worn

GRADE = "Junk"
COLORS = ("#4f7f7a", "#7a4a34", "#c79a35", "#17191c", "#4b5056")


def build():
    p = block("JunkFrame3", 1, 7.0)
    for i, side in enumerate(sides()):
        a, b, c = side
        if i not in (2, 3):
            panel(p, "Secondary" if i in (4, 5) else "Primary", side, WHOLE, seam=0, edge=0.5, cut=2.4, tilt=(0.03, -0.02))
            continue
        # The panel is gone. What is left are its bent rim and the strut behind it.
        for u, v in ((b, c), (-b, c), (c, b), (-c, b)):
            slant = 0.12 if u in (b, -c) else -0.1
            piece(p, "Primary", wedge(a, b, c, 0.5) + [(-u + v * slant, -6.8), (v - u, 0), (-v - u, 0), (-a, -7)] + corners(2.4))
        way = 1 if i == 2 else -1
        piece(p, "Accent", [(a, 8.7), (-a, -6), (b * way + c, 1.9), (-b * way - c, 1.9), (b, 7.4), (-b, 7.4), (c, 7.4), (-c, 7.4)])
    return worn(p, 1)
