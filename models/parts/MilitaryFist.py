"""Battering Fist: two sleeves that slide into each other behind a flat steel ram."""

from kit import punch

GRADE = "Military"
COLORS = ("#6c7551", "#4c5142", "#d8d2bd", "#17191c", "#4b5056")


def build():
    return punch.arm("MilitaryFist", 5, 1)
