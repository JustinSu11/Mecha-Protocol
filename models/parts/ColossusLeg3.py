"""Caldera: scorched rock with ash, over running lava."""

from kit import walkleg2

GRADE = "Colossus"
COLORS = ("#3c3230", "#7a6a60", "#a85a34", "#17191c", "#55524d")
GLOW = "#ff5014"


def build():
    return walkleg2.leg("ColossusLeg3", 8, 3)
