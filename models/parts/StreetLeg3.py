"""Fire Shutter: shop shutter grey with a bright pink edge."""

from kit import walkleg2

GRADE = "Street"
COLORS = ("#7e868a", "#4c5258", "#c2487a", "#17191c", "#55524d")


def build():
    return walkleg2.leg("StreetLeg3", 3, 3)
