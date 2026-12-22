"""Final Blow: two black cones that meet in a thin bright waist."""

from kit import punch

GRADE = "Forbidden"
COLORS = ("#1f1a22", "#4a3340", "#d9d2c8", "#17191c", "#4b5056")
GLOW = "#ff0a5a"


def build():
    return punch.arm("ForbiddenFist", 12, 1)
