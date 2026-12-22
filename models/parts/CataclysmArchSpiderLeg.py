"""Waterspout: deep sea green, with bright cyan seams."""

from kit import spiderleg

GRADE = "Cataclysm"
COLORS = ("#1f5560", "#5b7f86", "#cfe6e8", "#17191d", "#8d8f92")
GLOW = "#22d6ff"


def build():
    return spiderleg.high("CataclysmArchSpiderLeg", 9)
