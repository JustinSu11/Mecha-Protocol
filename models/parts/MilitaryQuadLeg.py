"""Gun Emplacement: the clean leg. Whole shells in olive, with worn edges."""

from kit import quadleg

GRADE = "Military"
COLORS = ("#6c7551", "#8a8d86", "#d8d2bd", "#17191c", "#55524d")


def build():
    p = quadleg.leg("MilitaryQuadLeg", 5)
    return quadleg.fit(p)
