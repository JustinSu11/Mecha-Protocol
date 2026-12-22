"""Ivory Hook: two long ivory tusks beside a broad fist."""

from kit import punch

GRADE = "Warlord"
COLORS = ("#5a4334", "#8a7258", "#e0d3b4", "#17191c", "#4b5056")
GLOW = "#ff782d"


def build():
    return punch.arm("WarlordFist2", 7, 2)
