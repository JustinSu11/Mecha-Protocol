"""Jammer: the Military EMP. A field radio set with whip antennas around the dish, dials on the front and a drum of cable on the back."""

import math

from mathutils import Matrix, Vector

from kit.block import BACK, FRONT, TOP, on
from kit.blink import wall
from kit.dish import leaf, rib
from kit.emp import base
from kit.kit import Part, box

GRADE = "Military"


def bowl(r):
    return 1.75 + max(r - 2.6, 0) ** 2 * 0.135


def build():
    p = Part("MilitaryEmp", (14, 14, 14), seed=1305)
    base(p, "Wide pulse")
    # Twelve plates in the dish, with every third one in the other color, and ribs in the gaps.
    for i in range(12):
        a = math.tau * i / 12
        leaf(p, "Accent" if i % 3 == 0 else "Primary", on(TOP, 0), 2.1, 6.45, a + 0.05, a + math.tau / 12 - 0.05, bowl, 0.3)
        if i % 3 == 0:
            rib(p, "Accent", on(TOP, 0), a, 1.6, 6.6, bowl, 0.3, 0.3, 0.4)
    # Four whip antennas on the foot, on springs.
    for k in range(4):
        a = math.pi * (k + 0.5) / 2
        c, s = math.cos(a), math.sin(a)
        at = on(TOP, -5.2) @ Matrix.Rotation(a, 4, "Z")
        p.slab("Primary", at, box(4.2, -1.1, 7.4, 1.1, 0.5), 1.3, 0.25, both=True)
        p.bolt(at, 5.0, 0.7, 1.3, 0.22)
        p.bolt(at, 5.0, -0.7, 1.3, 0.22)
        root = 6.6
        steps = [(0, 0.5), (0.04, 0.5)]
        for j in range(5):
            steps += [(0.06 + j * 0.03, 0.28), (0.075 + j * 0.03, 0.42)]
        steps += [(0.22, 0.2), (0.6, 0.15), (0.61, 0.24), (0.63, 0.24), (0.64, 0.12), (0.96, 0.08), (0.97, 0.2), (1, 0.12)]
        high = 6.9 if k % 2 else 5.6
        p.turned("Accent", (c * root, s * root, -4.1), (c * root, s * root, high), steps, 10)
    # The radio on the front: dials, a speaker, switches and a lamp behind bars.
    box_front = on(FRONT, 2.6, 0, 0, -2.4)
    p.slab("Primary", box_front, box(-2.9, -2.5, 2.9, 2.2, 0.5), 2.9, 0.3, both=True)
    face = box_front @ Matrix.Translation((0, 0, 2.9))
    p.band("Accent", face, box(-2.5, -2.1, 2.5, 1.8, 0.3), 0, 0.25, 0, 0.2)
    for x in (-1.5, 0.0):
        dial = face @ Matrix.Translation((x, 0.75, 0))
        p.band("Accent", dial, [(math.cos(math.tau * i / 20) * 0.62, math.sin(math.tau * i / 20) * 0.62) for i in range(20)], 0, 0.14, 0, 0.3)
        p.slab("Glow", dial @ Matrix.Rotation(0.6 - x * 0.5, 4, "Z"), box(-0.05, -0.3, 0.05, 0.46), 0.16, 0.02)
    p.vent(face @ Matrix.Translation((-0.8, -0.95, 0)), 2.4, 1.2, 4, "Detail")
    for k in range(3):
        p.turned("Accent", face @ Vector((1.6, 1.1 - k, 0)), face @ Vector((1.6, 1.1 - k, 0.5)), [(0, 0.42), (0.6, 0.36), (1, 0.28)], 8)
    # The drum of cable on the back.
    drum = on(BACK, 4.0, 0, 0, -2.4)
    for s in (1, -1):
        p.slab("Primary", on(BACK, 2.6, 0, s * 2.1, -2.4), box(-0.3, -2.4, 0.3, 1.6, 0.2), 3.3, 0.15, both=True)
    p.turned("Detail", drum @ Vector((-1.8, 0, 0)), drum @ Vector((1.8, 0, 0)), [(x, 1.55 - 0.12 * (i % 2)) for i, x in enumerate([j / 16 for j in range(17)])], 20)
    for s in (1, -1):
        p.turned("Accent", drum @ Vector((s * 1.75, 0, 0)), drum @ Vector((s * 2.55, 0, 0)), [(0, 1.8), (0.1, 1.85), (0.2, 1.85), (0.25, 0.8), (0.9, 0.8), (1, 0.6)], 20)
        p.hose([tuple(drum @ Vector((s * 1.2, 1.3, 0.4))), tuple(drum @ Vector((s * 2.0, 2.6, 0.2))), tuple(drum @ Vector((s * 2.0, 3.7, -1.0)))], 0.2, "Detail", 8)
    for a in (0, math.pi):
        at = wall(a, 2.4, -2.2)
        p.slab("Primary", at, box(-1.7, -2.4, 1.7, 1.9, 0.5), 1.4, 0.25, both=True)
        p.fins("Accent", at @ Matrix.Translation((0, -0.2, 1.4)), 2.6, 0.55, 2.8, 6)
    return p
