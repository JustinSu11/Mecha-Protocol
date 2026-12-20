"""Riot Screen: the Riot shield. A curved wall of riot shields as wide as its block, with barred windows and an emitter in the middle."""

import math

from mathutils import Matrix, Vector

from kit.dish import base
from kit.kit import Part, box, frame

GRADE = "Riot"


def build():
    p = Part("RiotShield", (14, 14, 14), seed=904)
    base(p)
    # Five panels on an arc. The odd ones stand behind their neighbors.
    for i in range(5):
        a = (i - 2) * 0.31
        out = 9.0 if i % 2 == 0 else 8.4
        x, y = math.sin(a) * out, math.cos(a) * out - 5.2
        at = frame((x, y, 1.7), (-math.cos(a), math.sin(a), 0), (0, 0, 1))
        high = 5.2 if i % 2 == 0 else 4.7
        panel = box(-1.5, -high, 1.5, high, 0.8)
        p.slab("Primary", at @ Matrix.Translation((0, 0, -0.5)), panel, 0.6, 0.2, both=True)
        p.armor("Primary", at, panel, 0.7, chips=i % 2)
        # A window with bars, and stripes below it.
        if i != 2:
            window = at @ Matrix.Translation((0, 2.6, 0.65))
            p.band("Accent", window, box(-0.85, -0.95, 0.85, 0.95, 0.25), 0, 0.3, 0, 0.3)
            for k in (-0.3, 0.3):
                p.slab("Accent", window, box(k - 0.1, -0.8, k + 0.1, 0.8, 0.03), 0.22, 0.04)
            for k in range(3):
                z = -3.4 + k * 1.5
                stripe = [(-0.8, z - 0.55), (0.8, z + 0.1), (0.8, z + 0.75), (-0.8, z + 0.1)]
                p.slab("Accent", at @ Matrix.Translation((0, 0, 0.6)), stripe, 0.28, 0.07)
        # Two arms from the base to the back of each panel.
        inner = Vector((math.sin(a) * 1.8, math.cos(a) * 1.4 - 0.4, -2.6))
        for z in (-1.6, 2.6):
            p.turned("Accent", inner, at @ Vector((0, z - 0.4, -0.3)), [(0, 0.55), (0.85, 0.45), (0.88, 0.75), (1, 0.75)], 12)
    # The emitter in the middle: a boss with a light behind bars.
    mid = frame((0, 4.4, 1.7), (-1, 0, 0), (0, 0, 1))
    v = lambda z: mid @ Vector((0, 0, z))
    p.turned("Primary", v(-0.2), v(1.3), [(0, 2.5), (0.35, 2.5), (0.5, 2.15), (0.75, 2.15), (1, 1.8)], 28)
    p.turned("Glow", v(1.2), v(1.75), [(0, 1.55), (0.6, 1.5), (1, 1.1)], 24)
    p.turned("Accent", v(1.2), v(2.1), [(0, 1.95), (0.7, 1.95), (1, 1.75), (1, 1.5), (0.1, 1.5)], 28)
    for i in range(4):
        bar = mid @ Matrix.Rotation(math.pi * i / 4, 4, "Z") @ Matrix.Translation((0, 0, 1.75))
        p.slab("Accent", bar, box(-1.65, -0.17, 1.65, 0.17, 0.04), 0.35, 0.06)
    # The generator behind the screen.
    p.turned("Primary", (0, -0.6, -2.9), (0, -0.6, 4.4), [(0, 2.6), (0.12, 2.6), (0.2, 1.9), (0.8, 1.9), (0.86, 2.3), (0.95, 2.3), (1, 1.9)], 24)
    for k in range(5):
        z = -1.0 + k * 0.85
        p.turned("Accent", (0, -0.6, z), (0, -0.6, z + 0.4), [(0, 1.8), (0.25, 2.3), (0.75, 2.3), (1, 1.8)], 24)
    p.turned("Accent", (0, -0.6, 4.2), (0, -0.6, 5.6), [(0, 1.3), (0.3, 1.3), (0.45, 0.8), (0.8, 0.8), (1, 0.4)], 16)
    for s in (1, -1):
        foot = [(-5.4, -2.8), (-0.6, -2.8), (-0.6, 2.2), (-2.4, 2.2), (-5.4, -0.6)]
        p.slab("Primary", frame((s * 2.5 - 0.7, 0, 0), (0, 1, 0), (0, 0, 1)), foot, 1.4, 0.3, both=True)
        p.hose([(s * 2.5, -3.6, 0.6), (s * 2.4, -3.8, 2.4), (s * 1.6, -2.6, 3.8)], 0.3)
    return p
