"""Field Tripod: olive drab with sand marks."""

from kit import spiderleg

GRADE = "Military"
COLORS = ("#5f6b45", "#3c4034", "#c9b27a", "#17191d", "#8d8f92")


def build():
    return spiderleg.high("MilitaryArchSpiderLeg", 5)
