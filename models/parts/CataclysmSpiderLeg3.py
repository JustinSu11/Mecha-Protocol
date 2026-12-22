"""Rift Crawler: dark red rock, split over glowing cracks."""

from kit import spiderleg2

GRADE = "Cataclysm"
COLORS = ("#54302a", "#7c6a5e", "#c08a54", "#17191c", "#6f6864")
GLOW = "#ff320a"


def build():
    return spiderleg2.hooked("CataclysmSpiderLeg3", 9, 3)
