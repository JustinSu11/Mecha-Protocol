"""Dig Arm: digger green with bare steel and an orange tip."""

from kit import spiderleg2

GRADE = "Salvage"
COLORS = ("#5a7244", "#80848a", "#c86a2e", "#17191c", "#4a3a30")


def build():
    return spiderleg2.high("SalvageArchSpiderLeg3", 2, 3)
