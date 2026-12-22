"""Front Steps: blue and pale steps with an orange edge."""

from kit import quadleg2

GRADE = "Street"
COLORS = ("#2f5f9a", "#d8d4c8", "#e06a28", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("StreetQuadLeg3", 3, 3)
