"""Double Barrel: gun-blue steel with oxblood bands."""

from kit import walkleg2

GRADE = "Siege"
COLORS = ("#434d5c", "#6a5a4c", "#8a2f2a", "#17191c", "#55524d")


def build():
    return walkleg2.leg("SiegeLeg3", 6, 3)
