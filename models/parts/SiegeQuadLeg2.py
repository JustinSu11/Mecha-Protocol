"""Portcullis: iron grey beams and an oak one."""

from kit import quadleg2

GRADE = "Siege"
COLORS = ("#565d66", "#7a5434", "#a8782c", "#17191c", "#4b5056")


def build():
    return quadleg2.leg("SiegeQuadLeg2", 6, 2)
