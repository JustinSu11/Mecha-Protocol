"""Ambush: the Warlord blink. The ring stands in tall grass made of blades, under a hood with two eyes in it."""

import math

from kit.blink import RING, base, wall
from kit.block import BACK, FRONT, on
from kit.kit import Part, box

GRADE = "Warlord"
GLOW = "#ffa21a"


def build():
    p = Part("WarlordBlink", (14, 14, 14), seed=1207)
    base(p, "Blink")
    # The hood over the top of the ring, pointed like a helmet. The eyes look to the front and to the back.
    arc = [math.radians(a) for a in (28, 50, 72)]
    outer = [(math.cos(a) * 5.75, RING + math.sin(a) * 5.65) for a in arc] + [(0, 6.95)]
    inner = [(math.cos(a) * 3.2, RING + math.sin(a) * 3.2) for a in arc] + [(0, RING + 2.6)]
    hood = outer + [(-x, z) for x, z in outer[-2::-1]] + [(-x, z) for x, z in inner[:-1]] + inner[::-1]
    for s in (1, -1):
        p.slab("Primary", on(FRONT, s * 1.65 - 0.35), hood, 0.7, 0.16, both=True)
        for e in (1, -1):
            eye = [(e * 0.75, 5.0), (e * 2.7, 5.35), (e * 2.0, 5.75), (e * 1.2, 5.55)]
            p.slab("Glow", on(FRONT, s * 1.95 - 0.15), eye if e > 0 else eye[::-1], 0.3, 0.04, both=True)
            brow = [(e * 0.35, 5.55), (e * 1.2, 5.8), (e * 3.1, 5.6), (e * 2.0, 6.25), (e * 0.35, 6.0)]
            p.slab("Accent", on(FRONT, s * 2.1 - 0.25), brow if e > 0 else brow[::-1], 0.5, 0.1, both=True)
            p.bolt(on(FRONT if s > 0 else BACK, 2.0), e * 4.0, 3.9, 0, 0.26)
        p.horn("Accent", [(0, s * 1.6, 6.2), (0, s * 2.5, 5.6), (0, s * 2.7, 4.4)], [0.55, 0.45, 0.06], 6, 0.6, (1, 0, 0))
    p.slab("Primary", on(FRONT, -1.5), [(-4.0, 5.1), (4.0, 5.1), (3.1, 6.1), (1.9, 6.95), (-1.9, 6.95), (-3.1, 6.1)], 3.0, 0.2, both=True)
    # The grass: blades of three lengths that lean out and bend at the tip.
    for i in range(26):
        a = math.tau * (i + 0.5) / 26
        c, s = math.cos(a), math.sin(a)
        if abs(c) < 0.35:
            high = -2.6 + 0.5 * (i % 2)
        else:
            high = (1.6, 3.4, 0.4)[i % 3]
        r = 5.0 + 0.4 * (i % 2)
        lean = 0.6 + 0.5 * p.random.random()
        root = (c * r * 0.97, s * r * 0.97, -5.6)
        middle = (c * (r + 0.5), s * (r + 0.5), (high - 5.0) / 2)
        tip = (c * min(r + lean + 0.3, 6.6) - s * 0.6, s * min(r + lean + 0.3, 6.6) + c * 0.6, high)
        p.horn("Accent" if i % 4 == 1 else "Primary", [root, middle, tip], [0.62, 0.55, 0.05], 6, 0.32, (-s, c, 0))
    # Daggers that are stuck into the foot, left and right of the ring.
    for s in (1, -1):
        at = wall(0 if s > 0 else math.pi, 5.2, -4.6)
        p.slab("Primary", at, box(-2.4, -0.9, 2.4, 0.9, 0.4), 0.8, 0.2, both=True)
        for k in (-1, 1):
            p.bolt(at, k * 1.7, 0, 0.8, 0.3)
    return p
