"""Forked Lightning: storm blue and steel, with electric blue seams."""

from kit import spiderleg

GRADE = "Colossus"
COLORS = ("#2c3a66", "#5d6f8f", "#e8d27a", "#17191d", "#8d8f92")
GLOW = "#3a7dff"


def build():
    return spiderleg.high("ColossusArchSpiderLeg", 8)
