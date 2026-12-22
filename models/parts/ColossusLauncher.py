"""Eruptor: the Colossus splash launcher. The drum of a concrete mixer turns behind the barrel, with a spiral fin around it and five
chambers of molten rock."""

import math

from kit.blend import cog, round_face, scars, scars_on
from kit.kit import Part, box, frame
from kit.launcher import barrel, base, plate, shell, wrap
from kit.scattergun import bore
from kit.weapon import SIDES, collar, top

GRADE = "Colossus"
MUZZLE = (0, 14, 0)
GLOW = "#ff7a1f"
#         dirty white drum, safety red, deep blue cab, black, concrete
COLORS = ("#c9c5b8", "#a5302a", "#2f4a66", "#1b1c1e", "#8b8881")

DRUM = [(4.4, 4.9), (5.0, 5.5), (7.2, 6.5), (9.0, 6.55), (11.0, 5.6)]


def radius(y):
    for (a, r), (b, q) in zip(DRUM, DRUM[1:]):
        if y <= b:
            return r + (q - r) * (y - a) / (b - a)
    return DRUM[-1][1]


def build():
    p = Part("ColossusLauncher", (14, 28, 14), seed=415)
    base(p, "Accent")
    with p.group("Upper and lower shell"):
        scars(p, top(5.72, 1.6), 1.6, 1.8, 6)
    with p.group("Mixer drum with five chambers"):
        p.turned("Primary", (0, 4.4, 0), (0, 11.0, 0), [((y - 4.4) / 6.6, r) for y, r in DRUM], 48)
        for i in range(5):
            a = math.pi / 2 + math.tau * i / 5
            x, z = math.cos(a) * 3.95, math.sin(a) * 3.95
            bore(p, "Hardware", x, 11.0, z, 1.3, 1.3)
            p.turned("Glow", (x, 11.0, z), (x, 11.6, z), [(0, 0.98), (0.7, 0.9), (1, 0.5)], 14)
        scars_on(p, round_face(DRUM), (0, math.tau), (5.2, 10.8), 14)
    with p.group("Red spiral stripes"):
        for k in range(5):
            wrap(p, "Secondary", [4.9 + 0.5 * i for i in range(13)], lambda y, k=k: math.tau * k / 5 + (y - 4.8) * 0.17, 0.5, radius, 0.2)
    with p.group("Ring gear and rollers"):
        cog(p, "Hardware", 3.9, 4.8, 5.8, 32, 0.45)
        for s in (-1, 1):
            p.turned("Detail", (s * 5.0, 3.0, -4.4), (s * 5.0, 5.3, -4.4), [(0, 0.8), (0.1, 1.1), (0.9, 1.1), (1, 0.8)], 16)
    with p.group("Barrel in the middle"):
        barrel(p, "Hardware", [(10.4, 2.5), (12.7, 2.5), (12.9, 2.9), (13.7, 2.9), (14, 2.7)], 0.65, 11.4, 32)
        collar(p, "Secondary", 11.6, 12.2, 2.48, 2.48, 0.28, sides=32)
        shell(p, "Primary", (0, 12.0, 0), 1.65, sides=18)
    with p.group("Charge hopper"):
        rings = [[(x, y - 9.4, z) for x, y in box(-w, -d, w, d, 0.6)] for w, d, z in ((2.2, 1.6, 3.6), (2.4, 1.8, 4.6), (4.2, 3.2, 6.6), (4.2, 3.2, 6.85), (3.7, 2.7, 6.85), (2.0, 1.4, 5.0))]
        p.loft("Primary", frame((0, 0, 0), (1, 0, 0), (0, 1, 0)), rings)
        p.slab("Glow", top(4.95, -9.4), box(-1.7, -1.1, 1.7, 1.1, 0.4), 0.5, 0.1)
    with p.group("Engine block"):
        plate(p, "Accent", -13.2, -6.0, 5.4, 4.4, 1.1, 0.5, 0, -0.8)
        for side, s in SIDES:
            for i in range(4):
                p.slab("Hardware", side(s * 5.4), [((-11.6 + 1.3 * i) * s + a, b) for a, b in box(-0.36, -2.9, 0.36, 1.1, 0.2)], 0.14, 0.04)
            p.turned("Secondary", (s * 5.9, -12.4, -4.2), (s * 5.9, -7.0, -4.2), [(0, 0.8), (0.03, 0.95), (0.97, 0.95), (1, 0.8)], 18)
        p.turned("Hardware", (0, -13.0, -0.8), (0, -14, -0.8), [(0, 3.2), (0.5, 3.2), (0.7, 2.5), (1, 2.2)], 28)
        p.turned("Glow", (0, -13.6, -0.8), (0, -13.95, -0.8), [(0, 1.3), (1, 1.2)], 20)
    with p.group("Chute, folded along the side"):
        path = [(5.75, -5.8, 3.3), (5.9, -8.6, 3.7), (5.9, -12.8, 3.2)]
        p.bent("Primary", path, [2.2, 2.3, 2.5], 0.3, (0.25, 0, 1), 0.08)
        for d in (-1.1, 1.1):
            p.bent("Primary", [(x + 0.35 + d * 0.25, y, z + d) for x, y, z in path], [0.9] * 3, 0.25, (1, 0, 0), 0.06)
    return p
