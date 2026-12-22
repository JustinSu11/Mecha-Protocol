"""Old Bones. Three huge claws dig into the ground and hold a grooved pipe in the middle. Shells lean between them."""

import math

from kit.siege import FLOOR, barrel, hoop, leaning, shell, start

GRADE = "Extinction"
STYLE = "Mortar"
COLORS = ("#b9a47e", "#3a3834", "#7c5a34", "#17191c", "#4b5056")
GLOW = "#d28214"


def build():
    p = start("ExtinctionMortar3")
    with p.group("Plate"):
        p.turned("Hardware", (0, 0, -10), (0, 0, -8.8), [(0, 6.4), (0.3, 7.0), (1, 6.6)], 9)
        p.turned("Glow", (0, 0, -8.9), (0, 0, -8.5), [(0, 4.6), (1, 4.6)], 32)
    with p.group("Grooved pipe"), p.placed(leaning(STYLE)):
        barrel(p, "Secondary", 14.4, 3.4, 2.6, deep=6)
        for i in range(7):
            y = -13.6 + i * 1.5
            hoop(p, "Secondary", y, y + 0.95, 4.2 - i * 0.06, 3.0, sides=36, edge=0.25)
        hoop(p, "Glow", -2.9, -2.4, 3.8, 3.0, sides=36, edge=0.1)
        hoop(p, "Primary", -2.3, 0.06, 4.6, 2.81, sides=9, edge=0.5)
    with p.group("Claws"):
        for a, top in ((-90, (0, -4.2, 3.6)), (30, (4.6, 2.2, 3.2)), (150, (-4.6, 2.2, 3.2))):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
            p.horn("Primary", [(c * 5.0, s * 5.0, -9.2), (c * 7.3, s * 7.6, -7.6), (c * 6.9, s * 7.4, -2.0), top], [0.6, 1.7, 1.45, 0.5], 6, 0.75)
            p.turned("Hardware", (c * 7.0, s * 7.2, -5.6), (c * 6.9, s * 7.2, -4.4), [(0, 1.75), (0.2, 1.95), (0.8, 1.95), (1, 1.75)], 12)
    with p.group("Collar"), p.placed(leaning(STYLE)):
        hoop(p, "Hardware", -6.8, -4.4, 4.9, 3.6, sides=12, edge=0.35)
        hoop(p, "Accent", -5.9, -5.3, 5.05, 4.5, sides=12, edge=0.1)
    with p.group("Shells"):
        for x, y in ((3.9, 6.2), (-3.9, 6.2), (0, 7.2)):
            shell(p, (x, y, FLOOR - 0.4), (x * 0.86, y * 0.9, FLOOR + 6.2), 1.3, 10)
    return p
