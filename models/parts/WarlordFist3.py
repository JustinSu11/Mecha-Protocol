"""Night Claw: slim and dark, with three blades that sweep back."""

from kit import punch

GRADE = "Warlord"
COLORS = ("#23263a", "#474c66", "#c9a24a", "#17191c", "#4b5056")
GLOW = "#5a5cff"


def build():
    return punch.arm("WarlordFist3", 7, 3)
