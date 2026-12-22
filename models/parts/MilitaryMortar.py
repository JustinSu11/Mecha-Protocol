"""Howitzer: the Military mortar. A railway howitzer: a riveted flat car on rail wheels, a huge bore, and a crane with the next shell."""

import math

from kit.blend import round_face, scars, scars_on, spot
from kit.kit import Part, box
from kit.mortar import DECK, base, bomb, gun, pipe
from kit.weapon import SIDES, cross, right, top

GRADE = "Military"
STYLE = "Siege mortar"
GLOW = "#ffd25a"
#         desert tan, dark timber, red oxide, black, bare steel
COLORS = ("#a3906a", "#54422f", "#83402c", "#1c1c1b", "#8e9091")


def build():
    p = Part("MilitaryMortar", (16, 20, 20), seed=509)
    base(p, STYLE)
    with p.group("Riveted girders of the car"):
        for side, s in SIDES:
            web = [(-8.4, -6.2), (-6.6, -7.4), (6.6, -7.4), (8.4, -6.2), (8.4, -5.2), (-8.4, -5.2)]
            p.slab("Primary", side(s * 7.0), [(a * s, b) for a, b in web][:: s], 0.75, 0.15)
            for i in range(9):
                p.turned("Detail", (s * 7.7, -7.2 + 1.8 * i, -5.7), (s * 7.95, -7.2 + 1.8 * i, -5.7), [(0, 0.24), (1, 0.14)], 6)
    with p.group("Four rail wheels"):
        for _, s in SIDES:
            for y in (-4.4, 4.4):
                p.turned("Hardware", (s * 5.9, y, -7.9), (s * 7.7, y, -7.9), [(0, 2.1), (0.25, 2.1), (0.32, 1.8), (0.95, 1.75), (1, 1.5), (0.8, 1.35), (0.8, 0.7), (1, 0.6)], 26)
    with p.group("Plank deck"):
        for i in range(5):
            for y0, y1 in ((4.6, 8.4), (-8.4, -5.0)):
                x = (i - 2) * 1.9
                p.slab("Secondary", top(DECK - 0.1), box(x - 0.86, y0, x + 0.86, y1 - 0.2 * (i % 2), 0.12), 0.4, 0.08)
    with p.group("Huge bore"), p.placed(pipe(STYLE)):
        gun(p, STYLE, "Primary", [(-11.0, 3.8), (-10.4, 5.1), (-6.6, 5.1), (-6.4, 4.7), (-2.6, 4.7), (-2.4, 5.2), (-1.4, 5.2), (-1.2, 5.6), (-0.3, 5.6), (0, 5.3)], "Accent", 44)
        for i in range(20):
            p.turned("Detail", spot(math.tau * i / 20, 5.15, -1.9), spot(math.tau * i / 20, 5.42, -1.9), [(0, 0.26), (1, 0.16)], 6)
        scars_on(p, round_face([(-6.4, 4.72), (-2.6, 4.72)]), (0, math.tau), (-6.0, -3.0), 12, "Detail")
    with p.group("Two recoil cylinders"), p.placed(pipe(STYLE)):
        for x in (-2.0, 2.0):
            p.turned("Hardware", (x, -10.4, 6.0), (x, -2.6, 6.0), [(0, 0.9), (0.04, 1.15), (0.62, 1.15), (0.66, 0.7), (0.92, 0.7), (0.94, 1.0), (1, 0.8)], 18)
        for y in (-8.6, -5.6, -2.8):
            p.slab("Accent", cross(y), [(-3.2, 4.4), (3.2, 4.4), (3.3, 6.6), (2.6, 7.2), (-2.6, 7.2), (-3.3, 6.6)], 0.8, 0.14, both=True)
    with p.group("Aiming wheel"):
        for x in (-1,):
            c = (x * 3.8, 6.8, -2.6)
            p.turned("Hardware", (c[0], c[1], DECK), c, [(0, 0.8), (0.2, 0.5), (1, 0.45)], 12)
            ring = [(c[0] + math.cos(math.tau * k / 16) * 1.35, c[1] + math.sin(math.tau * k / 16) * 1.35, c[2]) for k in range(17)]
            p.horn("Accent", ring, [0.2] * 3, 8)
            for k in range(3):
                a = math.tau * k / 3
                p.turned("Accent", c, (c[0] + math.cos(a) * 1.3, c[1] + math.sin(a) * 1.3, c[2]), [(0, 0.18), (1, 0.18)], 6)
    with p.group("Shell on its crane"):
        p.turned("Hardware", (5.4, -7.0, DECK), (5.4, -7.0, 3.2), [(0, 0.95), (0.06, 0.95), (0.08, 0.5), (1, 0.42)], 14)
        p.slab("Hardware", right(5.05), [(-7.6, 2.2), (-6.4, 2.2), (-6.4, 3.4), (-7.6, 3.4)], 0.7, 0.1)
        p.turned("Hardware", (5.4, -7.0, 2.9), (0.2, -7.6, 4.0), [(0, 0.42), (1, 0.28)], 10)
        p.turned("Detail", (0.4, -7.6, 3.9), (0.4, -7.6, 1.6), [(0, 0.12), (1, 0.12)], 6)
        bomb(p, "Accent", (0.4, -7.4, DECK + 0.3), (0.4, -7.4, DECK + 6.6), 1.6)
        scars(p, top(DECK + 0.32, -6.6), 3.6, 1.0, 4, "Detail")
    with p.group("Signal lamp"):
        p.turned("Hardware", (4.4, 7.2, DECK), (4.4, 7.2, -2.6), [(0, 0.9), (0.2, 0.9), (0.3, 0.7), (0.8, 0.7), (1, 0.9)], 14)
        p.turned("Glow", (4.4, 7.8, -3.5), (4.4, 8.2, -3.5), [(0, 0.55), (0.7, 0.5), (1, 0.3)], 14)
    return p
