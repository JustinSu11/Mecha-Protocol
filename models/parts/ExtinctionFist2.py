"""Rib Breaker: a spine with pairs of ribs that close around the light."""

from kit import punch

GRADE = "Extinction"
COLORS = ("#d8cdb4", "#8a7a62", "#b89a68", "#17191c", "#4b5056")
GLOW = "#d28214"


def build():
    return punch.arm("ExtinctionFist2", 10, 2)
