"""Nightstick: matte black with a red stripe."""

from kit import walkleg2

GRADE = "Riot"
COLORS = ("#2b2e33", "#6b7078", "#b23a34", "#17191c", "#6a6c70")


def build():
    return walkleg2.leg("RiotLeg2", 4, 2)
