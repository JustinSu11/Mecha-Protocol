"""Kettle Drum. A short wide barrel hangs in a big ring between two posts, with gas canisters around the back."""

import math

from kit.siege import FLOOR, barrel, cheeks, hoop, leaning, ring, start, turntable, wear

GRADE = "Riot"
STYLE = "Siege mortar"
COLORS = ("#c8552a", "#3c3f45", "#d9dbd6", "#17191c", "#4b5056")
GLOW = "#4aa8ff"


def build():
    p = start("RiotMortar3")
    with p.group("Turntable"):
        turntable(p, "Secondary", 7.6, 12)
    with p.group("Barrel"), p.placed(leaning(STYLE)):
        ring(p, "Primary", -11.6, -4.6, [(0, 2.4), (0.12, 3.9), (0.35, 5.0), (0.9, 5.2), (1, 4.9)], sides=40)
        barrel(p, "Primary", 6.0, 4.75, 4.05, deep=4.4, sides=40)
        hoop(p, "Accent", -1.5, 0.06, 5.3, 4.07, sides=40, edge=0.35)
        for i in range(10):
            a = math.tau * i / 10
            c, s = math.cos(a), math.sin(a)
            p.turned("Hardware", (c * 4.6, -3.0, s * 4.6), (c * 4.85, -3.0, s * 4.85), [(0, 0.55), (1, 0.55)], 14)
    with p.group("Ring"), p.placed(leaning(STYLE)):
        hoop(p, "Hardware", -8.4, -5.4, 6.3, 5.0, sides=40, edge=0.35)
        hoop(p, "Glow", -7.1, -6.7, 6.4, 6.0, sides=40, edge=0.06)
    with p.group("Posts"):
        cheeks(p, STYLE, "Secondary", 6.0, [(-3.8, FLOOR - 0.1), (5.6, FLOOR - 0.1), (4.2, -5.0), (3.2, 0.6), (2.0, 1.8), (-0.2, 1.8), (-1.4, 0.6), (-2.6, -5.0)], 0.9, 6.9, 1.9)
    with p.group("Gas canisters"):
        for i in range(5):
            a = math.radians(200 + 35 * i)
            c, s = math.cos(a) * 6.0, math.sin(a) * 6.0
            p.turned("Accent", (c, s, FLOOR - 0.1), (c, s, FLOOR + 4.8), [(0, 1.3), (0.75, 1.3), (0.86, 0.9), (0.9, 0.45), (1, 0.45)], 20)
            p.turned("Primary", (c, s, FLOOR + 1.4), (c, s, FLOOR + 2.2), [(0, 1.36), (1, 1.36)], 20)
    wear(p, 4)
    return p
