"""Ammo Strider: two crates in olive and tan, with white straps."""

from kit import spiderleg2

GRADE = "Military"
COLORS = ("#50583a", "#8a7a58", "#c8c8bc", "#17191c", "#55524d")


def build():
    return spiderleg2.high("MilitaryArchSpiderLeg3", 5, 3)
