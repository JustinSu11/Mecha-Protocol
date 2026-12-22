"""Tribute: three fat barrels side by side in one armored block, with the next three shells standing behind them."""

from kit.bazooka import hoop, tube
from kit.scatter import case, pipe
from kit.shell import chips
from kit.siege import FLOOR, leaning, plate, shell, spot, start, turntable

GRADE = "Warlord"
STYLE = "Carpet"
COLORS = ("#7d1f1c", "#2c2a2e", "#b98a35", "#17181b", "#8b8580")
GLOW = "#ff782d"


def build():
    p = start("WarlordMortar")
    with p.group("Turntable"):
        turntable(p)
        p.turned("Glow", (0, 0, -9.35), (0, 0, -9.0), [(0, 7.66), (1, 7.66)], 48)
    with p.group("Three barrels"), p.placed(leaning(STYLE)):
        for x in (-3.5, 0, 3.5):
            tube(p, "Hardware", -9.0, 0, 1.72, z=0, x=x, hole=1.42, deep=6.5, sides=32)
            hoop(p, "Accent", -1.9, 0, 2.15, 1.4, 0, x, sides=32, edge=0.22)
            pipe(p, "Hardware", -3.2, -2.55, [(0, 1.36), (1, 1.36)], x, 0, sides=32)
            pipe(p, "Hardware", -2.7, -0.4, [(0, 1.46), (1, 1.46), (1, 1.3), (0, 1.3), (0, 1.46)], x, 0, sides=32)
            pipe(p, "Glow", -3.0, -2.2, [(0, 1.8), (1, 1.8)], x, 0, sides=32)
    with p.group("Armored block"), p.placed(leaning(STYLE)):
        case(p, "Glow", [(-14.8, 5.0, -2.6, 2.6), (-3.0, 5.6, -2.8, 2.8)], corner=0.5)
        for y0, y1, w in ((-15.3, -11.9, 5.2), (-11.5, -7.4, 5.7), (-7.0, -2.8, 5.85)):
            case(p, "Primary", [(y0, w - 0.25, -3.1, 3.1), (y1, w, -3.35, 3.35)], corner=0.5)
        case(p, "Hardware", [(-16.4, 3.6, -1.9, 1.9), (-15.0, 4.4, -2.5, 2.5)], corner=0.5)
        case(p, "Secondary", [(-10.9, 1.8, -3.8, -2.9), (-3.4, 2.4, -4.0, -2.9)], corner=0.4)
    with p.group("Cheeks"):
        for s in (1, -1):
            x = s * 5.9
            plate(p, "Secondary", x, [(-6.0, FLOOR - 0.1), (6.0, FLOOR - 0.1), (5.2, -6.0), (2.9, -0.2), (1.6, 1.0), (-0.9, 1.0), (-2.2, -0.2), (-5.4, -6.0)], 1.0)
            at = spot(STYLE, 10)
            p.turned("Hardware", (s * 5.4, at.y, at.z), (s * 7.5, at.y, at.z), [(0, 2.3), (0.6, 2.3), (0.95, 2.2), (1, 1.95)], 28)
            p.turned("Accent", (s * 7.3, at.y, at.z), (s * 7.95, at.y, at.z), [(0, 1.3), (0.6, 1.3), (1, 1.05)], 6)
            plate(p, "Glow", s * 6.75, [(-3.4, -7.0), (3.4, -7.0), (3.2, -6.6), (-3.2, -6.6)], 0.3, 0.04)
    with p.group("Next three shells"), p.placed(leaning(STYLE)):
        for x in (-3.5, 0, 3.5):
            shell(p, (x, -13.0, 4.9), (x, -4.0, 4.9), 1.6, 7)
        for y in (-10.6, -7.2):
            case(p, "Hardware", [(y - 0.45, 5.3, 2.8, 4.9), (y + 0.45, 5.3, 2.8, 4.9)], corner=0.2)
    with p.group("Chips"):
        chips(p, 10, 3, size=0.8)
    return p
