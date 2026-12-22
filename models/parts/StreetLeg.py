"""Lift Leg: a yellow and gray scissor lift."""

from kit import walkleg

GRADE = "Street"
COLORS = ("#c39a2e", "#5c6066", "#d9d5c8", "#17191c", "#55524d")


def build():
    return walkleg.leg("StreetLeg", 3)
