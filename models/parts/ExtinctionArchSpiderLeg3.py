"""Glacier Spider: pale ice crystals over blue light."""

from kit import spiderleg2

GRADE = "Extinction"
COLORS = ("#a8c0d0", "#5c6c80", "#dfe8ec", "#17191c", "#4b5056")
GLOW = "#3ca0ff"


def build():
    return spiderleg2.high("ExtinctionArchSpiderLeg3", 10, 3)
