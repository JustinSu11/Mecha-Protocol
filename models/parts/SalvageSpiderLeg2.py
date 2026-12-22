"""Forklift Crawler: forklift yellow over dark steel, with a straight mast."""

from kit import spiderleg2

GRADE = "Salvage"
COLORS = ("#c79a2e", "#4c5258", "#b8482e", "#17191c", "#4a3a30")


def build():
    return spiderleg2.hooked("SalvageSpiderLeg2", 2, 2)
