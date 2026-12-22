"""Nightmare: long fangs close over every side, dark from above and pale from below. Green light burns between them."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "Forbidden"
COLORS = ("#1f2523", "#7f8a76", "#5c1a2e", "#17191c", "#4b5056")
GLOW = "#a0f06e"


def build():
    p = block("ForbiddenFrame2", 12, 7.6)
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, 9.95, 8, edge=0.6, cut=2.6)
            continue
        for way, channel, middles in ((1, "Primary", (-5, 5)), (-1, "Secondary", (-10, 0, 10))):
            panel(p, channel, side, [(-12, way * 6), (12, way * 6), (12, way * 12), (-12, way * 12)], 9.95, 8, seam=0, edge=0.6)
            for u in middles:
                panel(p, channel, side, [(u - 5, way * 6), (u + 5, way * 6), (u, -way * 6)], 9.95, 8, seam=[0, 1.5, 1.5], edge=0.6)
    return worn(p, 12)
