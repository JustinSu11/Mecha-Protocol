"""Radiator Leg: faded green ribs on rusty pipes."""

from kit import quadleg2

GRADE = "Junk"
COLORS = ("#6f8a72", "#8a4b2c", "#c9b48a", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("JunkQuadLeg2", 1, 2)
