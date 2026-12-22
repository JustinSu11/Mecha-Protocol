"""Double Beam: two separate beams with daylight between them."""

from kit import punch

GRADE = "Military"
COLORS = ("#59666f", "#39434a", "#c4a45c", "#17191c", "#4b5056")


def build():
    return punch.arm("MilitaryFist3", 5, 3)
