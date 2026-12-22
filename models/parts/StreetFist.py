"""Knuckle Duster: slim and midnight blue, behind a brass bar with four studs."""

from kit import punch

GRADE = "Street"
COLORS = ("#2f3f63", "#8a8f98", "#c79a45", "#17191c", "#3c2a20")


def build():
    return punch.arm("StreetFist", 3, 1)
