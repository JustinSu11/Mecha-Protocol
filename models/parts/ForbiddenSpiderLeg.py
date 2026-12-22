"""Nightmare Crawler: black plates with red edges that float around a pale green core."""

from kit import spiderleg

GRADE = "Forbidden"
COLORS = ("#191625", "#49374f", "#f14b58", "#17191d", "#8d8f92")
GLOW = "#8cff50"


def build():
    return spiderleg.hooked("ForbiddenSpiderLeg", 12)
