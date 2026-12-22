"""Conqueror Leg: oxblood lacquer over black, with gold blades."""

from kit import walkleg

GRADE = "Warlord"
COLORS = ("#4a1c20", "#3a3438", "#b58a3c", "#17191c", "#6a5550")
GLOW = "#ff782d"


def build():
    return walkleg.leg("WarlordLeg", 7, 0.86)
