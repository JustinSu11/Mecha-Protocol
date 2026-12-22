"""Stormline: deep teal and flare red, with cyan storm light in the seams."""

from kit.railgun import railgun

GRADE = "Cataclysm"
MUZZLE = (0, 23.4, 0)
COLORS = ("#24474a", "#4a4c50", "#a8482f", "#17191c", "#4a4542")
GLOW = "#5fe6ff"


def build():
    return railgun("CataclysmRailgun", 9, "Long rail")
