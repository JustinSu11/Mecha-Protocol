"""Permafrost: blue-white ice plates over dark stone."""

from kit import walkleg2

GRADE = "Extinction"
COLORS = ("#a9c0cc", "#4c5a66", "#e6eef0", "#17191c", "#4b5056")
GLOW = "#3ca0ff"


def build():
    return walkleg2.leg("ExtinctionLeg2", 10, 2)
