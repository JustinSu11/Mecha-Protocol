"""Billboard Crawler: faded signs in teal and off-white."""

from kit import spiderleg2

GRADE = "Street"
COLORS = ("#3a7a7c", "#c9c4b4", "#c25a3a", "#17191c", "#55524d")


def build():
    return spiderleg2.hooked("StreetSpiderLeg2", 3, 2)
