"""Eleventh Hour: black cones with blood red light in the gap."""

from kit import spiderleg2

GRADE = "Forbidden"
COLORS = ("#19151a", "#40222a", "#b03044", "#101114", "#4b5056")
GLOW = "#ff0a50"


def build():
    return spiderleg2.high("ForbiddenArchSpiderLeg2", 12, 2)
