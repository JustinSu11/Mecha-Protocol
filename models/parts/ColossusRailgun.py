"""Spine of the Mountain: the green and copper of a steam engine, with teal light in the seams."""

from kit.railgun import railgun

GRADE = "Colossus"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2f4a3d", "#5d646b", "#b5703c", "#17191c", "#55524d")
GLOW = "#3cdcbe"


def build():
    return railgun("ColossusRailgun", 8, "Heavy rail")
