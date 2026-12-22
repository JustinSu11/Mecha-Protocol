"""Floating Temple: white plates hang in the air around a bright core, with a golden blade along each side."""

from kit import quadleg

GRADE = "God"
COLORS = ("#e4dfd0", "#b9b3a2", "#c79a3a", "#17191c", "#4b5056")
GLOW = "#38c8ff"


def build():
    p = quadleg.leg("GodQuadLeg", 11)
    return quadleg.fit(p)
