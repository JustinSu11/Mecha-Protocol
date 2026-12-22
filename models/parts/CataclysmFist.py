"""Earthshaker: two huge halves with a glowing crack between them, over a sledgehammer."""

from kit import punch

GRADE = "Cataclysm"
COLORS = ("#7a6448", "#4a4038", "#d8b46a", "#17191c", "#4b5056")
GLOW = "#c8963c"


def build():
    return punch.arm("CataclysmFist", 9, 1)
