"""Side Pipes: flared like a wheel arch, with two exhaust pipes past the elbow."""

from kit import punch

GRADE = "Street"
COLORS = ("#a02c34", "#35383e", "#cfd2d4", "#17191c", "#3c2a20")


def build():
    return punch.arm("StreetFist2", 3, 2)
