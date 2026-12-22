"""Trebuchet: tarred timber brown and pig iron, with a brass weight."""

from kit import walkleg2

GRADE = "Siege"
COLORS = ("#5b4030", "#575a5c", "#b08a3e", "#17191c", "#55524d")


def build():
    return walkleg2.leg("SiegeLeg2", 6, 2)
