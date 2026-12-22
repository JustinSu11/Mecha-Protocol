"""Zero Hour: a clock is sunk into every side. Its hands stand just before twelve."""

from kit.hull import around, block, fan, panel, sides, worn

GRADE = "Forbidden"
COLORS = ("#241c22", "#5f5964", "#5c1a2e", "#17191c", "#4b5056")
GLOW = "#ff0a5a"


def build():
    p = block("ForbiddenFrame3", 12, 7.6)
    for side in sides():
        for hour in fan((0, 0), 6.3, [22.5 + 45 * k for k in range(9)]):
            panel(p, "Primary", side, hour, 9.95, 8, seam=0.3, edge=0.6, cut=2.6)
        panel(p, "Secondary", side, around((0, 0), 4.7, 16), 9.4, 7, seam=0)
        # The hands stand at one minute to twelve.
        for tip, wide in (((-0.45, 4.2), 0.42), ((-0.2, 2.7), 0.7)):
            panel(p, "Glow", side, [(-wide, -0.9), (wide, -0.9), tip], 9.75, 9, seam=0)
    return worn(p, 12)
