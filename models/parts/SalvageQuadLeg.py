"""Scaffold Leg: site yellow with worn edges, and the bare steel of an old scaffold."""

from kit import quadleg

GRADE = "Salvage"
COLORS = ("#a87a2c", "#7c7f80", "#c9c6bd", "#17191c", "#4a3a26")


def build():
    return quadleg.fit(quadleg.leg("SalvageQuadLeg", 2))
