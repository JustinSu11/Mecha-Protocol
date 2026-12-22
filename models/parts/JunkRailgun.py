"""Rebar Rifle: patched from dirty concrete panels and rusted steel. Pieces are missing, and the paint is worn off its edges."""

from kit.railgun import railgun

GRADE = "Junk"
MUZZLE = (0, 23.4, 0)
COLORS = ("#8f897c", "#8a4a2a", "#b8912f", "#17191c", "#3c2a20")


def build():
    return railgun("JunkRailgun", 1, "Plain")
