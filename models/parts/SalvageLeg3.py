"""Toolbox Leg: a mechanic's orange with a steel case."""

from kit import walkleg2

GRADE = "Salvage"
COLORS = ("#b8622a", "#6e7276", "#d8d0b8", "#17191c", "#4a3a30")


def build():
    return walkleg2.leg("SalvageLeg3", 2, 3)
