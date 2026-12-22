"""Doomjaw: burnt black horns with ember red edges."""

from kit import spiderleg2

GRADE = "Forbidden"
COLORS = ("#1e1614", "#4c241e", "#9a4030", "#101114", "#4b5056")
GLOW = "#c81e0f"


def build():
    return spiderleg2.hooked("ForbiddenSpiderLeg2", 12, 2)
