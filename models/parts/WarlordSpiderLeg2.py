"""Blood Fang: dried blood over black iron, with a crown of spikes."""

from kit import spiderleg2

GRADE = "Warlord"
COLORS = ("#6a1a1c", "#2c2628", "#b09468", "#17191c", "#6a5550")
GLOW = "#e0202e"


def build():
    return spiderleg2.hooked("WarlordSpiderLeg2", 7, 2)
