"""Light's End: pure black with cold violet edges."""

from kit import spiderleg

GRADE = "Forbidden"
COLORS = ("#15131c", "#2c2740", "#8f7bd8", "#17191d", "#8d8f92")
GLOW = "#9650ff"


def build():
    return spiderleg.high("ForbiddenArchSpiderLeg", 12)
