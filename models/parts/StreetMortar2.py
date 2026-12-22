"""Rooftop Drum. A turning drum of six shells hangs behind a slim green pipe, like a giant revolver."""

from kit.scatter import case
from kit.siege import FLOOR, barrel, cylinder, hoop, leaning, spot, start, strut, turntable, wear

GRADE = "Street"
STYLE = "Quick fuse"
COLORS = ("#2f6350", "#d8d2c2", "#d0802a", "#17191c", "#b6b9bd")


def build():
    p = start("StreetMortar2")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.2, 8)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 16.0, 2.8, 2.15, sides=32)
        for y in (-5.8, -4.4, -3.0):
            hoop(p, "Hardware", y - 0.35, y + 0.35, 3.2, 2.5, sides=32, edge=0.12)
        hoop(p, "Accent", -1.8, 0.06, 3.3, 2.17, sides=32, edge=0.35)
        case(p, "Secondary", [(-16.0, 3.3, -3.0, 3.2), (-14.2, 3.3, -3.0, 3.2)], corner=0.5)
    with p.group("Drum"), p.placed(leaning(STYLE)):
        cylinder(p, -14.0, -7.6, 6.2, 3.4, 6, 1.02, 3, plate="Secondary")
        case(p, "Hardware", [(-15.4, 1.4, 1.5, 8.0), (-14.0, 1.4, 1.5, 8.0)], corner=0.4)
    with p.group("Legs"):
        for s in (1, -1):
            strut(p, "Hardware", (s * 5.4, 5.6, FLOOR), spot(STYLE, 7.6, -1.6, s * 2.4), 0.8)
            strut(p, "Hardware", (s * 5.4, -5.0, FLOOR), spot(STYLE, 10.6, 0.6, s * 2.8), 0.8)
        with p.placed(leaning(STYLE)):
            hoop(p, "Hardware", -9.0, -7.0, 3.6, 2.6, sides=8, edge=0.3)
    wear(p, 3)
    return p
