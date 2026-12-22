"""Needle's Eye: ivory and gold plates that float around a yellow core."""

from kit import spiderleg

GRADE = "God"
COLORS = ("#efe8d4", "#a99d84", "#c9a13c", "#17191d", "#8d8f92")
GLOW = "#ffe020"


def build():
    return spiderleg.high("GodArchSpiderLeg", 11)
