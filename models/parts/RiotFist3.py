"""Night Shift: a slim arm with a heavy bar beside it."""

from kit import punch

GRADE = "Riot"
COLORS = ("#4e5866", "#23272d", "#b8483a", "#17191c", "#4b5056")


def build():
    return punch.arm("RiotFist3", 4, 3)
