"""Gravity Well: a thin arm inside a huge tilted ring."""

from kit import punch

GRADE = "Forbidden"
COLORS = ("#15161f", "#353a55", "#b7a6e0", "#17191c", "#4b5056")
GLOW = "#af78ff"


def build():
    return punch.arm("ForbiddenFist3", 12, 3)
