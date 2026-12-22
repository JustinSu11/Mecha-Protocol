"""Ziggurat: sandstone blocks and bronze over golden light."""

from kit import spiderleg2

GRADE = "Colossus"
COLORS = ("#8c7a58", "#5a5044", "#b08a48", "#17191c", "#55524d")
GLOW = "#f0b43c"


def build():
    return spiderleg2.high("ColossusArchSpiderLeg2", 8, 2)
