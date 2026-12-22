"""Demolition Ball: a short cone over a huge ball that shows only its fingertips."""

from kit import punch

GRADE = "Siege"
COLORS = ("#6f5d50", "#3f4144", "#c99034", "#17191c", "#4b5056")


def build():
    return punch.arm("SiegeFist", 6, 1)
