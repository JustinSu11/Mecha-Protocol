"""Reaper: a long bone blade lies across every side, between dark plates over green light."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "Extinction"
COLORS = ("#2d3133", "#b9ae94", "#7d5a34", "#17191c", "#4b5056")
GLOW = "#46e678"


def build():
    p = block("ExtinctionFrame3", 10, 8.1)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, 9.8, 8.5, edge=0.8, cut=3.0)
            continue
        panel(p, "Secondary", side, [(-11, -11), (2.6, -2.0), (11, 11), (-1.2, 3.4)], 9.95, 8.5, seam=0.9, edge=0.8, cut=3.0)
        for back, corner in (((-1.2, 3.4), (-12, 12)), ((2.6, -2.0), (12, -12))):
            for end in ((-11, -11), (11, 11)):
                border = (end[0] * 1.1, corner[1]) if (end[0] > 0) != (corner[0] > 0) else (corner[0], end[1] * 1.1)
                panel(p, "Primary", side, [back, end, border, corner], 9.8, 8.5, seam=[0.9, 0, 0, 0.6], edge=0.8, cut=3.0)
    return worn(p, 10)
