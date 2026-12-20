"""Tribute: the Warlord mortar. Three crowned pipes, and the coins of the beaten melted into the base."""

import math

from kit.kit import Part
from kit.mortar import DECK, TUBES, base, pipe
from kit.weapon import around, bottom, collar, front, top

GRADE = "Warlord"
GLOW = "#ffb629"


def build():
    p = Part("WarlordMortar", (16, 20, 20), seed=439)
    shield = [(-4.4, -4.6), (0, -7.1), (4.4, -4.6), (4.2, 1.6), (2.4, 3.7), (-2.4, 3.7), (-4.2, 1.6)]
    base(p, "Carpet", shield, 0)
    for x in TUBES:
        with p.placed(pipe("Carpet", x)):
            collar(p, "Accent", -2.2, -1.5, 1.6, 1.6, 0.45, sides=24)
            collar(p, "Accent", -0.9, -0.1, 1.6, 1.6, 0.35, sides=24)
            # A crown around each mouth. The middle one is higher.
            for i in range(6):
                a = math.pi * 2 * (i + 0.5) / 6
                c, s = math.cos(a), math.sin(a)
                q = [(c * 1.75, -2.0, s * 1.75), (c * 2.05, -0.9, s * 2.05), (c * 2.1, 0.0, s * 2.1), (c * 2.25, 0.4, s * 2.25)]
                p.horn("Accent", q, [0.35, 0.5, 0.38, 0.04], 6, 0.35, (-s, 0, c))
            collar(p, "Primary", -8.4, -4.9, 1.6, 1.6, 0.4 if x else 0.75, sides=8, chamfer=0.14)
            collar(p, "Primary", -13.2, -11.2, 1.6, 1.6, 0.3, sides=8, chamfer=0.1)
    with p.placed(pipe("Carpet")):
        # A pointed shield over the three pipes, and one on the front.
        plate = [(-4.6, -9.0), (4.6, -9.0), (4.6, -6.0), (2.2, -4.2), (0, -3.2), (-2.2, -4.2), (-4.6, -6.0)]
        p.armor("Primary", top(1.95), plate, 0.8)
        p.armor("Primary", bottom(-1.95), plate, 0.8)
    # The coins: a heap in front and one behind, sunk into the plate.
    r = p.random
    for side in (1, -1):
        p.slab("Primary", top(DECK - 0.05), [(side * x, side * y) for x, y in [(-5.6, 5.4), (5.6, 5.4), (5.4, 7.0), (4.0, 8.8), (-4.0, 8.8), (-5.4, 7.0)]], 0.45, 0.2)
        p.band("Accent", top(DECK - 0.05), [(side * x, side * y) for x, y in [(-5.6, 5.4), (5.6, 5.4), (5.4, 7.0), (4.0, 8.8), (-4.0, 8.8), (-5.4, 7.0)]], 0.0, 0.5, 0.4, 0.6)
        for i in range(11):
            x, y = r.uniform(-4.2, 4.2), side * r.uniform(6.2, 7.8)
            z = DECK + 0.3 + (1 - abs(x) / 4.6) * r.uniform(0.0, 1.0)
            tip = (r.uniform(-0.7, 0.7), side * r.uniform(0.1, 1.0), 1)
            b = [(x, y, z)[k] + tip[k] * 0.32 for k in range(3)]
            p.turned("Accent", (x, y, z - 0.4), b, [(0, 0.95), (0.2, 1.05), (0.85, 1.05), (1, 0.95), (1, 0.78), (0.8, 0.74)], 16)
            p.turned("Glow", (x, y, z - 0.3), b, [(0, 0.76), (0.8, 0.76), (0.92, 0.45), (0.92, 0.1)], 16)
    # War horns at the corners. They bend up and in, so they stay inside the base while the mortar turns next to a drone.
    for x in (-1, 1):
        for y, lean in ((-6.8, -1), (6.8, 1)):
            p.turned("Primary", (x * 6.3, y * 0.97, -7.4), (x * 6.5, y, -5.6), [(0, 1.2), (0.5, 1.25), (0.9, 1.0), (1, 0.8)], 12)
            p.horn("Accent", [(x * 6.4, y, -6.0), (x * 6.8, y + lean * 0.35, -4.2), (x * 6.7, y + lean * 0.4, -2.2), (x * 5.7, y - lean * 0.2, -0.2)], [0.85, 0.7, 0.45, 0.04], 10)
    return p
