"""Coilover: bus green and cream, on one huge spring."""

from kit import walkleg2

GRADE = "Street"
COLORS = ("#3f7a4e", "#cfc8b0", "#d8a63a", "#17191c", "#55524d")


def build():
    return walkleg2.leg("StreetLeg2", 3, 2)
