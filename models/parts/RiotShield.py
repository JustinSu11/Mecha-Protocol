"""Riot Screen: the Riot shield. Five riot shields stand shoulder to shoulder with a checkered band across, and light comes out of the slots."""

import math

from mathutils import Matrix, Vector

from kit.armor import at, rod
from kit.blend import scars
from kit.block import FRONT, on
from kit.dish import base
from kit.kit import Part, box

GRADE = "Riot"
GLOW = "#6fd0ff"
#         squad navy, black rubber, checker white, dark steel, scratched edge
COLORS = ("#32445f", "#3b4046", "#dfe2e0", "#17191c", "#9aa6b0")


def stand(i):
    """Where shield i of -2 to 2 stands: on an arc, turned outward, and every second one a step forward."""
    a = i * 0.36
    v = Vector((math.sin(a) * 7.2, 0, math.cos(a) * 7.2 - 3.4 + (0.5 if i % 2 == 0 else 0)))
    return FRONT @ Matrix.Translation(v) @ Matrix.Rotation(a, 4, "Y")


def build():
    p = Part("RiotShield", (14, 14, 14), seed=94)
    base(p)
    p.shared = set()
    with p.group("Black frame behind the wall"):
        p.turned("Hardware", (0, 0, -3.0), (0, 0, 0.4), [(0, 2.6), (0.5, 2.6), (0.6, 2.0), (1, 2.0)], 20)
        for y in (-0.7, 3.6):
            path = [at(*(Vector((math.sin(a) * 6.9, y, math.cos(a) * 6.9 - 3.7)))) for a in (-0.8 + 1.6 * k / 8 for k in range(9))]
            p.bent("Hardware", path, [1.0] * 9, 0.7, (0, 0, 1), 0.12)
        p.slab("Hardware", on(FRONT, 0.0), box(-0.8, -1.6, 0.8, 4.2, 0.2), 3.0, 0.2, both=True)
        for s in (1, -1):
            p.horn("Hardware", [at(s * 1.2, -0.6, 0.0), at(s * 3.0, 0.8, 0.4), at(s * 4.4, 3.4, 0.7)], [0.6, 0.45, 0.4], 8)
    with p.group("Five shields, half over each other"):
        for i in range(-2, 3):
            m = stand(i)
            low = -3.0 if i % 2 == 0 else -2.7
            top = 6.8 if i == 0 else 6.4 - 0.45 * (abs(i) - 1)
            sheet = [(-1.55, low + 0.7), (-1.0, low), (1.0, low), (1.55, low + 0.7), (1.55, top - 0.8), (0.95, top), (-0.95, top), (-1.55, top - 0.8)]
            p.slab("Primary", m, sheet, 0.6, 0.22, both=True)
            p.band("Secondary", m, sheet, 0, 0.3, 0.45, 0.3)
            scars(p, m @ Matrix.Translation((0, -0.9, 0.6)), 0.9, 0.8, 4, "Detail")
    with p.group("Five slots of light"):
        for i in range(-2, 3):
            m = stand(i)
            p.band("Accent", m, box(-1.15, 3.3, 1.15, 4.7, 0.3), 0, 0.28, 0.4, 0.4)
            p.slab("Glow", m @ Matrix.Translation((0, 0, 0.45)), box(-0.9, 3.55, 0.9, 4.45, 0.15), 0.25, 0.05)
    with p.group("Checkered band"):
        for i in range(-2, 3):
            m = stand(i) @ Matrix.Translation((0, 1.4, 0.45))
            for k in range(4):
                for r in range(2):
                    if (k + r) % 2 == 0:
                        x = -1.2 + k * 0.6
                        p.slab("Accent", m, box(x, r * 0.55, x + 0.6, r * 0.55 + 0.55), 0.26, 0.03)
    with p.group("Baton in its clip"):
        m = stand(1)
        a, b = m @ Vector((-0.9, -1.7, 1.0)), m @ Vector((1.0, 0.5, 1.0))
        p.turned("Hardware", a, b, [(0, 0.2), (0.04, 0.3), (0.3, 0.3), (0.32, 0.24), (0.96, 0.24), (1, 0.12)], 12)
        p.slab("Accent", m @ Matrix.Translation((0.05, -0.6, 0.4)), box(-0.5, -0.4, 0.5, 0.4, 0.1), 0.6, 0.12)
    with p.group("Handles and straps on the back"):
        for i in (-1, 1):
            m = stand(i) @ Matrix.Translation((0, 0, -0.1))
            p.horn("Accent", [m @ Vector((0, 1.2, 0.1)), m @ Vector((0, 1.5, -0.9)), m @ Vector((0, 3.0, -0.9)), m @ Vector((0, 3.3, 0.1))], [0.24], 8)
    with p.group("Emitter with the light strip"):
        p.turned("Secondary", (0, -1.4, 0.2), (0, -1.4, 4.2), [(0, 1.6), (0.1, 1.8), (0.35, 1.8), (0.36, 1.45), (0.6, 1.45), (0.61, 1.8), (0.85, 1.8), (1, 1.3)], 20)
        p.turned("Glow", (0, -1.4, 1.6), (0, -1.4, 2.65), [(0, 1.4), (0.1, 1.62), (0.9, 1.62), (1, 1.4)], 20)
        rod(p, "Hardware", (0, 4.0, -1.4), (0, 5.0, -1.4), 0.5)
    return p
