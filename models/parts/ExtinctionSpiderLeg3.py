"""Impact Crawler: charred iron rock around a burning orange core."""

from kit import spiderleg2

GRADE = "Extinction"
COLORS = ("#4a4440", "#7e6a58", "#c89868", "#17191c", "#4b5056")
GLOW = "#ffa050"


def build():
    return spiderleg2.hooked("ExtinctionSpiderLeg3", 10, 3)
