"""Dumpster: a green tub with a yellow lip."""

from kit import quadleg2

GRADE = "Street"
COLORS = ("#2f6b4a", "#24513a", "#d8a62a", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("StreetQuadLeg2", 3, 2)
