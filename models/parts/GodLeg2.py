"""Pillar of Law: white marble staves with bright gold ends."""

from kit import walkleg2

GRADE = "God"
COLORS = ("#ece8dc", "#c8a040", "#8c7340", "#17191c", "#4b5056")
GLOW = "#ffd21e"


def build():
    return walkleg2.leg("GodLeg2", 11, 2)
