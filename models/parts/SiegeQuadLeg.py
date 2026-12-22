"""Siege Tower: slate blue iron with oxblood bands."""

from kit import quadleg

GRADE = "Siege"
COLORS = ("#4b5765", "#6a5646", "#8a2f2a", "#17191c", "#55524d")


def build():
    return quadleg.fit(quadleg.leg("SiegeQuadLeg", 6))
