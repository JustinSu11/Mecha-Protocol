"""Street Lamp: a lamp post in deep teal with brass."""

from kit import spiderleg2

GRADE = "Street"
COLORS = ("#2c5258", "#4a4e52", "#c09a48", "#17191c", "#55524d")


def build():
    return spiderleg2.high("StreetArchSpiderLeg3", 3, 3)
