"""Crane Leg: a scrapped crane: faded orange with a mint green panel from another machine."""

from kit import walkleg

GRADE = "Junk"
COLORS = ("#a5592a", "#5f7a68", "#b9b4a6", "#17191c", "#3c2a20")


def build():
    return walkleg.leg("JunkLeg", 1)
