"""Howitzer: the Military mortar. Armor in steps around a huge bore, and a row of shells behind it."""

import math

from kit.kit import Part, box
from kit.mortar import DECK, base, deck, pipe
from kit.weapon import bottom, collar, front, right, top, tube

GRADE = "Military"


def build():
    p = Part("MilitaryMortar", (16, 20, 20), seed=431)
    base(p, "Siege mortar", [(-5.2, -7.0), (5.2, -7.0), (4.6, -3.2), (3.8, 2.2), (2.2, 3.7), (-2.2, 3.7), (-3.8, 2.2), (-4.6, -3.2)], 1)
    with p.placed(pipe("Siege mortar")):
        tube(p, "Primary", [(-2.6, 5.0, 5.0, 2.2), (-2.4, 5.6, 5.6, 2.2), (-0.9, 6.0, 6.0, 2.4), (-0.6, 5.8, 5.8, 2.3), (-0.6, 4.7, 4.7, 1.9), (-2.6, 4.7, 4.7, 1.9)], caps=False)
        collar(p, "Accent", -0.75, -0.05, 4.2, 4.2, 1.0, sides=36)
        collar(p, "Primary", -10.8, -9.6, 4.75, 4.75, 0.45, sides=36)
        # Cheek plates on the front of the pipe, one over the other like scales.
        for y, w in ((-8.6, 3.0), (-5.6, 3.3)):
            p.armor("Primary", bottom(-4.6), [(-w, y - 1.4), (w, y - 1.4), (w, y + 1.4), (w - 0.9, y + 2.5), (-w + 0.9, y + 2.5), (-w, y + 1.4)], 0.95 + (y + 8.6) * 0.1)
        for i in range(8):
            a = math.pi * 2 * (i + 0.5) / 8
            p.bolt(front(-0.6), math.cos(a) * 5.35, math.sin(a) * 5.35, 0, 0.3)
    deck(p, back=False, layer=None, chips=1)
    # Spades that dig in at the front.
    for x in (-3.2, 3.2):
        p.slab("Accent", right(x - 0.5), [(8.4, -9.9), (9.9, -9.9), (9.6, -7.6), (8.8, -6.3), (7.4, -6.3), (7.4, -7.3)], 1.0, 0.16, both=True)
    # Shells in a rack, with their noses up.
    p.slab("Primary", top(DECK - 0.05), box(-4.4, -9.2, 4.4, -5.8, 0.7), 1.3, 0.25)
    for x in (-3.0, -1.0, 1.0, 3.0):
        steps = [(0, 0.85), (0.5, 0.85), (0.52, 0.92), (0.58, 0.92), (0.6, 0.85), (0.74, 0.7), (0.9, 0.4), (0.92, 0.3), (1, 0.15)]
        p.turned("Accent", (x, -7.5, -6.2), (x, -7.5, -1.8), steps, 20)
    p.slab("Primary", top(-5.2), box(-4.2, -8.7, 4.2, -6.3, 0.5), 0.5, 0.12, both=True)
    # One lamp behind bars on each side of the rack.
    for x in (-5.5, 5.5):
        p.slab("Accent", top(DECK - 0.05), box(x - 0.9, -6.1, x + 0.9, -4.5, 0.3), 0.5, 0.1)
        p.caged_glow((x, -5.3, -6.8), (x, -5.3, -5.4), 0.6, 8, "Accent")
        p.turned("Accent", (x, -5.3, -5.5), (x, -5.3, -5.0), [(0, 0.75), (0.5, 0.75), (1, 0.4)], 16)
    return p
