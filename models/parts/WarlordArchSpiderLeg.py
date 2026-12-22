"""War Spider: dark hunting green, with green light in the seams."""

from kit import spiderleg

GRADE = "Warlord"
COLORS = ("#2f4a2a", "#2b2f28", "#c2a15a", "#17191d", "#8d8f92")
GLOW = "#6fe02c"


def build():
    return spiderleg.high("WarlordArchSpiderLeg", 7)
