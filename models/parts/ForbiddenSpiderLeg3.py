"""Singularity: a black ribbon that winds around violet light."""

from kit import spiderleg2

GRADE = "Forbidden"
COLORS = ("#16131c", "#3a3050", "#8c78c0", "#101114", "#4b5056")
GLOW = "#9650ff"


def build():
    return spiderleg2.hooked("ForbiddenSpiderLeg3", 12, 3)
