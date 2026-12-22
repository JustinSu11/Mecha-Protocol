"""Boom Arm: an open crane boom in red, with three claws."""

from kit import punch

GRADE = "Salvage"
COLORS = ("#a83a2c", "#77706a", "#d8cfbc", "#17191c", "#3c2a20")


def build():
    return punch.arm("SalvageFist2", 2, 2)
