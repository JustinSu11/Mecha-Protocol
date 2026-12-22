"""Hailfire. Fins turn around the pipe like a storm, over a round intake full of blue light."""

import math

from kit.siege import barrel, hoop, leaning, shine, spot, start, wear

GRADE = "Cataclysm"
STYLE = "Quick fuse"
COLORS = ("#2f3a4a", "#7a8894", "#c8a24a", "#17191c", "#4b5056")
GLOW = "#5fe6ff"


def build():
    p = start("CataclysmMortar")
    with p.group("Intake"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -8.8), [(0, 6.8), (0.3, 7.4), (1, 7.4)], 40)
        p.turned("Primary", (0, 0, -9.1), (0, 0, -6.4), [(0, 7.8), (0.4, 7.8), (1, 6.6), (1, 5.4), (0.3, 5.4)], 40)
        p.turned("Glow", (0, 0, -8.6), (0, 0, -7.6), [(0, 5.5), (1, 5.5)], 32)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 15.8, 2.7, 2.15, sides=32)
        shine(p, -13.6, -2.4, 2.95, sides=32)
        hoop(p, "Primary", -2.4, 0.06, 3.6, 2.17, sides=32, edge=0.45)
    with p.group("Turning fins"), p.placed(leaning(STYLE)):
        for i in range(6):
            points = []
            for k in range(9):
                a = math.radians(60 * i + k * 17)
                r = 3.1 + 1.25 * math.sin(math.pi * k / 8)
                points.append((math.cos(a) * r, -14.0 + k * 1.42, math.sin(a) * r))
            p.horn("Primary", points, [0.5, 1.15, 1.15, 0.45], 6, 0.75)
    with p.group("Bearing"):
        for s in (1, -1):
            p.horn("Secondary", [(s * 6.2, -1.0, -7.0), (s * 7.0, -1.4, -4.2), spot(STYLE, 10.4, 0, s * 4.6)], [1.5, 1.2, 1.0], 6, 0.8)
        with p.placed(leaning(STYLE)):
            hoop(p, "Hardware", -11.2, -9.6, 5.0, 4.0, sides=36, edge=0.3)
            hoop(p, "Accent", -10.7, -10.1, 5.15, 4.6, sides=36, edge=0.08)
    wear(p, 9)
    return p
