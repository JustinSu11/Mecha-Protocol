"""A freight container: ribbed walls between steel corners, as on a real one."""

from kit.hull import OUT, SIDES, block, corners, panel, piece, sides, worn

GRADE = "Salvage"
COLORS = ("#2f5d7c", "#8a8f92", "#c9c6bd", "#17191c", "#4b5056")


def build():
    p = block("SalvageFrame2", 2, 8.2)
    for x in (1, -1):
        for y in (1, -1):
            for z in (1, -1):
                piece(p, "Secondary", [((-x, 0, 0), -6.2), ((0, -y, 0), -6.2), ((0, 0, -z), -6.2)] + corners(1.8))
    for side in sides():
        # The rails between the corners.
        for u, v, w, h in ((0, 8, 6.2, 2), (0, -8, 6.2, 2), (8, 0, 2, 6.2), (-8, 0, 2, 6.2)):
            reach = [(u - w - (4 if u < 0 else 0), v - h - (4 if v < 0 else 0)), (u + w + (4 if u > 0 else 0), v + h + (4 if v > 0 else 0))]
            (x0, y0), (x1, y1) = reach
            panel(p, "Primary", side, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], OUT - 0.45, edge=0, cut=2.6)
        if side[0] in SIDES:
            for u in (-4.5, -1.5, 1.5, 4.5):
                panel(p, "Primary", side, [(u - 1.4, -6), (u + 1.4, -6), (u + 1.4, 6), (u - 1.4, 6)], 9.1)
        else:
            panel(p, "Primary", side, [(-6, -6), (6, -6), (6, 6), (-6, 6)], 9.1)
    return worn(p, 2)
