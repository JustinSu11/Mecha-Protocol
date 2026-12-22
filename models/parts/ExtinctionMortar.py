"""Sky Burial. Long bent ribs stand around a burning pipe and close above it like a cage."""

import math

from kit.siege import FLOOR, barrel, hoop, hub, leaning, plate, start, turntable

GRADE = "Extinction"
STYLE = "Mortar"
COLORS = ("#5a5552", "#c9bc9c", "#8a5a34", "#17191c", "#4b5056")
GLOW = "#ff915f"


def build():
    p = start("ExtinctionMortar")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.4, 10)
        p.turned("Glow", (0, 0, FLOOR - 0.1), (0, 0, FLOOR + 0.25), [(0, 5.2), (1, 5.2)], 36)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 14.0, 3.0, 2.6, deep=6, steps=((-14.0, 3.6), (-10.0, 3.2), (-5.0, 3.0)))
        for y in (-11.6, -8.6, -5.6):
            hoop(p, "Glow", y - 0.35, y + 0.35, 3.75, 2.9, sides=36, edge=0.1)
        hoop(p, "Primary", -2.6, 0.06, 4.0, 2.62, sides=36, edge=0.4)
    with p.group("Ribs"), p.placed(leaning(STYLE)):
        for i in range(6):
            a = math.radians(60 * i + 30)
            c, s = math.cos(a), math.sin(a)
            p.horn("Secondary", [(c * 3.4, -13.4, s * 3.4), (c * 5.6, -10.4, s * 5.6), (c * 5.8, -5.4, s * 5.8), (c * 4.0, -1.7, s * 4.0)], [1.1, 1.0, 0.85, 0.4], 6, 0.7)
        hoop(p, "Accent", -8.0, -7.2, 5.3, 4.9, sides=6, edge=0.1)
    with p.group("Feet"):
        for s in (1, -1):
            plate(p, "Primary", s * 5.7, [(-5.0, FLOOR - 0.1), (5.2, FLOOR - 0.1), (3.4, -4.4), (0.8, -0.6), (-0.8, -0.6), (-3.2, -4.4)], 1.2)
        hub(p, STYLE, 10.0, 4.4, 7.95, 2.0)
    return p
