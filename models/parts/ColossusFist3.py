"""Ice Pick: long ice crystals that all lean down past the wrist."""

from kit import punch

GRADE = "Colossus"
COLORS = ("#a9cbd8", "#5f8597", "#e6f4f8", "#17191c", "#4b5056")
GLOW = "#6ea5eb"


def build():
    return punch.arm("ColossusFist3", 8, 3)
