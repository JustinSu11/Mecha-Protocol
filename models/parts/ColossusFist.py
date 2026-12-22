"""Titan Fist: a fluted bronze bracer, widest at the elbow."""

from kit import punch

GRADE = "Colossus"
COLORS = ("#9a7440", "#5c4a34", "#e2cf9e", "#17191c", "#4b5056")
GLOW = "#f0b93c"


def build():
    return punch.arm("ColossusFist", 8, 1)
