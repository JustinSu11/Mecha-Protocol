"""Hurricane Hook: three bands of armor that wind around the light."""

from kit import punch

GRADE = "Cataclysm"
COLORS = ("#4f6f7c", "#26383f", "#c8d8dc", "#17191c", "#4b5056")
GLOW = "#5fe6ff"


def build():
    return punch.arm("CataclysmFist3", 9, 3)
