"""Night Terror: two long jaws with teeth, and the fist comes out of the mouth."""

from kit import punch

GRADE = "Forbidden"
COLORS = ("#191625", "#49374f", "#f14b58", "#17191c", "#4b5056")
GLOW = "#a0f06e"


def build():
    return punch.arm("ForbiddenFist2", 12, 2)
