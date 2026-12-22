"""Fender Crawler: a beige car fender and a plum panel, both rusting."""

from kit import spiderleg2

GRADE = "Junk"
COLORS = ("#a89878", "#5a3c4c", "#6c8a7c", "#17191c", "#3c2a20")


def build():
    return spiderleg2.hooked("JunkSpiderLeg3", 1, 3)
