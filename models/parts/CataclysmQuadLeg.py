"""Tectonic Leg: black basalt with lava in the seams."""

from kit import quadleg

GRADE = "Cataclysm"
COLORS = ("#27262a", "#57504b", "#6e625a", "#17191c", "#4a4542")
GLOW = "#ff3a0c"


def build():
    return quadleg.fit(quadleg.leg("CataclysmQuadLeg", 9))
