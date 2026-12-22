"""Impact Event: torn chunks of rock around a white-hot core."""

from kit import punch

GRADE = "Extinction"
COLORS = ("#5a4c48", "#38302f", "#a8785a", "#17191c", "#4b5056")
GLOW = "#ffd2aa"


def build():
    return punch.arm("ExtinctionFist", 10, 1)
