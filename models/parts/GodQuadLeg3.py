"""Stone Tablets: pale marble with gold inlays."""

from kit import quadleg2

GRADE = "God"
COLORS = ("#dcd8d0", "#a8a8a8", "#c8a040", "#17191c", "#4b5056")
GLOW = "#fff050"


def build():
    return quadleg2.leg("GodQuadLeg3", 11, 3)
