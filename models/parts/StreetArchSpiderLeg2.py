"""Market Awning: striped sheet in green and cream."""

from kit import spiderleg2

GRADE = "Street"
COLORS = ("#4a7a5a", "#cfc8b0", "#b84a3c", "#17191c", "#55524d")


def build():
    return spiderleg2.high("StreetArchSpiderLeg2", 3, 2)
