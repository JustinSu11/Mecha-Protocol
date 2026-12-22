"""Door Breaker: a black ram with a white head and yellow bands."""

from kit import quadleg2

GRADE = "Riot"
COLORS = ("#33383f", "#c9ccd0", "#e0b020", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("RiotQuadLeg2", 4, 2)
