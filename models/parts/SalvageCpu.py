"""Secondhand Brain: the Salvage CPU. An open cage around a brain of old cable, with a car battery and the price tag still on."""

import math

from kit.block import FACES, FRONT, WALLS, on, skeleton
from kit.kit import Part, box
from kit.weapon import top

GRADE = "Salvage"


def build():
    p = Part("SalvageCpu", (20, 20, 20), seed=601)
    skeleton(p)
    # The brain: two halves of thick folds.
    for s in (1, -1):
        for k in range(5):
            tilt = -0.9 + k * 0.45
            fold = []
            for i in range(13):
                a = -1.35 + i * 2.7 / 12
                b = tilt + 0.14 * math.sin(i * 1.1 + k * 2)
                fold.append((s * (0.5 + math.cos(a) * math.cos(b) * 4.1), math.sin(a) * 4.7, math.sin(b) * 4.6 + 0.2))
            p.horn("Accent", fold, [0.5, 0.82, 0.82, 0.82, 0.5], 12)
    # Corner plates from different machines. No two corners got the same.
    for n, (face, turn) in enumerate((f, t) for f in FACES for t in range(4)):
        if n % 5 in (1, 3):
            continue
        reach = 4.6 - (n * 7 % 4) * 0.5
        plate = [(8.9, reach), (8.9, 7.9), (7.9, 8.9), (reach, 8.9)]
        p.slab("Primary", on(face, 8.9, turn), p.chipped(plate, 1), 0.6, 0.16)
        for x, y in ((8.1, 6.3), (6.3, 8.1)):
            p.bolt(on(face, 9.5, turn), x, y, 0, 0.3)
    # Repairs on the beams.
    for face, turn in ((WALLS[0], 1), (WALLS[1], 3), (WALLS[2], 0), (WALLS[3], 2)):
        p.patch("Accent", on(face, 9.0, turn), 8.2, 0, 1.7, 3.0, 0.08, turn % 2 == 0)
    # A car battery in the bottom corner, with cables to the brain.
    p.slab("Primary", top(-7.6, 5.4, 5.4), box(-2.2, -1.7, 2.2, 1.7, 0.35), 3.2, 0.25, both=True)
    p.slab("Accent", top(-4.5, 5.4, 5.4), box(-2.3, -1.8, 2.3, 1.8, 0.35), 0.5, 0.15, both=True)
    for x in (4.2, 6.6):
        p.turned("Detail", (x, 5.4, -4.1), (x, 5.4, -3.2), [(0, 0.5), (0.4, 0.5), (0.5, 0.36), (1, 0.32)], 12)
        p.hose([(x, 5.4, -3.4), (x, 5.2, -2.0), (x * 0.7, 4.2, -1.2), (x * 0.4, 3.4, -0.6)], 0.3)
    # Jumper cables hang from the cage.
    p.hose([(-7.6, 7.6, 7.0), (-6.6, 6.8, 4.0), (-5.0, 5.4, 2.6), (-2.6, 3.6, 1.6)], 0.34)
    p.hose([(-7.6, -7.6, 7.0), (-7.2, -6.0, 3.4), (-5.2, -4.4, 2.2), (-3.0, -2.8, 1.4)], 0.34)
    p.hose([(7.6, -7.6, -7.0), (6.8, -6.4, -3.8), (5.0, -5.0, -2.4), (2.8, -3.0, -1.6)], 0.34)
    # The price tag.
    tag = [(4.3, -8.0), (7.4, -8.0), (7.4, -3.4), (6.5, -2.3), (5.2, -2.3), (4.3, -3.4)]
    p.slab("Accent", on(FRONT, 9.3), [(-x, z + 7.4) for x, z in reversed(tag)], 0.4, 0.1, both=True)
    for z, w in ((1.0, 1.0), (2.0, 0.7), (3.0, 1.0)):
        p.slab("Primary", on(FRONT, 9.66, 0, -5.85, z - 1.5), box(-w, -0.2, w, 0.2, 0.06), 0.14, 0.04)
    p.hose([(5.85, 9.5, 4.4), (6.3, 9.6, 6.0), (7.4, 8.9, 8.0)], 0.16, "Accent")
    return p
