"""Phalanx: grey shields with a red stripe."""

from kit import spiderleg2

GRADE = "Riot"
COLORS = ("#8a9096", "#2e343c", "#b8343a", "#17191c", "#6a6c70")


def build():
    return spiderleg2.high("RiotArchSpiderLeg3", 4, 3)
