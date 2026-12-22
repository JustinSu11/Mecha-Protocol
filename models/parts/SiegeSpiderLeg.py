"""Trench Crawler: brick red and mud grey with brass."""

from kit import spiderleg

GRADE = "Siege"
COLORS = ("#874c34", "#625f5b", "#dbb570", "#17191d", "#8d8f92")


def build():
    return spiderleg.hooked("SiegeSpiderLeg", 6)
