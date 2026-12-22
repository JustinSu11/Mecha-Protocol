"""Mortar Crawler: gunmetal tubes with copper bands."""

from kit import spiderleg2

GRADE = "Siege"
COLORS = ("#4a5058", "#6a5a48", "#b0703c", "#17191c", "#55524d")


def build():
    return spiderleg2.hooked("SiegeSpiderLeg2", 6, 2)
