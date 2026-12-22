"""Hanging Mountain: mossy stone green with teal light in the seams."""

from kit import quadleg

GRADE = "Colossus"
COLORS = ("#3f5446", "#5d625f", "#b08d57", "#17191c", "#55524d")
GLOW = "#25d8c0"


def build():
    return quadleg.fit(quadleg.leg("ColossusQuadLeg", 8))
