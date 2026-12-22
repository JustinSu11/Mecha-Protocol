"""Pile Driver: foundry green with copper."""

from kit import walkleg

GRADE = "Siege"
COLORS = ("#46594f", "#6f7674", "#b0683a", "#17191c", "#55524d")


def build():
    return walkleg.leg("SiegeLeg", 6)
