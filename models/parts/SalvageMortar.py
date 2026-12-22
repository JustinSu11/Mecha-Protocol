"""Trash Chute. Three pipes that don't match, tied together with straps, on an A-frame of old beams."""

from kit.scatter import case
from kit.siege import FLOOR, barrel, flare, hoop, leaning, shell, spot, start, strut, turntable, wear

GRADE = "Salvage"
STYLE = "Carpet"
COLORS = ("#b03a2e", "#d8c9a0", "#c9943a", "#17191c", "#6d6a66")


def build():
    p = start("SalvageMortar")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.4, 8)
    with p.group("Three pipes"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 15.0, 1.85, 1.42, x=-3.5, sides=28, deep=5.5)
        barrel(p, "Hardware", 16.2, 1.7, 1.42, x=0, sides=28, deep=5.5)
        barrel(p, "Secondary", 14.2, 1.85, 1.42, x=3.5, sides=28, deep=5.5)
        flare(p, "Primary", -1.6, 0.06, 1.85, 2.3, 1.4, 1.8, -3.5, 28)
        hoop(p, "Accent", -2.2, 0.06, 2.05, 1.44, 0, 0, 28, 0.25)
        hoop(p, "Hardware", -1.2, 0.06, 2.3, 1.58, 0, 3.5, 8, 0.25)
        for y in (-13.0, -10.0):
            hoop(p, "Accent", y, y + 0.8, 2.1, 1.6, 0, 0, 28, 0.15)
    with p.group("Straps"), p.placed(leaning(STYLE)):
        for y in (-11.8, -5.2):
            case(p, "Hardware", [(y - 0.6, 5.7, -2.2, 2.2), (y + 0.6, 5.7, -2.2, 2.2)], corner=0.45)
            for s in (1, -1):
                p.turned("Accent", (s * 5.5, y, 0), (s * 6.2, y, 0), [(0, 0.8), (0.6, 0.8), (1, 0.55)], 6)
    with p.group("A-frame"):
        for s in (1, -1):
            hold = spot(STYLE, 5.2, 0, s * 6.4)
            strut(p, "Primary", (s * 6.4, 7.0, FLOOR), hold, 0.8)
            strut(p, "Primary", (s * 6.4, 0.6, FLOOR), hold, 0.8)
        strut(p, "Hardware", (-6.2, 6.4, -6.6), (6.2, 6.4, -6.6), 0.55)
    with p.group("Shells"):
        for x in (-4.4, -1.5, 1.5, 4.4):
            shell(p, (x, -6.4 if abs(x) < 2 else -5.8, FLOOR - 0.1), (x, -6.8 if abs(x) < 2 else -6.2, FLOOR + 5.6), 1.15, 2)
    wear(p, 2)
    return p
