"""Road Roller: worn steel drums in a yellow frame."""

from kit import spiderleg2

GRADE = "Siege"
COLORS = ("#74787c", "#a8822e", "#3c4044", "#17191c", "#55524d")


def build():
    return spiderleg2.high("SiegeArchSpiderLeg2", 6, 2)
