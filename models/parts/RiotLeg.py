"""Stomper: riot police navy with a white band."""

from kit import walkleg

GRADE = "Riot"
COLORS = ("#34455f", "#8d949c", "#d8d5cb", "#17191c", "#6a6c70")


def build():
    return walkleg.leg("RiotLeg", 4, 0.86)
