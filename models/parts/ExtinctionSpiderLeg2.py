"""Icicle Crawler: frosted blue crystals around a cold light."""

from kit import spiderleg2

GRADE = "Extinction"
COLORS = ("#9cb8cc", "#56687c", "#e4ecf0", "#17191c", "#4b5056")
GLOW = "#3ca0ff"


def build():
    return spiderleg2.hooked("ExtinctionSpiderLeg2", 10, 2)
