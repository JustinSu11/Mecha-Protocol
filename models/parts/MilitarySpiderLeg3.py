"""Bayonet Crawler: walnut brown and field grey, with a steel knife."""

from kit import spiderleg2

GRADE = "Military"
COLORS = ("#6a4e38", "#606a66", "#b4b8b4", "#17191c", "#55524d")


def build():
    return spiderleg2.hooked("MilitarySpiderLeg3", 5, 3)
