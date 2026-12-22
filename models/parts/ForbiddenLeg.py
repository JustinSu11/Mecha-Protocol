"""Worldstrider: near-black violet and cyan over magenta light."""

from kit import walkleg

GRADE = "Forbidden"
COLORS = ("#241a34", "#5a4a78", "#3fd0c0", "#101114", "#4b5056")
GLOW = "#ff46e6"


def build():
    return walkleg.leg("ForbiddenLeg", 12, 0.86)
