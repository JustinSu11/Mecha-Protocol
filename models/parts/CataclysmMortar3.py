"""Rift Vent. The armor splits into three long blades that spread at the mouth, with fire between them."""

import math

from kit.siege import FLOOR, barrel, cheeks, cylinder, leaning, shine, start, staves, turntable, wear

GRADE = "Cataclysm"
STYLE = "Quick fuse"
COLORS = ("#4d5230", "#a33a2a", "#c7b23a", "#17191c", "#4b5056")
GLOW = "#ff320e"


def build():
    p = start("CataclysmMortar3")
    with p.group("Turntable"):
        turntable(p, "Primary", 7.5, 9)
    with p.group("Pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Hardware", 15.6, 2.6, 2.15, sides=32)
        shine(p, -14.6, -1.2, 2.9, sides=32)
    with p.group("Three blades"), p.placed(leaning(STYLE)):
        staves(p, "Primary", 3, 96, [(-15.2, 3.5), (-14.4, 4.1), (-9.6, 4.0)], 1.4, 90)
        staves(p, "Primary", 3, 84, [(-9.1, 4.0), (-4.6, 3.8), (-1.6, 4.4), (-0.1, 4.8)], 1.3, 90)
        staves(p, "Secondary", 3, 40, [(-8.4, 4.4), (-4.6, 4.2), (-2.4, 4.6)], 0.5, 90)
        for i in range(3):
            a = math.radians(30 + 120 * i)
            c, s = math.cos(a), math.sin(a)
            p.horn("Hardware", [(c * 3.0, -13.0, s * 3.0), (c * 4.3, -8.0, s * 4.3), (c * 3.4, -2.2, s * 3.4)], [0.5, 0.55, 0.4], 6)
    with p.group("Bearing"):
        cheeks(p, STYLE, "Secondary", 4.8, [(-5.8, FLOOR - 0.1), (5.8, FLOOR - 0.1), (3.0, -5.0), (1.2, 0.2), (-0.8, 0.2), (-3.4, -5.0)], 1.1, 10.8, 2.2, light=[(-2.4, -7.0), (2.4, -7.0), (2.2, -6.5), (-2.2, -6.5)])
    with p.group("Drum"), p.placed(leaning(STYLE)):
        cylinder(p, -15.0, -9.4, 6.0, 2.6, 5, 0.85, 9, plate="Primary")
    wear(p, 9)
    return p
