"""Fire Hydrant: hydrant red with a pale cap and brass."""

from kit import quadleg

GRADE = "Street"
COLORS = ("#93342c", "#b9b4a6", "#c79a3a", "#17191c", "#55524d")


def build():
    return quadleg.fit(quadleg.leg("StreetQuadLeg", 3))
