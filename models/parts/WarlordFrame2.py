"""Elephant Guard: a tall ivory plate in every side, gripped by two dark ones. The seams burn orange."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "Warlord"
COLORS = ("#3a3d44", "#c4b697", "#a5803f", "#17191c", "#4b5056")
GLOW = "#ff782d"


def build():
    p = block("WarlordFrame2", 7, 8.9)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, cut=3.0)
            continue
        panel(p, "Secondary", side, [(0, -12), (5.0, 1.5), (2.6, 12), (-2.6, 12), (-5.0, 1.5)], seam=0.7, cut=3.0)
        for way in (1, -1):
            panel(p, "Primary", side, [(0, -12), (way * 14, -12), (way * 14, 4.4), (way * 5.0, 1.5)], seam=[0, 0, 0.35, 0.7], cut=3.0)
            panel(p, "Primary", side, [(way * 5.0, 1.5), (way * 14, 4.4), (way * 14, 12), (way * 2.6, 12)], seam=[0.35, 0, 0, 0.7], cut=3.0)
    return worn(p, 7)
