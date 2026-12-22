"""Null Lance: plates of night iron and blood red that float away from a violet light."""

from kit.railgun import railgun

GRADE = "Forbidden"
MUZZLE = (0, 23.4, 0)
COLORS = ("#25232c", "#8b8a92", "#7c1f33", "#17191c", "#4b5056")
GLOW = "#af78ff"


def build():
    return railgun("ForbiddenRailgun", 12, "Plain")
