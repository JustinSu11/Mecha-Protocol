"""Twister: storm grey bands that wind around cold light."""

from kit import spiderleg2

GRADE = "Cataclysm"
COLORS = ("#5a6872", "#a4b0b4", "#d0c088", "#17191c", "#6f6864")
GLOW = "#28c8ff"


def build():
    return spiderleg2.high("CataclysmArchSpiderLeg3", 9, 3)
