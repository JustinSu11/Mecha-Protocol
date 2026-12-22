"""Skyfall. A pipe like a stone tower with four thick steps, held by four buttresses. Blue light runs in the seams."""

from kit.siege import FLOOR, barrel, hoop, leaning, shell, shine, spot, start, turntable, wear

GRADE = "Colossus"
STYLE = "Mortar"
COLORS = ("#8fa3ad", "#2d4456", "#c8603a", "#17191c", "#4b5056")
GLOW = "#4a8dff"


def build():
    p = start("ColossusMortar")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.7, 12)
    with p.group("Stepped pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 14.0, 3.0, 2.6, deep=6)
        shine(p, -13.0, -2.6, 3.3, sides=36)
        for y0, y1, r in ((-14.4, -10.6, 5.0), (-10.2, -6.8, 4.55), (-6.4, -3.6, 4.1)):
            hoop(p, "Primary", y0, y1, r, 3.1, sides=10, edge=0.35)
        hoop(p, "Primary", -3.2, 0.06, 4.95, 2.78, sides=10, edge=0.5)
        hoop(p, "Accent", -2.0, -1.2, 5.1, 4.4, sides=10, edge=0.12)
    with p.group("Buttresses"):
        for sx in (1, -1):
            for front in (1, -1):
                at = spot(STYLE, 6.6 if front > 0 else 9.6, -front * 2.6, sx * 3.4)
                p.horn("Secondary", [(sx * 5.9, front * 5.6, FLOOR), (sx * 5.7, front * 5.2 + 0.4, -4.4), at], [1.7, 1.5, 1.0], 6, 0.8)
                p.turned("Hardware", (sx * 5.9, front * 5.6, FLOOR - 0.2), (sx * 5.9, front * 5.6, FLOOR + 1.1), [(0, 2.0), (0.6, 2.0), (1, 1.6)], 8)
    with p.group("Shells"):
        for s in (1, -1):
            shell(p, (s * 6.4, 0, FLOOR - 0.1), (s * 6.4, 0, FLOOR + 6.8), 1.4, 8)
    wear(p, 8)
    return p
