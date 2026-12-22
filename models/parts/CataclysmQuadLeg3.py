"""Cyclone: sea grey bands around pale light."""

from kit import quadleg2

GRADE = "Cataclysm"
COLORS = ("#4a606c", "#a8b8bc", "#c0a060", "#17191c", "#4b5056")
GLOW = "#5fe6ff"


def build():
    return quadleg2.leg("CataclysmQuadLeg3", 9, 3)
