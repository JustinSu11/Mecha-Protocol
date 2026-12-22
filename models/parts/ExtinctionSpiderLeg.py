"""Last Swarm: amber plates that float around a green core."""

from kit import spiderleg

GRADE = "Extinction"
COLORS = ("#9b5b24", "#44302b", "#ffd681", "#17191d", "#8d8f92")
GLOW = "#2fd868"


def build():
    return spiderleg.hooked("ExtinctionSpiderLeg", 10)
