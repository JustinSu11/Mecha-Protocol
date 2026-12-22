"""Quake Leg: dusty concrete split by ocher light."""

from kit import walkleg

GRADE = "Cataclysm"
COLORS = ("#5b554c", "#34302c", "#a8743a", "#17191c", "#6f6864")
GLOW = "#c8963c"


def build():
    return walkleg.leg("CataclysmLeg", 9)
