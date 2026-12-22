"""Minute Hand: black plates with crimson edges that float around a crimson core."""

from kit import spiderleg

GRADE = "Forbidden"
COLORS = ("#17131a", "#3a2c3c", "#d8324f", "#17191d", "#8d8f92")
GLOW = "#9650ff"


def build():
    return spiderleg.high("ForbiddenArchSpiderLeg", 12)
