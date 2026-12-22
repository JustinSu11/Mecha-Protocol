"""Truncheon: black rubber and grey steel, with a white ring."""

from kit import spiderleg2

GRADE = "Riot"
COLORS = ("#2a2c30", "#7c828a", "#d8dadc", "#17191c", "#6a6c70")


def build():
    return spiderleg2.hooked("RiotSpiderLeg2", 4, 2)
