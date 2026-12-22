"""Storm Pillar: rain-dark slate and pewter, with copper belts."""

from kit import walkleg2

GRADE = "Colossus"
COLORS = ("#37424f", "#666c74", "#a8653e", "#17191c", "#55524d")
GLOW = "#3c78ff"


def build():
    return walkleg2.leg("ColossusLeg2", 8, 2)
