"""Rift Jumper: the Cataclysm blink. The casing around the stack is torn open all the way around, and the rift shows between its teeth."""

import math

from kit.blink import base, wall
from kit.block import TOP, on
from kit.kit import Part, box

GRADE = "Cataclysm"
GLOW = "#ff2fb0"


def build():
    p = Part("CataclysmBlink", (14, 14, 14), seed=1209)
    p.rays = 1200
    base(p, "Long jump")
    # The rift: a ragged band of light that climbs from the left to the right.
    count = 14
    rise = [1.1 * math.sin(math.tau * i / count + 0.5) for i in range(count + 1)]
    for i in range(count):
        a = math.tau * (i + 0.5) / count
        at = wall(a, 4.3)
        half = 1.12
        low, high = rise[i], rise[i + 1]
        p.slab("Glow", at, [(-half, low - 0.3), (half, high - 0.3), (half, high + 1.5), (-half, low + 1.5)], 0.45, 0.04)
        # The two halves of the casing, each with a tooth that points into the rift.
        tooth = p.random.uniform(-0.5, 0.5)
        sink = p.random.uniform(0.2, 0.9)
        under = [(-1.3, -4.8), (1.3, -4.8), (1.2, high - 0.6), (tooth, (low + high) / 2 + sink), (-1.2, low - 0.6)]
        over = [(-1.2, low + 2.0), (-tooth, (low + high) / 2 + 1.4 - sink * 0.6), (1.2, high + 2.0), (1.25, 5.0), (-1.25, 5.0)]
        # Six of the lower plates are gone, so the windings of the stack show.
        if i not in (0, 3, 6, 7, 10, 13):
            p.slab("Primary", wall(a, 4.75 + 0.2 * (i % 2)), under, 0.75, 0.18, both=True)
        p.slab("Primary", wall(a, 4.75 + 0.2 * ((i + 1) % 2)), over, 0.75, 0.18, both=True)
    # Claws that hold the halves together across the rift.
    for i in range(4):
        a = math.pi * (i + 0.5) / 2
        c, s = math.cos(a), math.sin(a)
        low = [(c * 5.6, s * 5.6, -4.9), (c * 6.7, s * 6.7, -2.6), (c * 6.6, s * 6.6, 0.0), (c * 5.5, s * 5.5, 1.6)]
        high = [(c * 5.2, s * 5.2, 5.2), (c * 6.5, s * 6.5, 4.6), (c * 6.5, s * 6.5, 3.0), (c * 5.6, s * 5.6, 1.9)]
        p.horn("Accent", low, [0.85, 0.75, 0.55, 0.08], 8, 0.8)
        p.horn("Accent", high, [0.75, 0.65, 0.5, 0.08], 8, 0.8)
        p.bolt(wall(a, 5.8, -4.2), 0, 0, 0.5, 0.32)
    # A broken crown on the top plate, and splinters that the rift has pushed up.
    plate = p.chipped([(math.cos(math.tau * (i + 0.5) / 12) * 5.4, math.sin(math.tau * (i + 0.5) / 12) * 5.4) for i in range(12)], 3, 0.9)
    p.slab("Primary", on(TOP, 5.0), plate, 1.1, 0.25, both=True)
    for i in range(7):
        a = math.tau * i / 7 + 0.3
        c, s = math.cos(a), math.sin(a)
        r = 3.2 + 0.5 * (i % 2)
        p.horn("Accent", [(c * r, s * r, 5.9), (c * (r + 0.4), s * (r + 0.4), 6.5), (c * (r + 1.2), s * (r + 1.2), 6.95)], [0.6, 0.42, 0.04], 6, 0.6, (-s, c, 0))
    crack = [(-2.6, -0.5), (-1.0, -0.9), (0.2, -0.2), (1.4, -0.7), (2.7, 0.2), (1.3, 0.1), (0.3, 0.6), (-1.1, -0.2)]
    p.slab("Glow", on(TOP, 6.05), crack, 0.14, 0.03)
    p.band("Accent", on(TOP, 6.0), box(-3.0, -1.3, 3.0, 1.1, 0.7), 0, 0.35, 0, 0.3)
    return p
