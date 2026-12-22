"""Riot Visor: slate grey with an orange stripe."""

from kit import spiderleg2

GRADE = "Riot"
COLORS = ("#5a6470", "#2c343e", "#d0742c", "#17191c", "#6a6c70")


def build():
    return spiderleg2.hooked("RiotSpiderLeg3", 4, 3)
