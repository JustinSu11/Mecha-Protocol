"""Field Splint: winter grey and white, with a red mark."""

from kit import walkleg2

GRADE = "Military"
COLORS = ("#a4a8a2", "#5c625e", "#a83a34", "#17191c", "#55524d")


def build():
    return walkleg2.leg("MilitaryLeg3", 5, 3)
