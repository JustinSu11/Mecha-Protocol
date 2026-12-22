"""Last Second: black glass with a blood red edge."""

from kit import walkleg2

GRADE = "Forbidden"
COLORS = ("#1c171c", "#4a2630", "#c8324a", "#101114", "#4b5056")
GLOW = "#ff0a50"


def build():
    return walkleg2.leg("ForbiddenLeg2", 12, 2)
