"""Curfew: siren white and signal orange, with thin rails and a scope."""

from kit.railgun import railgun

GRADE = "Riot"
MUZZLE = (0, 23.4, 0)
COLORS = ("#c9cac5", "#5f7183", "#c8552a", "#17191c", "#55524d")
GLOW = "#6fb4ff"


def build():
    return railgun("RiotRailgun", 4, "Long rail")
