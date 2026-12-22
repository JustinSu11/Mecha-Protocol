"""Wing Beat: pearl plates and long feathers that fold back from the wrist."""

from kit import punch

GRADE = "God"
COLORS = ("#e4e8ee", "#a8b4c2", "#6d92c0", "#17191c", "#4b5056")
GLOW = "#50beff"


def build():
    return punch.arm("GodFist2", 11, 2)
