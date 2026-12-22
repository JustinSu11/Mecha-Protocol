"""Hammer of Heaven: one giant bore. Marble rings float around a burning barrel, and four golden legs reach up to hold it."""

import math

from kit.bazooka import hoop
from kit.scatter import pipe
from kit.siege import leaning, shell, spot, start

GRADE = "God"
STYLE = "Siege mortar"
COLORS = ("#e9e4d8", "#2f7f86", "#c08a2c", "#22252c", "#8d8a80")
GLOW = "#ffc800"


def build():
    p = start("GodMortar")
    with p.group("Floating rings"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -9.0), [(0, 6.4), (0.3, 6.9), (1, 6.9)], 56)
        p.turned("Glow", (0, 0, -9.05), (0, 0, -8.6), [(0, 7.05), (1, 7.05), (1, 6.0), (0, 6.0), (0, 7.05)], 48)
        p.turned("Primary", (0, 0, -8.75), (0, 0, -7.75), [(0, 7.3), (0.3, 7.8), (0.7, 7.8), (1, 7.3)], 56)
    with p.group("Barrel"), p.placed(leaning(STYLE)):
        pipe(p, "Glow", -14.2, -1.6, [(0, 3.6), (0.05, 4.3), (1, 4.75), (1, 4.2), (0.42, 4.1), (0.42, 0.03)], z=0, sides=44)
        for y0, y1, r in ((-13.4, -9.6, 4.95), (-9.0, -6.0, 5.2), (-5.4, -3.2, 5.4)):
            hoop(p, "Primary", y0, y1, r, 4.25, 0, sides=44, edge=0.4)
        hoop(p, "Accent", -9.5, -9.1, 4.85, 4.2, 0, sides=44, edge=0.1)
        hoop(p, "Accent", -5.9, -5.5, 5.05, 4.3, 0, sides=44, edge=0.1)
        pipe(p, "Hardware", -15.2, -13.6, [(0, 2.2), (0.4, 3.4), (1, 4.0)], z=0, sides=10)
    with p.group("Mouth"), p.placed(leaning(STYLE)):
        hoop(p, "Primary", -2.7, 0.0, 6.0, 4.1, 0, sides=44, edge=0.6)
        hoop(p, "Accent", -0.7, 0.12, 5.0, 4.0, 0, sides=44, edge=0.2)
        for i in range(8):
            a = math.tau * (i + 0.5) / 8
            c, s = math.cos(a), math.sin(a)
            p.turned("Accent", (c * 5.7, -1.35, s * 5.7), (c * 6.25, -1.35, s * 6.25), [(0, 0.7), (0.6, 0.7), (1, 0.4)], 6)
    with p.group("Shell in the barrel"), p.placed(leaning(STYLE)):
        shell(p, (0, -11.5, 0), (0, -1.3, 0), 3.2, 11, 36)
    with p.group("Four golden legs"):
        for sx in (1, -1):
            for front in (1, -1):
                low = (sx * 5.0, front * 6.2, -8.2)
                back = 5.0 if front > 0 else 7.6
                hold = spot(STYLE, back, -front * 3.5, sx * 4.2)
                mid = (sx * 6.6, front * 7.2, -3.6)
                p.horn("Accent", [low, mid, hold], [1.35, 1.3, 0.85], 6, 0.75)
                p.horn("Primary", [(sx * 5.6, front * 7.0, -6.4), (sx * 6.7, front * 7.7, -3.8), (sx * 6.4, front * 6.8, -1.2)], [0.9, 1.35, 0.5], 6, 0.6)
                p.turned("Primary", (low[0], low[1], -9.0), (low[0], low[1], -6.9), [(0, 1.7), (0.4, 1.8), (1, 1.3)], 8)
    return p
