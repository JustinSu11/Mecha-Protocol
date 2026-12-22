"""Trebuchet Crawler: pale stone and dark timber, with an iron weight."""

from kit import spiderleg2

GRADE = "Siege"
COLORS = ("#9a9282", "#4a3a30", "#7a3028", "#17191c", "#55524d")


def build():
    return spiderleg2.hooked("SiegeSpiderLeg3", 6, 3)
