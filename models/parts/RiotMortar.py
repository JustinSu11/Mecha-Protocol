"""Checkpoint: the Riot mortar. A police truck that blocks the road: grille and push bar in front, a light bar across the back."""

import math

from kit.blend import round_face, scars, scars_on
from kit.kit import Part, box
from kit.mortar import DECK, base, gun, pipe
from kit.weapon import SIDES, collar, right, top, front

GRADE = "Riot"
STYLE = "Siege mortar"
GLOW = "#4aa8ff"
#         police white, midnight blue, amber, black rubber, chrome
COLORS = ("#d4d6d6", "#26344e", "#dd8a24", "#17181a", "#a6aaad")


def build():
    p = Part("RiotMortar", (16, 20, 20), seed=507)
    base(p, STYLE, "Secondary", cheek="Primary")
    with p.group("Star on both doors"):
        for side, s in SIDES:
            star = [(math.cos(math.tau * k / 14) * (0.95 if k % 2 else 1.6), math.sin(math.tau * k / 14) * (0.95 if k % 2 else 1.6)) for k in range(14)]
            for y in (-3.0,):
                p.slab("Accent", side(s * 6.62), [(y * s + a * 0.75, -3.0 + b * 0.75) for a, b in star], 0.22, 0.05)
    with p.group("Truck front"):
        p.slab("Secondary", right(-5.4), [(3.4, DECK - 0.4), (8.6, DECK - 0.4), (8.6, -2.5), (7.8, -1.7), (3.6, -0.9)], 10.8, 0.3, both=True)
        p.slab("Hardware", front(8.5, 0, -3.7), box(-3.0, -1.1, 3.0, 1.0, 0.25), 0.3, 0.08)
        for k in range(3):
            p.slab("Primary", front(8.7, 0, -4.4 + 0.7 * k), box(-2.9, -0.14, 2.9, 0.14, 0.05), 0.3, 0.06)
        for s in (-1, 1):
            p.turned("Primary", (s * 4.2, 8.3, -3.6), (s * 4.2, 9.0, -3.6), [(0, 0.95), (0.8, 0.95), (1, 0.8), (0.8, 0.6)], 18)
            p.slab("Accent", front(8.5, s * 4.2, -5.0), box(-0.8, -0.3, 0.8, 0.3, 0.1), 0.3, 0.08)
        scars(p, top(-1.72, 5.6), 3.2, 0.9, 7, "Primary")
    with p.group("Push bar"):
        p.slab("Hardware", front(8.6, 0, -7.0), box(-6.4, -0.85, 6.4, 0.85, 0.35), 1.2, 0.25)
        for x in (-2.2, 2.2):
            p.slab("Hardware", right(x - 0.3), [(8.7, -7.6), (9.9, -7.6), (9.9, -2.6), (9.4, -2.0), (8.9, -2.0), (9.3, -2.8)], 0.6, 0.12, both=True)
        for z in (-5.2, -3.2):
            p.turned("Hardware", (-2.3, 9.6, z), (2.3, 9.6, z), [(0, 0.28), (1, 0.28)], 10)
        for s in (-1, 1):
            for k in range(3):
                x = s * (3.4 + 1.1 * k)
                p.slab("Accent", front(9.75, x, -7.0), [(-0.45, -0.75), (0.05, -0.75), (0.45, 0.75), (-0.05, 0.75)], 0.14, 0.03)
    with p.group("Four tires"):
        for _, s in SIDES:
            for y in (-5.4, 5.6):
                p.turned("Hardware", (s * 6.0, y, -7.6), (s * 8.0, y, -7.6), [(0, 2.1), (0.1, 2.35), (0.8, 2.35), (0.95, 2.1), (1, 1.5), (0.86, 1.4)], 28)
                p.turned("Detail", (s * 7.4, y, -7.6), (s * 7.95, y, -7.6), [(0, 1.42), (0.5, 1.4), (0.6, 0.7), (1, 0.5)], 18)
    with p.group("Huge bore"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Primary", [(-11.2, 3.6), (-10.6, 4.9), (-7.4, 5.2), (-2.0, 5.2), (-1.8, 5.75), (-0.3, 5.75), (0, 5.45)], "Accent", 44)
        collar(p, "Secondary", -6.6, -2.8, 5.16, 5.16, 0.2, sides=44, chamfer=0.07)
        scars_on(p, round_face([(-6.6, 5.36), (-2.8, 5.36)]), (0, math.tau), (-6.2, -3.2), 12, "Primary")
        for k in range(12):
            a = math.tau * k / 12
            p.slab("Accent", front(-0.06, 0, 0), [(math.cos(a + d) * r, math.sin(a + d) * r) for d, r in ((0, 4.7), (0, 5.4), (0.24, 5.4), (0.24, 4.7))][::-1], 0.14, 0.03)
    with p.group("Light bar"):
        p.slab("Secondary", top(DECK - 0.1, -6.8), box(-5.6, -1.7, 5.6, 1.5, 0.6), 3.0, 0.3)
        p.slab("Hardware", top(DECK + 2.8, -6.8), box(-6.6, -1.1, 6.6, 1.1, 0.4), 0.6, 0.15)
        for x0, x1, c in ((-6.3, -2.2, "Glow"), (2.2, 6.3, "Glow"), (-1.9, 1.9, "Primary")):
            p.slab(c, top(DECK + 3.3, -6.8), box(x0, -0.95, x1, 0.95, 0.3), 1.25, 0.25)
    return p
