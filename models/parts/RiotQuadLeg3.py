"""Picket Line: white and blue boards."""

from kit import quadleg2

GRADE = "Riot"
COLORS = ("#dcdad2", "#2c4f86", "#d8482c", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("RiotQuadLeg3", 4, 3)
