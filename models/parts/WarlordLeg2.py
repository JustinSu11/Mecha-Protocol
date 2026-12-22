"""Cutthroat: midnight steel and black, with silver blades."""

from kit import walkleg2

GRADE = "Warlord"
COLORS = ("#23263c", "#3a3c48", "#9aa0b4", "#17191c", "#6a5550")
GLOW = "#5a50ff"


def build():
    return walkleg2.leg("WarlordLeg2", 7, 2)
