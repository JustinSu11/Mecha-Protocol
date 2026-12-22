"""Fire Whip: rows of vents shaped like flames, blown back to the elbow."""

from kit import punch

GRADE = "Cataclysm"
COLORS = ("#7e2a1e", "#3b2a28", "#e08a34", "#17191c", "#4b5056")
GLOW = "#ff4678"


def build():
    return punch.arm("CataclysmFist2", 9, 2)
