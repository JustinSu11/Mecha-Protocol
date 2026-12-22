"""Grave Strider: charcoal plates that float around a dying ember."""

from kit import spiderleg

GRADE = "Extinction"
COLORS = ("#4a4643", "#2c2a29", "#b89a7a", "#17191d", "#8d8f92")
GLOW = "#32d264"


def build():
    return spiderleg.high("ExtinctionArchSpiderLeg", 10)
