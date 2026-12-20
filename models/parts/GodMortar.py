"""Hammer of Heaven: the God mortar. A huge bore in a temple, with an anvil in front and the hammer cocked behind it."""

import math

from kit.kit import Part
from kit.mortar import DECK, base, pipe
from kit.weapon import around, collar, front, left, right, top

GRADE = "God"
GLOW = "#fff6d6"


def build():
    p = Part("GodMortar", (16, 20, 20), seed=461)
    gable = [(-4.8, -7.0), (4.8, -7.0), (4.8, 0.6), (3.2, 2.6), (0, 4.2), (-3.2, 2.6), (-4.8, 0.6)]
    base(p, "Siege mortar", gable, 0)
    with p.placed(pipe("Siege mortar")):
        collar(p, "Primary", -3.1, -1.6, 4.85, 4.85, 0.9, sides=40, chamfer=0.25)
        collar(p, "Accent", -1.5, -1.0, 4.85, 4.85, 0.7, sides=40)
        # The mouth is a ring of leaves.
        for i in range(16):
            a = math.pi * 2 * i / 16
            c, s = math.cos(a), math.sin(a)
            leaf = [(c * 5.0, -1.3, s * 5.0), (c * 5.7, -0.5, s * 5.7), (c * 5.9, 0.3, s * 5.9)]
            p.horn("Accent" if i % 2 else "Primary", leaf, [0.85, 0.95, 0.05], 6, 0.35, (-s, 0, c))
        for i in range(5):
            a = math.pi * (1.1 + 0.2 * i)
            p.slab("Primary", around(a, 4.8, -6.0), [(-2.6, -0.9), (2.4, -0.9), (2.8, 0), (2.4, 0.9), (-2.6, 0.9)], 0.5, 0.16)
        collar(p, "Accent", -9.6, -8.9, 4.75, 4.75, 0.55, sides=40)
    # The mark of the anvil in front, set in a gold frame.
    plate = [(-5.0, 5.3), (5.0, 5.3), (5.0, 6.9), (3.4, 9.1), (-3.4, 9.1), (-5.0, 6.9)]
    p.armor("Primary", top(DECK - 0.05), plate, 1.0, rivets=False)
    anvil = [(-1.3, 6.1), (1.3, 6.1), (0.75, 6.75), (0.75, 7.2), (2.6, 7.75), (2.6, 8.3), (-1.7, 8.3), (-3.1, 7.9), (-1.7, 7.45), (-0.75, 7.2), (-0.75, 6.75)]
    p.slab("Glow", top(DECK + 0.9), anvil, 0.28, 0.06)
    # The hammer behind the pipe, on two arms.
    for x in (-1, 1):
        p.slab("Accent", right(x * 1.5 - 0.4), [(-9.3, -7.3), (-6.6, -7.3), (-7.0, -5.2), (-7.2, 5.0), (-8.6, 5.0), (-8.9, -5.2)], 0.8, 0.18, both=True)
        p.turned("Accent", (x * 1.8, -8.0, -5.6), (x * 2.8, -8.0, -5.6), [(0, 1.0), (0.6, 1.0), (0.7, 0.7), (1, 0.55)], 18)
    p.slab("Primary", right(-3.0), [(-9.4, 4.6), (-6.3, 4.6), (-5.8, 5.2), (-5.8, 8.6), (-6.3, 9.2), (-9.4, 9.2), (-9.9, 8.6), (-9.9, 5.2)], 6.0, 0.4, both=True)
    for x in (-3.5, 2.5):
        p.slab("Accent", right(x), [(-9.5, 4.4), (-6.2, 4.4), (-5.6, 5.1), (-5.6, 8.7), (-6.2, 9.4), (-9.5, 9.4), (-9.95, 8.7), (-9.95, 5.1)], 1.0, 0.25, both=True)
    for s in (right, left):
        p.slab("Glow", s(3.4 if s is right else -3.4), [(q * (1 if s is right else -1), z) for q, z in (_star() if s is right else list(reversed(_star())))], 0.25, 0.05)
    # Columns on the towers.
    for x in (-1, 1):
        for y in (-5.9, 5.9):
            column = [(0, 1.0), (0.06, 1.0), (0.1, 0.65), (0.5, 0.72), (0.88, 0.62), (0.92, 1.0), (1, 1.0)]
            p.turned("Primary", (x * 4.6, y * 0.82, -7.3), (x * 4.6, y * 0.82, -2.4), column, 20)
            p.ball("Accent", (x * 4.6, y * 0.82, -1.7), 0.85, 18)
    return p


def _star():
    """A star with eight points on the face of the hammer."""
    turns = [(math.pi * i / 8, (1.35, 0.5)[i % 2]) for i in range(16)]
    return [(-7.8 + math.cos(a) * r, 6.9 + math.sin(a) * r) for a, r in turns]
