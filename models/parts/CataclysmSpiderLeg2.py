"""Tidal Crawler: deep sea teal with foam white crests."""

from kit import spiderleg2

GRADE = "Cataclysm"
COLORS = ("#1f4a52", "#a8bcbc", "#d8c890", "#17191c", "#6f6864")
GLOW = "#28c8ff"


def build():
    return spiderleg2.hooked("CataclysmSpiderLeg2", 9, 2)
