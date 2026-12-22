"""Lattice Boom: a safety yellow tower with grey ends."""

from kit import quadleg2

GRADE = "Salvage"
COLORS = ("#d99a1c", "#7c838a", "#2a2d31", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("SalvageQuadLeg3", 2, 3)
