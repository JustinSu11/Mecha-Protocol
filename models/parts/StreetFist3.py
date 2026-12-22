"""Roller Door: five slats that lie over each other like a shutter."""

from kit import punch

GRADE = "Street"
COLORS = ("#4f7f76", "#a9a294", "#d06a2c", "#17191c", "#3c2a20")


def build():
    return punch.arm("StreetFist3", 3, 3)
