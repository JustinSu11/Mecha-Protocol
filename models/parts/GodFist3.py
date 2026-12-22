"""High Noon: two golden discs with rays around a bright rod."""

from kit import punch

GRADE = "God"
COLORS = ("#d9b04c", "#efe6cf", "#b5662a", "#17191c", "#4b5056")
GLOW = "#ffc800"


def build():
    return punch.arm("GodFist3", 11, 3)
