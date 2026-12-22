"""Landing Craft: a grey hull with a sand rail."""

from kit import quadleg2

GRADE = "Military"
COLORS = ("#6b7a80", "#b09a70", "#d0c8b0", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("MilitaryQuadLeg3", 5, 3)
