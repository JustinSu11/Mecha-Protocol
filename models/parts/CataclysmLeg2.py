"""Breakwater: harbor blue over wet concrete, with foam white."""

from kit import walkleg2

GRADE = "Cataclysm"
COLORS = ("#2c4a5c", "#6f7a7c", "#d3dcd8", "#17191c", "#6f6864")
GLOW = "#28c8ff"


def build():
    return walkleg2.leg("CataclysmLeg2", 9, 2)
