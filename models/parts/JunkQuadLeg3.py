"""Boiler Leg: a sooty copper tank over a scrap blue plate."""

from kit import quadleg2

GRADE = "Junk"
COLORS = ("#9a5a36", "#4a6072", "#c8a04a", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("JunkQuadLeg3", 1, 3)
