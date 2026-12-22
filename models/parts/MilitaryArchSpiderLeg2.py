"""Caterpillar: khaki tiles over black rubber."""

from kit import spiderleg2

GRADE = "Military"
COLORS = ("#7a7452", "#4a4e40", "#b04a34", "#17191c", "#55524d")


def build():
    return spiderleg2.high("MilitaryArchSpiderLeg2", 5, 2)
