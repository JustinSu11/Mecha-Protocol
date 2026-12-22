"""Tow Truck: a tow truck's navy paint and its own leaf springs."""

from kit import walkleg2

GRADE = "Salvage"
COLORS = ("#2f4668", "#8a8c8c", "#c9682f", "#17191c", "#4a3a30")


def build():
    return walkleg2.leg("SalvageLeg2", 2, 2)
