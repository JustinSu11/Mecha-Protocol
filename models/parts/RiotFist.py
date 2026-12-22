"""Hard Hat: a round cap over the elbow and one long visor, over a flat press plate."""

from kit import punch

GRADE = "Riot"
COLORS = ("#d6d4cc", "#4a5058", "#c8a02c", "#17191c", "#4b5056")


def build():
    return punch.arm("RiotFist", 4, 1)
