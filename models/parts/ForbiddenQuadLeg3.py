"""Blind Eye: violet black crescents around a cold light."""

from kit import quadleg2

GRADE = "Forbidden"
COLORS = ("#1a1a24", "#3a3850", "#8a8494", "#17191c", "#4b5056")
GLOW = "#af78ff"


def build():
    return quadleg2.leg("ForbiddenQuadLeg3", 12, 3)
