"""Horizon Breach: forged steel, tarred oak and banner red, with thin rails and a scope."""

from kit.railgun import railgun

GRADE = "Siege"
MUZZLE = (0, 23.4, 0)
COLORS = ("#56636f", "#6a5646", "#9a3328", "#17191c", "#55524d")
GLOW = "#ffb445"


def build():
    return railgun("SiegeRailgun", 6, "Long rail")
