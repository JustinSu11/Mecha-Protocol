"""Night Heron: ink blue feathers with grey edges."""

from kit import spiderleg2

GRADE = "Warlord"
COLORS = ("#252a44", "#5a6078", "#c8a860", "#17191c", "#6a5550")
GLOW = "#5a50ff"


def build():
    return spiderleg2.hooked("WarlordSpiderLeg3", 7, 3)
