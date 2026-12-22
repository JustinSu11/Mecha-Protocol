"""Shock Tower: a red coil between two pale cups."""

from kit import quadleg2

GRADE = "Salvage"
COLORS = ("#b8322c", "#c9c6bc", "#e0a020", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("SalvageQuadLeg2", 2, 2)
