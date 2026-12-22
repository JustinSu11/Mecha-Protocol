"""Roadblock: barrier white with orange."""

from kit import quadleg

GRADE = "Riot"
COLORS = ("#c2beb4", "#6d7884", "#c8552a", "#17191c", "#55524d")


def build():
    return quadleg.fit(quadleg.leg("RiotQuadLeg", 4))
