"""Hot Rock: broken basalt around a burning core, open like a crater."""

from kit import punch

GRADE = "Colossus"
COLORS = ("#3a3433", "#5e4a42", "#a63d1e", "#17191c", "#4b5056")
GLOW = "#ff5a1e"


def build():
    return punch.arm("ColossusFist2", 8, 2)
