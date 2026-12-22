"""Seraph Crawler: pale silver plates that float around a warm golden core."""

from kit import spiderleg

GRADE = "God"
COLORS = ("#d6e1e7", "#76849f", "#af8ce1", "#17191d", "#8d8f92")
GLOW = "#ffc860"


def build():
    return spiderleg.hooked("GodSpiderLeg", 11)
