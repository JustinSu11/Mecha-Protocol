"""Marching Leg: desert sand with a brown plate."""

from kit import walkleg

GRADE = "Military"
COLORS = ("#a08a62", "#6b5c46", "#3f4a3a", "#17191c", "#55524d")


def build():
    return walkleg.leg("MilitaryLeg", 5)
