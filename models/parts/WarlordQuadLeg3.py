"""Ridgeback: dark hide green with bone spines."""

from kit import quadleg2

GRADE = "Warlord"
COLORS = ("#26301f", "#b8ac8c", "#6a4a28", "#17191c", "#4b5056")
GLOW = "#7ddc3c"


def build():
    return quadleg2.leg("WarlordQuadLeg3", 7, 3)
