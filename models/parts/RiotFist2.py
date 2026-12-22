"""Tall Order: a tall curved shield from the elbow to the knuckles."""

from kit import punch

GRADE = "Riot"
COLORS = ("#3a4350", "#8c97a3", "#d8d8d2", "#17191c", "#4b5056")


def build():
    return punch.arm("RiotFist2", 4, 2)
