"""Mammoth Leg: bone plates over a core of pale ice."""

from kit import quadleg

GRADE = "Extinction"
COLORS = ("#c2b294", "#8d8069", "#7d5a34", "#17191c", "#4b5056")
GLOW = "#9adcff"


def build():
    return quadleg.fit(quadleg.leg("ExtinctionQuadLeg", 10))
