"""Reactive Armor: sand and tan bricks on a black plate."""

from kit import quadleg2

GRADE = "Military"
COLORS = ("#a8926a", "#8a7850", "#5a6438", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("MilitaryQuadLeg2", 5, 2)
