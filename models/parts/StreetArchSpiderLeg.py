"""Fire Escape: iron-red paint over dark green steel."""

from kit import spiderleg

GRADE = "Street"
COLORS = ("#a8432a", "#3f4a50", "#e0d2a0", "#17191d", "#8d8f92")


def build():
    return spiderleg.high("StreetArchSpiderLeg", 3)
