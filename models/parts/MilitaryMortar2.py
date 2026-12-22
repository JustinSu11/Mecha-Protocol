"""Dug In. A stubby barrel in a steel ball that turns in a round cup, with a ring of shells around it."""

import math

from kit.siege import barrel, hoop, leaning, ring, shell, start, wear

GRADE = "Military"
STYLE = "Siege mortar"
COLORS = ("#7a7050", "#4e5b62", "#c7a552", "#17191c", "#4b5056")
GLOW = "#ffd25a"


def build():
    p = start("MilitaryMortar2")
    with p.group("Cup"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -8.6), [(0, 7.0), (0.2, 7.5), (1, 7.5)], 40)
        p.turned("Primary", (0, 0, -9.0), (0, 0, -3.4), [(0, 7.9), (0.3, 7.9), (0.45, 7.2), (0.85, 7.4), (1, 7.0), (1, 6.1), (0.3, 6.1)], 12)
        p.turned("Accent", (0, 0, -4.6), (0, 0, -4.0), [(0, 7.45), (0.2, 7.6), (0.8, 7.6), (1, 7.45)], 12)
    with p.group("Steel ball"), p.placed(leaning(STYLE)):
        ring(p, "Secondary", -14.6, -3.8, [(0.5 + math.cos(math.pi * (1 - i / 14)) * 0.5, max(0.3, math.sin(math.pi * i / 14) * 6.0)) for i in range(13)], sides=40)
        hoop(p, "Glow", -9.4, -9.0, 6.08, 5.7, sides=40, edge=0.05)
    with p.group("Barrel"), p.placed(leaning(STYLE)):
        barrel(p, "Primary", 6.4, 4.75, 4.05, deep=3.5, sides=40)
        hoop(p, "Hardware", -4.6, -3.0, 5.4, 4.5, sides=40, edge=0.3)
        hoop(p, "Primary", -1.9, 0.06, 5.4, 4.07, sides=40, edge=0.4)
    with p.group("Shells"):
        for a in (-150, -120, -90, -60, -30):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            shell(p, (c * 8.0 * 0.93, s * 8.4, -7.2), (c * 7.0, s * 7.6, 0.2), 1.25, 5)
    wear(p, 5)
    return p
