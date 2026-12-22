"""Basalt Column: charcoal columns around lava."""

from kit import quadleg2

GRADE = "Colossus"
COLORS = ("#2c2a2b", "#4a3c38", "#b86a30", "#17191c", "#4b5056")
GLOW = "#ff5a1e"


def build():
    return quadleg2.leg("ColossusQuadLeg2", 8, 2)
