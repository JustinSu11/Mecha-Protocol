"""Plague Crawler: swamp black and moss, with sick yellow-green seams."""

from kit import spiderleg

GRADE = "Cataclysm"
COLORS = ("#30352b", "#635f42", "#b8cf42", "#17191d", "#8d8f92")
GLOW = "#a8d818"


def build():
    return spiderleg.hooked("CataclysmSpiderLeg", 9)
