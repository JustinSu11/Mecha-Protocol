"""Dig Site: a digger's bucket that reaches down over the hand."""

from kit import punch

GRADE = "Salvage"
COLORS = ("#c08a24", "#4c5358", "#ded6c4", "#17191c", "#3c2a20")


def build():
    return punch.arm("SalvageFist3", 2, 3)
