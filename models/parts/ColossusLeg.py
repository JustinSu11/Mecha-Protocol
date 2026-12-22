"""Titan Leg: weathered bronze and slate over golden light."""

from kit import walkleg

GRADE = "Colossus"
COLORS = ("#7a5a34", "#3f4a50", "#c9a24a", "#17191c", "#55524d")
GLOW = "#f0b93c"


def build():
    return walkleg.leg("ColossusLeg", 8, 1.12)
