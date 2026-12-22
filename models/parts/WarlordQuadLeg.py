"""War Elephant: dark shells with burning seams, and a red blade along each side."""

from kit import quadleg

GRADE = "Warlord"
COLORS = ("#2c2a33", "#6f6a7a", "#a63a1a", "#17191c", "#55524d")
GLOW = "#ff5a14"


def build():
    return quadleg.fit(quadleg.leg("WarlordQuadLeg", 7))
