"""Downspout: bent gutter pipes in chalky teal, with rusted flanges."""

from kit import walkleg2

GRADE = "Junk"
COLORS = ("#5d8280", "#7a4a30", "#c7bfae", "#17191c", "#3c2a20")


def build():
    return walkleg2.leg("JunkLeg2", 1, 2)
