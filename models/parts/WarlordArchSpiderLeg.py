"""War Spider: lacquered wine red over black, with brass."""

from kit import spiderleg

GRADE = "Warlord"
COLORS = ("#5a1a2c", "#2e2628", "#c2a15a", "#17191d", "#8d8f92")
GLOW = "#ff3c8c"


def build():
    return spiderleg.high("WarlordArchSpiderLeg", 7)
