"""Exhaust Crawler: three bent exhaust pipes in tarnished blue and rust."""

from kit import spiderleg2

GRADE = "Junk"
COLORS = ("#4a6272", "#8a4f34", "#b8a88a", "#17191c", "#3c2a20")


def build():
    return spiderleg2.hooked("JunkSpiderLeg2", 1, 2)
