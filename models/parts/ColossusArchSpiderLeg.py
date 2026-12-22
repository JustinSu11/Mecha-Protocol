"""Crag Walker: weathered moss stone and slate, with bronze."""

from kit import spiderleg

GRADE = "Colossus"
COLORS = ("#4a5e50", "#6a706c", "#b08d57", "#17191d", "#8d8f92")
GLOW = "#1ec8a8"


def build():
    return spiderleg.high("ColossusArchSpiderLeg", 8)
