"""Rib Vault: old bones around amber light."""

from kit import quadleg2

GRADE = "Extinction"
COLORS = ("#cfc2a2", "#8f7a58", "#5a4430", "#17191c", "#4b5056")
GLOW = "#d28214"


def build():
    return quadleg2.leg("ExtinctionQuadLeg2", 10, 2)
