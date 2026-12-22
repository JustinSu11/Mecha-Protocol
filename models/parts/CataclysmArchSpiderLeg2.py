"""Wildfire: smoke black and crimson tongues over a pink fire."""

from kit import spiderleg2

GRADE = "Cataclysm"
COLORS = ("#2e2226", "#8c2c38", "#d08a4c", "#17191c", "#6f6864")
GLOW = "#ff3270"


def build():
    return spiderleg2.high("CataclysmArchSpiderLeg2", 9, 2)
