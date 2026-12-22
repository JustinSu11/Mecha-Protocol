"""Overwatch: clean olive steel with bone white bands and a row of cells on each side."""

from kit.railgun import railgun

GRADE = "Military"
MUZZLE = (0, 23.4, 0)
COLORS = ("#6c7551", "#8a8d86", "#d8d2bd", "#17191c", "#55524d")
GLOW = "#ffe27a"


def build():
    return railgun("MilitaryRailgun", 5, "Repeater")
