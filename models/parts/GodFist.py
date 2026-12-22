"""Smite: ivory plates that hang free around a golden core."""

from kit import punch

GRADE = "God"
COLORS = ("#e6e0d2", "#b9b0a0", "#c79a3a", "#17191c", "#4b5056")
GLOW = "#fff050"


def build():
    return punch.arm("GodFist", 11, 1)
