"""Back Hoe: bare pistons behind one long yellow slab, with three claws."""

from kit import punch

GRADE = "Junk"
COLORS = ("#b98a2c", "#6b6358", "#8e3b26", "#17191c", "#3c2a20")


def build():
    return punch.arm("JunkFist3", 1, 3)
