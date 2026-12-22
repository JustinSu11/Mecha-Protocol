"""Goliath Crawler: deep blue and stone grey, with lava in the seams."""

from kit import spiderleg

GRADE = "Colossus"
COLORS = ("#253b52", "#71818e", "#da8235", "#17191d", "#8d8f92")
GLOW = "#ff4a10"


def build():
    return spiderleg.hooked("ColossusSpiderLeg", 8)
