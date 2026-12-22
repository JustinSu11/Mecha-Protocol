"""Drop Forge: four thick columns between the plates of a press."""

from kit import punch

GRADE = "Siege"
COLORS = ("#4b5560", "#7c4f38", "#d9b45a", "#17191c", "#4b5056")


def build():
    return punch.arm("SiegeFist3", 6, 3)
