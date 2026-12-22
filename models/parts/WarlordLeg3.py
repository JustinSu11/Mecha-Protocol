"""Standard Bearer: crimson lacquer with bone-white streamers."""

from kit import walkleg2

GRADE = "Warlord"
COLORS = ("#7a1c2e", "#33262c", "#d8c8ac", "#17191c", "#6a5550")
GLOW = "#ff3c8c"


def build():
    return walkleg2.leg("WarlordLeg3", 7, 3)
