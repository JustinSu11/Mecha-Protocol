"""Watchtower: an eight-sided tower with battlements around the wrist."""

from kit import punch

GRADE = "Siege"
COLORS = ("#8d8b84", "#5b5f64", "#93382c", "#17191c", "#4b5056")


def build():
    return punch.arm("SiegeFist2", 6, 2)
