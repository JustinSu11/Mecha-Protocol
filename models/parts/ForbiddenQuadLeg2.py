"""Broken Crown: black iron blades around dark red light."""

from kit import quadleg2

GRADE = "Forbidden"
COLORS = ("#1c1718", "#4a3a34", "#a87a34", "#17191c", "#4b5056")
GLOW = "#aa1e14"


def build():
    return quadleg2.leg("ForbiddenQuadLeg2", 12, 2)
