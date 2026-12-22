"""Sawhorse: patched from two old legs. Panels are missing, and the paint is worn off its edges."""

from kit import quadleg

GRADE = "Junk"
COLORS = ("#8a5638", "#4d6470", "#b8912f", "#17191c", "#3c2a20")


def build():
    p = quadleg.leg("JunkQuadLeg", 1)
    return quadleg.fit(p)
