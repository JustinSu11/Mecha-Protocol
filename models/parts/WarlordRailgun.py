"""Decree: dark press iron and seal red, with red hot seams."""

from kit.railgun import railgun

GRADE = "Warlord"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2f2b38", "#5a4d6e", "#a8322a", "#17191c", "#55524d")
GLOW = "#e0202e"


def build():
    return railgun("WarlordRailgun", 7, "Plain")
