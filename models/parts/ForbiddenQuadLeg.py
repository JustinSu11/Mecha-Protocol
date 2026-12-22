"""Fifth Horseman: black plates over a sick white light."""

from kit import quadleg

GRADE = "Forbidden"
COLORS = ("#231f29", "#cdc8b4", "#5c1a2e", "#101114", "#4b5056")
GLOW = "#dcffc4"


def build():
    return quadleg.fit(quadleg.leg("ForbiddenQuadLeg", 12))
