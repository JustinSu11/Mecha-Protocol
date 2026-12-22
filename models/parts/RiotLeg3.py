"""Shield Wall: police white and navy."""

from kit import walkleg2

GRADE = "Riot"
COLORS = ("#c6c8c8", "#33415a", "#3f78b8", "#17191c", "#6a6c70")


def build():
    return walkleg2.leg("RiotLeg3", 4, 3)
