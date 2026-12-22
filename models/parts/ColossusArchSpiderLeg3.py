"""Caldera Strider: basalt mountain with lava in its mouth."""

from kit import spiderleg2

GRADE = "Colossus"
COLORS = ("#3e3836", "#6a5a50", "#8c4a34", "#17191c", "#55524d")
GLOW = "#ff5014"


def build():
    return spiderleg2.high("ColossusArchSpiderLeg3", 8, 3)
