"""Girder Gun: the orange of a harbor crane, with thick rails and two big capacitors."""

from kit.railgun import railgun

GRADE = "Salvage"
MUZZLE = (0, 23.4, 0)
COLORS = ("#b0602a", "#4d5f6e", "#c9c6bd", "#17191c", "#4a3a26")


def build():
    return railgun("SalvageRailgun", 2, "Heavy rail")
