"""Ice Shelf: glacier white-blue over navy stone."""

from kit import spiderleg2

GRADE = "Colossus"
COLORS = ("#8ea8b8", "#2e3e54", "#d8e0e4", "#17191c", "#55524d")
GLOW = "#5a96f0"


def build():
    return spiderleg2.hooked("ColossusSpiderLeg3", 8, 3)
