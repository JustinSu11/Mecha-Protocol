"""Nightstalker: midnight knives with indigo light."""

from kit import quadleg2

GRADE = "Warlord"
COLORS = ("#1c2030", "#343a58", "#c0942c", "#17191c", "#4b5056")
GLOW = "#5a5cff"


def build():
    return quadleg2.leg("WarlordQuadLeg2", 7, 2)
