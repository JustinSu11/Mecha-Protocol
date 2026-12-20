"""Vulture's Bane: the Warlord flak gun. A ring of talons around two fat barrels, and feathers of armor along the
sides."""

import math

from kit.flak import at, base, roof
from kit.kit import Part, box
from kit.weapon import cross, front, right, top, tube

GRADE = "Warlord"
GLOW = "#8fbf3f"


def build():
    p = Part("WarlordFlak", (12, 30, 14), seed=541)
    shield = [(-5.2, -3.4), (-2.4, -5.3), (2.4, -5.3), (5.2, -3.4), (5.2, 3.4), (2.4, 5.3), (-2.4, 5.3), (-5.2, 3.4)]
    base(p, "Airburst", shield, shield, (0, 0))
    # The ring holds both barrels. Ten talons hook forward and in, each with a green tip.
    def oval(a, w, h):
        return math.cos(a) * w, math.sin(a) * h
    rim = [oval(math.pi * i / 16, 5.5, 3.9) for i in range(32)]
    sleeve = [(5.0, 5.0, 3.4), (5.3, 5.5, 3.9), (8.0, 5.5, 3.9), (8.4, 5.2, 3.6), (8.4, 4.75, 3.0), (5.0, 4.75, 3.0)]
    tube(p, "Primary", sleeve, sides=32, caps=False)
    p.slab("Primary", cross(8.0), box(-1.05, -3.3, 1.05, 3.3, 0.3), 2.4, 0.2, both=True)
    for s in (1, -1):
        p.slab("Primary", cross(7.8, s * 4.5), box(-0.5, -1.0, 0.5, 1.0, 0.2), 2.0, 0.12, both=True)
    p.band("Accent", front(8.35), rim, 0.22, 0.6, 0, 0.25)
    for i in range(10):
        a = math.pi * 2 * (i + 0.5) / 10
        pts = [(*oval(a, 4.9, 3.5), 7.6), (*oval(a, 5.5, 4.7), 9.4), (*oval(a, 5.6, 5.2), 11.6), (*oval(a, 5.3, 4.5), 13.4)]
        c, s = math.cos(a), math.sin(a)
        p.horn("Accent", [(x, y, z) for x, z, y in pts], [0.75, 0.72, 0.5, 0.3], 8, 0.8, (-s, 0, c))
        x, z = oval(a, 5.36, 4.64)
        tx, tz = oval(a, 4.9, 3.6)
        p.horn("Glow", [(x, 13.1, z), ((x + tx) / 2 + c * 0.15, 14.1, (z + tz) / 2 + s * 0.15), (tx, 14.9, tz)], [0.38, 0.3, 0.04], 8)
    # Feathers of armor, in two rows over the rounds.
    for s in (1, -1):
        for row, (z, long) in enumerate(((3.1, 5.6), (-3.2, 4.8))):
            for i in range(4):
                y = -5.8 - i * 1.5
                lift = 0.28 * i
                feather = [(y, z - 0.75), (y, z + 0.75), (y - long * 0.6, z + 0.65), (y - long * 0.82 + 0.4, z), (y - long * 0.6, z - 0.65)]
                if min(a for a, _ in feather) > -14.8:
                    p.slab("Primary", right(s * (3.5 + lift) - 0.2), feather, 0.4, 0.1, both=True)
        p.slab("Accent", right(s * 3.4 - 0.5), box(-6.6, -4.0, -5.6, 4.0, 0.4), 1.0, 0.16, both=True)
    # The vulture's neck and beak on the roof, looking at the sky.
    p.armor("Primary", top(4.0), [(-3.0, -11.4), (3.0, -11.4), (3.0, -2.0), (1.4, 1.4), (-1.4, 1.4), (-3.0, -2.0)], 0.9, layer="Primary")
    p.horn("Primary", [(0, -7.2, 4.6), (0, -5.0, 5.7), (0, -2.6, 5.9), (0, -0.6, 5.7)], [1.5, 1.15, 0.95, 0.9], 8, 0.85)
    p.horn("Accent", [(0, -0.9, 5.8), (0, 0.8, 5.95), (0, 2.3, 5.6), (0, 2.7, 4.5)], [0.85, 0.7, 0.45, 0.04], 8, 0.8)
    for x in (-1, 1):
        p.turned("Accent", (x * 0.7, -1.4, 6.1), (x * 1.05, -1.3, 6.25), [(0, 0.35), (0.6, 0.35), (1, 0.2)], 12)
        for i in range(3):
            p.horn("Accent", [(x * 1.2, -6.8 + i * 1.4, 5.0), (x * 2.2, -7.6 + i * 1.4, 5.6), (x * 2.9, -8.9 + i * 1.4, 5.5)], [0.45, 0.38, 0.04], 6, 0.4)
    p.slab("Primary", cross(-11.9), box(-3.2, -3.4, 3.2, 3.4, 1.4), 1.2, 0.32, both=True)
    return p
