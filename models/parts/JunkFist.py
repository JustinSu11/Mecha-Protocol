"""Engine Block: a square chute of odd rusty panels with four pistons for fingers."""

from kit import punch

GRADE = "Junk"
COLORS = ("#a5592a", "#5f7a68", "#b9b4a6", "#17191c", "#3c2a20")


def build():
    return punch.arm("JunkFist", 1, 1)
