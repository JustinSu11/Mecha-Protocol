"""Gatekeeper: pearl and silver wings with blue light behind them."""

from kit import walkleg2

GRADE = "God"
COLORS = ("#e2e6ea", "#a4aeb8", "#5c84b4", "#17191c", "#4b5056")
GLOW = "#2eb4ff"


def build():
    return walkleg2.leg("GodLeg3", 11, 3)
