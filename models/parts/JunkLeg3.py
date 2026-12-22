"""Odd Boot: one green car panel, and nothing on the other side."""

from kit import walkleg2

GRADE = "Junk"
COLORS = ("#6d7a3e", "#7d7468", "#a8482c", "#17191c", "#3c2a20")


def build():
    return walkleg2.leg("JunkLeg3", 1, 3)
