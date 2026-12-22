"""Oil Drum: a dented blue drum with rolled rings and two fingers as wide as doors."""

from kit import punch

GRADE = "Junk"
COLORS = ("#3f6482", "#8a4a2c", "#c9b48a", "#17191c", "#3c2a20")


def build():
    return punch.arm("JunkFist2", 1, 2)
