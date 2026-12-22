"""Judgment Bolt: white marble and organ gold that float around a blue light."""

from kit.railgun import railgun

GRADE = "God"
MUZZLE = (0, 23.4, 0)
COLORS = ("#e0ddd5", "#b9b3a2", "#c79a3a", "#17191c", "#4b5056")
GLOW = "#50beff"


def build():
    return railgun("GodRailgun", 11, "Repeater")
