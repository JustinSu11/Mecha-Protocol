"""Jack Stand: garage red worn to the metal, with a steel gray plate."""

from kit import walkleg

GRADE = "Salvage"
COLORS = ("#8f3a30", "#83868a", "#d0a13a", "#17191c", "#4a3a30")


def build():
    return walkleg.leg("SalvageLeg", 2, 1.12)
