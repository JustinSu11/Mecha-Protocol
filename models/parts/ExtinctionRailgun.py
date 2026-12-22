"""Last Light: plates of bone and dull gold that float around the light of dying embers."""

from kit.railgun import railgun

GRADE = "Extinction"
MUZZLE = (0, 23.4, 0)
COLORS = ("#c9bc9c", "#6e675c", "#9a7430", "#17191c", "#4b5056")
GLOW = "#ff8246"


def build():
    return railgun("ExtinctionRailgun", 10, "Heavy rail")
