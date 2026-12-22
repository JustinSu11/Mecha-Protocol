"""Thunderhead: a bolt of blue light splits every side of a storm-gray block."""

from kit.hull import SIDES, WHOLE, block, panel, sides, worn

GRADE = "Colossus"
COLORS = ("#2c3a55", "#8e98a6", "#b08d57", "#17191c", "#4b5056")
GLOW = "#4a8dff"


def build():
    p = block("ColossusFrame3", 8, 8.8)
    bolt, thin = 1.1, 0.25
    for side in sides():
        if side[0] not in SIDES:
            panel(p, "Primary", side, WHOLE, cut=3.2)
            continue
        for way, channel in ((1, "Primary"), (-1, "Secondary")):
            upper = [(5.0, 12), (-12, 12), (-12, -4.2), (-3.4, -1.3)]
            lower = [(3.4, 1.3), (-12, -4.2), (-12, -12), (-5.0, -12)]
            panel(p, channel, side, [(way * x, way * y) for x, y in upper], seam=[0, 0, thin, bolt], cut=3.2)
            panel(p, channel, side, [(way * x, way * y) for x, y in lower], seam=[thin, 0, 0, bolt], cut=3.2)
    return worn(p, 8)
