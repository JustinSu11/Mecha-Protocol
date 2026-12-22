"""Last Ember: burnt black slabs over glowing heat."""

from kit import quadleg2

GRADE = "Extinction"
COLORS = ("#2a2624", "#5c5048", "#b87a4a", "#17191c", "#4b5056")
GLOW = "#ff915f"


def build():
    return quadleg2.leg("ExtinctionQuadLeg3", 10, 3)
