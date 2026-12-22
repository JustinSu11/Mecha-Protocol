"""Harvest: bone-thin, with one huge scythe that curves back over the elbow."""

from kit import punch

GRADE = "Extinction"
COLORS = ("#2b2d31", "#54575c", "#cfd0cb", "#17191c", "#4b5056")
GLOW = "#46e678"


def build():
    return punch.arm("ExtinctionFist3", 10, 3)
