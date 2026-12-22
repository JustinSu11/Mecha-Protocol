"""Bare Bones: old bone ribs around a green light."""

from kit import walkleg2

GRADE = "Extinction"
COLORS = ("#cfc6ac", "#45483c", "#7a8452", "#17191c", "#4b5056")
GLOW = "#28c850"


def build():
    return walkleg2.leg("ExtinctionLeg3", 10, 3)
