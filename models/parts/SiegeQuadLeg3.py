"""Forge Block: a rust red block on a pale waist."""

from kit import quadleg2

GRADE = "Siege"
COLORS = ("#7c3428", "#a8a090", "#c88a30", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("SiegeQuadLeg3", 6, 3)
