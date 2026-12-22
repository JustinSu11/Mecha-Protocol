"""Crowbar: tool red and bare steel."""

from kit import spiderleg

GRADE = "Salvage"
COLORS = ("#8c2f2a", "#6b6f70", "#d8c38a", "#17191d", "#8d8f92")


def build():
    return spiderleg.high("SalvageArchSpiderLeg", 2)
