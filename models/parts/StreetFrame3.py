"""Broad arrows run up every side and meet at the corners."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "Street"
COLORS = ("#2f7672", "#c5c0b2", "#c79a3a", "#17191c", "#4b5056")


def build():
    p = block("StreetFrame3", 3, 8.9)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, cut=2.8)
            continue
        for i, low in enumerate((-17.0, -10.5, -4.0, 2.5, 9.0)):
            for way in (1, -1):
                outline = [(0, low), (way * 14, low - 14 * 0.75), (way * 14, low + 6.5 - 14 * 0.75), (0, low + 6.5)]
                panel(p, "Secondary" if i % 2 == 0 else "Primary", side, outline, seam=[0.5, 0, 0.5, 0.12], edge=0.12, cut=2.8)
    return worn(p, 3)
