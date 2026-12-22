"""Collapsed Star: broken black shells around a violet core."""

from kit import walkleg2

GRADE = "Forbidden"
COLORS = ("#17141f", "#383048", "#a090d0", "#101114", "#4b5056")
GLOW = "#9650ff"


def build():
    return walkleg2.leg("ForbiddenLeg3", 12, 3)
