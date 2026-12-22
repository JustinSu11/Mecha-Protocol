"""Lamp Post: park green and cream, with a row of cells on each side."""

from kit.railgun import railgun

GRADE = "Street"
MUZZLE = (0, 23.4, 0)
COLORS = ("#2f6350", "#c9bf9f", "#3a66a0", "#17191c", "#55524d")


def build():
    return railgun("StreetRailgun", 3, "Repeater")
