"""Fire Dancer: burnt plum and copper plates that wind around a pink fire."""

from kit import walkleg2

GRADE = "Cataclysm"
COLORS = ("#4a2438", "#a8602e", "#e0a45a", "#17191c", "#6f6864")
GLOW = "#ff3270"


def build():
    return walkleg2.leg("CataclysmLeg3", 9, 3)
