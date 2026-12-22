"""Girder Strider: raw rust-red beam with dark rivets."""

from kit import spiderleg2

GRADE = "Siege"
COLORS = ("#7c4234", "#565a5e", "#a89a80", "#17191c", "#55524d")


def build():
    return spiderleg2.high("SiegeArchSpiderLeg3", 6, 3)
