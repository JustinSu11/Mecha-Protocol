"""Backhoe Crawler: digger orange and dirty steel."""

from kit import spiderleg2

GRADE = "Salvage"
COLORS = ("#b8662c", "#5c5a54", "#d0c8b0", "#17191c", "#4a3a30")


def build():
    return spiderleg2.hooked("SalvageSpiderLeg3", 2, 3)
