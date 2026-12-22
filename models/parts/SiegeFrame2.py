"""A castle gate: upright oak beams, held by two crossed iron straps on every side."""

from kit.hull import OUT, SIDES, WHOLE, around, block, corners, panel, piece, sides, worn

GRADE = "Siege"
COLORS = ("#6b4c33", "#59626c", "#8a2f2a", "#17191c", "#4b5056")
GLOW = "#ffd9a0"


def build():
    p = block("SiegeFrame2", 6, 8.7)
    for side in sides():
        a, b, c = side
        if a in SIDES:
            for u in (-7.5, -2.5, 2.5, 7.5):
                far = 3 if abs(u) > 5 else 0
                panel(p, "Primary", side, [(u - 2.5 - (far if u < 0 else 0), -12), (u + 2.5 + (far if u > 0 else 0), -12), (u + 2.5 + (far if u > 0 else 0), 12), (u - 2.5 - (far if u < 0 else 0), 12)], 9.4, cut=3.4)
            for x in (1, -1):
                strap = [(b * x + c, 2.6), (-b * x - c, 2.6), (a, 9.75 if x > 0 else 9.65), (-a, -8.8)] + corners(3.4)
                piece(p, "Secondary", strap)
            panel(p, "Glow", side, around((0, 0), 3.2, 8, 0.39), 9.85, 8.8, seam=0)
            panel(p, "Hardware", side, around((0, 0), 2.6, 8, 0.39), OUT, 8.8, seam=0)
        else:
            panel(p, "Secondary", side, WHOLE, 9.7, cut=3.4)
    return worn(p, 6)
