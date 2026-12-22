"""Raid Bells. Three black bell mouths on one round body, with a belt of shells that runs up from the floor."""

from kit.scatter import case
from kit.siege import FLOOR, barrel, cheeks, flare, hoop, leaning, shell, start, turntable, wear

GRADE = "Warlord"
STYLE = "Carpet"
COLORS = ("#2d4030", "#8f7a3a", "#b7a68c", "#17191c", "#4b5056")
GLOW = "#5a5cff"


def build():
    p = start("WarlordMortar3")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.6, 12)
    with p.group("Bells"), p.placed(leaning(STYLE)):
        for x in (-3.5, 0, 3.5):
            barrel(p, "Hardware", 8.0, 1.65, 1.42, x=x, sides=28, deep=2.6, y1=-3.4)
            flare(p, "Hardware", -3.6, 0.06, 1.6, 2.5 if x == 0 else 2.3, 1.38, 2.0, x, 28)
            hoop(p, "Glow", -4.4, -4.0, 1.95, 1.5, 0, x, 28, 0.06)
    with p.group("Round body"), p.placed(leaning(STYLE)):
        p.turned("Primary", (-6.0, -9.0, 0), (6.0, -9.0, 0), [(0, 3.6), (0.05, 4.1), (0.3, 4.1), (0.32, 3.8), (0.35, 4.1), (0.65, 4.1), (0.68, 3.8), (0.7, 4.1), (0.95, 4.1), (1, 3.6)], 36)
        for x in (-2.0, 2.0):
            p.turned("Glow", (x - 0.2, -9.0, 0), (x + 0.2, -9.0, 0), [(0, 3.95), (1, 3.95)], 36)
        case(p, "Primary", [(-7.4, 5.6, -2.5, 2.5), (-4.9, 5.4, -2.1, 2.1)], corner=0.4)
    with p.group("Cheeks"):
        cheeks(p, STYLE, "Secondary", 6.0, [(-6.0, FLOOR - 0.1), (6.0, FLOOR - 0.1), (4.2, -4.8), (3.4, 0.4), (2.4, 1.6), (0.0, 1.6), (-1.2, 0.4), (-4.4, -4.8)], 1.0, 9.0, 2.0)
    with p.group("Belt"):
        path = [(-4.6, -7.8), (-6.4, -6.7), (-7.7, -4.8), (-8.0, -2.9), (-7.6, -1.0), (-6.4, 0.6), (-4.7, 1.6), (-3.0, 2.0)]
        for y, z in path:
            shell(p, (-3.6, y, z), (3.6, y, z), 0.9, 7, 18)
        for x in (-1.4, 1.0):
            p.bent("Hardware", [(x, y * 1.0, z) for y, z in path], [0.6] * len(path), 1.0, (1, 0, 0), 0.08)
    wear(p, 7)
    return p
