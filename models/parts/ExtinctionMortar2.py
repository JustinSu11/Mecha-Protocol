"""Crater Maker. A short fat pipe with a huge burned bell. Rough plates of rock are bolted around it."""

import math

from kit.siege import FLOOR, barrel, cheeks, flare, hoop, leaning, shine, start, stave, turntable

GRADE = "Extinction"
STYLE = "Mortar"
COLORS = ("#3a3f45", "#8a6f5a", "#b5703c", "#17191c", "#4b5056")
GLOW = "#ffd2aa"


def build():
    p = start("ExtinctionMortar2")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.7, 8)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 13.4, 3.3, 2.6, deep=5, y1=-4.4)
        shine(p, -12.4, -6.6, 3.7, sides=32)
    with p.group("Bell"), p.placed(leaning(STYLE)):
        flare(p, "Primary", -4.6, 0.06, 3.6, 5.4, 2.55, 4.6, sides=11)
        hoop(p, "Hardware", -6.9, -3.6, 4.4, 3.0, sides=11, edge=0.35)
        hoop(p, "Glow", -4.9, -4.5, 4.5, 3.6, sides=11, edge=0.06)
        for i in range(5):
            a = math.radians(72 * i + 20)
            c, s = math.cos(a), math.sin(a)
            p.horn("Hardware", [(c * 3.9, -5.6, s * 3.9), (c * 4.7, -2.4, s * 4.7), (c * 5.5, -0.7, s * 5.5)], [0.7, 0.6, 0.45], 6, 0.8)
    with p.group("Rock plates"), p.placed(leaning(STYLE)):
        for a, y0, y1, r, w in ((95, -12.8, -6.6, 5.2, 74), (175, -13.2, -8.2, 5.0, 66), (178, -7.8, -5.2, 4.7, 60), (250, -12.4, -9.4, 5.3, 64), (255, -9.0, -5.4, 4.9, 70), (325, -13.0, -7.4, 5.1, 62), (20, -11.8, -6.0, 5.0, 60)):
            stave(p, "Primary", a - w / 2, a + w / 2, [(y0, r - 0.6), (y0 + 0.7, r), (y1 - 0.5, r - 0.1), (y1, r - 0.5)], 1.1, 3)
    with p.group("Bearing"):
        cheeks(p, STYLE, "Secondary", 5.8, [(-6.2, FLOOR - 0.1), (6.0, FLOOR - 0.1), (4.6, -5.6), (2.0, -0.4), (-0.4, 0.4), (-2.4, -0.8), (-4.8, -5.2)], 1.0, 9.6, 2.2)
    return p
