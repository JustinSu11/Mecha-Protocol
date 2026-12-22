"""Scrap Frame: panels of three wrecks welded into one block, and one corner that nobody found a panel for."""

from kit.hull import between, block, corners, piece, split, worn

GRADE = "Junk"
COLORS = ("#8a4a2b", "#3f5f70", "#c79a35", "#17191c", "#4b5056")


def build():
    p = block("JunkFrame", 1, 8.7)
    hull = corners(2.2)
    # The lower half leans: its seams are slanted, because no two panels came from the same machine.
    low, high = split(hull, [((0.16, 0.1, 1), 1.2)], 0.6)
    for planes, side in split(low[0], [((1, 0.12, 0.2), -2.4)], 0.6):
        piece(p, "Primary" if side[0] > 0 else "Secondary", planes)
    for planes, side in split(high[0], [((0.1, 1, -0.15), 3.4), ((1, -0.1, 0.1), 3.6)], 0.6):
        if side == (1, 1):
            piece(p, "Hardware", [*planes, *[(n, d - 1.6) for n, d in (((1, 0, 0), 9.95), ((0, 1, 0), 9.95), ((0, 0, 1), 9.95))]])
            continue
        piece(p, {(-1, -1): "Primary", (-1, 1): "Secondary", (1, -1): "Accent"}[side], planes)
    return worn(p, 1)
