"""Breakthrough: slanted sides that meet in one sharp edge."""

from kit import punch

GRADE = "Military"
COLORS = ("#8a7f62", "#5a5444", "#c9c2ae", "#17191c", "#4b5056")


def build():
    return punch.arm("MilitaryFist2", 5, 2)
