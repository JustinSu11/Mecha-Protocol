"""Tread Crawler: tank green links with bare steel between them."""

from kit import spiderleg2

GRADE = "Military"
COLORS = ("#55603e", "#7a745e", "#c0a878", "#17191c", "#55524d")


def build():
    return spiderleg2.hooked("MilitarySpiderLeg2", 5, 2)
