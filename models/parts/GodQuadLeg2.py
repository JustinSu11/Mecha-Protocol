"""Daybreak: a white and gold arc over a yellow light."""

from kit import quadleg2

GRADE = "God"
COLORS = ("#ece6d8", "#d0a848", "#c08a3a", "#17191c", "#4b5056")
GLOW = "#ffc800"


def build():
    return quadleg2.leg("GodQuadLeg2", 11, 2)
