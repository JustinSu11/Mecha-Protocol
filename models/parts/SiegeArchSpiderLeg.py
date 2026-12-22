"""Siege Ladder: tarred wood brown and iron with brass."""

from kit import spiderleg

GRADE = "Siege"
COLORS = ("#6d5438", "#4a4d50", "#cfa24e", "#17191d", "#8d8f92")


def build():
    return spiderleg.high("SiegeArchSpiderLeg", 6)
