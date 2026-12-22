"""Tyrant Leg: bleached bone and dark hide over honey amber."""

from kit import walkleg

GRADE = "Extinction"
COLORS = ("#d8ccb0", "#6b4a2c", "#a8641e", "#17191c", "#4b5056")
GLOW = "#d28214"


def build():
    return walkleg.leg("ExtinctionLeg", 10, 1.12)
