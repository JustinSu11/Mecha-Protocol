"""Puttee: jungle green bands over drab brown."""

from kit import walkleg2

GRADE = "Military"
COLORS = ("#4d5a3a", "#6d6248", "#c2b48c", "#17191c", "#55524d")


def build():
    return walkleg2.leg("MilitaryLeg2", 5, 2)
