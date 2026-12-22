"""Cinder Block: three grey blocks that get bigger, over a sledgehammer."""

from kit import punch

GRADE = "Salvage"
COLORS = ("#8b8d8a", "#5b6470", "#c46a2a", "#17191c", "#3c2a20")


def build():
    return punch.arm("SalvageFist", 2, 1)
