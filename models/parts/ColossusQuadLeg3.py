"""Hoplite: a bronze shield and greave with a deep blue band."""

from kit import quadleg2

GRADE = "Colossus"
COLORS = ("#8a6a34", "#24344e", "#d8b45a", "#17191c", "#4b5056")
GLOW = "#f0b93c"


def build():
    return quadleg2.leg("ColossusQuadLeg3", 8, 3)
