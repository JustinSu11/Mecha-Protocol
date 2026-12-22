"""Jib Strider: a crane's jib in worn red lead."""

from kit import spiderleg2

GRADE = "Salvage"
COLORS = ("#a04a34", "#5a5e60", "#d0b050", "#17191c", "#4a3a30")


def build():
    return spiderleg2.high("SalvageArchSpiderLeg2", 2, 2)
