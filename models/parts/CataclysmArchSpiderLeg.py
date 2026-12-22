"""Richter Stilt: cracked ocher earth over dark rock."""

from kit import spiderleg

GRADE = "Cataclysm"
COLORS = ("#7a5a36", "#3f3832", "#c9a56a", "#17191d", "#8d8f92")
GLOW = "#c8963c"


def build():
    return spiderleg.high("CataclysmArchSpiderLeg", 9)
