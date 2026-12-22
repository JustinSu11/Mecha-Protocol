"""Every side is a flat pyramid of four plates, so that shots slide off."""

from kit.hull import SIDES, around, block, panel, sides, worn

GRADE = "Military"
COLORS = ("#4a5b6b", "#8f9698", "#cfc8ae", "#17191c", "#4b5056")
GLOW = "#ffe27a"


def build():
    p = block("MilitaryFrame3", 5, 8.0)
    for side in sides():
        low = -2.2 if side[0] in SIDES else 0
        tip, ends = (0, low), [(-10, -10), (10, -10), (10, 10), (-10, 10)]
        for i, away in enumerate(((0, 1), (-1, 0), (0, -1), (1, 0))):
            a, b = ends[i], ends[(i + 1) % 4]
            k = 0.15
            lean = (-away[0] * k, -away[1] * k)
            # The three points of the plate, and how high its middle lies so that all four meet in the tip.
            x, y = (sum(q[j] for q in (tip, a, b)) / 3 for j in (0, 1))
            top = 9.95 + lean[0] * (tip[0] - x) + lean[1] * (tip[1] - y)
            panel(p, "Secondary" if away == (0, 1) and side[0] in SIDES else "Primary", side, [tip, a, b], top, 6, tilt=lean, cut=3.0)
        if side[0] in SIDES:
            panel(p, "Hardware", side, around(tip, 1.7, 4), 9.95, 8)
            panel(p, "Glow", side, around(tip, 0.75, 4), 9.95, 8, seam=0)
    return worn(p, 5)
