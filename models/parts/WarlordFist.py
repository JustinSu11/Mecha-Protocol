"""Warlord's Fist: long scales with green light between them, and three raised blades."""

from kit import punch

GRADE = "Warlord"
COLORS = ("#43424d", "#6e6c7a", "#6cab3c", "#17191c", "#4b5056")
GLOW = "#7ddc3c"


def build():
    return punch.arm("WarlordFist", 7, 1)
