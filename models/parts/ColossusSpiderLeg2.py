"""Cumulus: storm blue and pale grey clouds over blue light."""

from kit import spiderleg2

GRADE = "Colossus"
COLORS = ("#3c4c66", "#8a929c", "#c0a060", "#17191c", "#55524d")
GLOW = "#3c78ff"


def build():
    return spiderleg2.hooked("ColossusSpiderLeg2", 8, 2)
