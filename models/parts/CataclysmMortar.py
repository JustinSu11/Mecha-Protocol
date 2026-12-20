"""Hailfire: the Cataclysm mortar. Burning hail hangs in a cage around a slim pipe."""

import math

from kit.kit import Part
from kit.mortar import DECK, base, deck, pipe
from kit.weapon import collar, front, top

GRADE = "Cataclysm"
GLOW = "#ff5a1f"


def build():
    p = Part("CataclysmMortar", (16, 20, 20), seed=449)
    torn = [(-5.2, -7.0), (5.0, -7.2), (4.2, -2.6), (4.6, 0.4), (3.0, 3.8), (-1.6, 3.5), (-3.9, 3.0), (-3.5, 0.2), (-4.6, -2.4)]
    base(p, "Quick fuse", torn, 1)
    r = p.random
    with p.placed(pipe("Quick fuse")):
        # The cage: bent bars from a lower ring to the muzzle, with hailstones caught behind them.
        for i in range(9):
            a = math.pi * 2 * i / 9
            c, s = math.cos(a), math.sin(a)
            bar = [(c * 2.7, -6.4, s * 2.7), (c * 3.75, -5.2, s * 3.75), (c * 3.8, -3.0, s * 3.8), (c * 3.3, -1.0, s * 3.3), (c * 2.7, -0.4, s * 2.7)]
            p.horn("Accent", bar, [0.3, 0.34, 0.3, 0.3], 8)
        for i in range(27):
            a = math.pi * 2 * (i % 9 + 0.5) / 9 + r.uniform(-0.14, 0.14)
            y, size = (-5.0, -3.3, -1.75)[i // 9] + r.uniform(-0.35, 0.35), r.uniform(0.34, 0.62)
            p.ball("Glow", (math.cos(a) * 2.95, y, math.sin(a) * 2.95), size, 12)
        collar(p, "Primary", -7.4, -6.1, 2.25, 2.25, 0.95, sides=24, chamfer=0.25)
        collar(p, "Primary", -0.9, -0.05, 2.25, 2.25, 0.8, sides=24, chamfer=0.2)
        for i in range(7):
            a = math.pi * 2 * i / 7 + 0.2
            c, s = math.cos(a), math.sin(a)
            tall = r.uniform(0.5, 1.0)
            p.horn("Primary", [(c * 2.7, -0.9, s * 2.7), (c * 3.3, 0.0, s * 3.3), (c * 3.5, tall, s * 3.5)], [0.6, 0.55, 0.04], 6, 0.4, (-s, 0, c))
        collar(p, "Primary", -13.8, -11.0, 2.25, 2.25, 0.8, sides=8, chamfer=0.22)
        collar(p, "Primary", -10.6, -8.0, 2.25, 2.25, 0.6, sides=8, chamfer=0.22)
        collar(p, "Accent", -12.8, -12.2, 2.25, 2.25, 1.0, sides=8, chamfer=0.1)
    # A roof that the hail went through, as torn plates on the deck.
    p.armor("Primary", top(DECK - 0.05), [(-6.0, 5.6), (-1.0, 5.6), (-0.2, 7.4), (-1.4, 8.9), (-4.2, 8.9), (-6.0, 6.9)], 0.8, chips=1)
    p.armor("Primary", top(DECK - 0.05), [(0.0, 5.6), (6.0, 5.6), (6.0, 6.9), (4.2, 8.9), (-0.2, 8.9), (0.9, 7.3)], 1.05, chips=1)
    deck(p, front=False, chips=2)
    for x, y, size in ((-2.6, 7.3, 0.75), (3.2, 7.2, 0.95), (4.9, 6.4, 0.5), (-4.6, 6.6, 0.5)):
        p.ball("Glow", (x, y, -6.0 - (1 - size) * 0.5), size, 14)
        p.band("Accent", top(-6.45, y, x), [(math.cos(a) * size * 1.45, math.sin(a) * size * 1.45) for a in (math.pi * 2 * k / 9 for k in range(9))], 0, size * 0.4, 0, 0.35)
    for x in (-1, 1):
        for y, tall in ((-4.9, 1.8), (4.9, 0.6)):
            p.horn("Primary", [(x * 6.2, y, -7.3), (x * 6.6, y * 1.04, -4.6), (x * 6.5, y * 1.12, tall - 2.2), (x * 5.7, y * 1.25, tall)], [1.0, 1.0, 0.65, 0.05], 6, 0.45, (0, 1, 0))
    return p
