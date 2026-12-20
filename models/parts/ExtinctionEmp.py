"""Dead Air: the Extinction EMP. A dish full of gray static, held by claws of bone, with the rabbit ears of an old screen."""

import math

from mathutils import Matrix

from kit.block import TOP, on
from kit.blink import wall
from kit.dish import leaf
from kit.emp import base
from kit.kit import Part, box

GRADE = "Extinction"
GLOW = "#5c6066"


def bowl(r):
    return 1.7 + max(r - 2.6, 0) ** 2 * 0.13


def build():
    p = Part("ExtinctionEmp", (14, 14, 14), seed=1310)
    base(p, "Wide pulse")
    # The screen in the dish, and the static on it: flakes in rows, some bright, some burnt out.
    for i in range(16):
        leaf(p, "Primary", on(TOP, 0), 2.0, 6.3, math.tau * i / 16, math.tau * (i + 1) / 16, bowl, 0.3, 5, 2)
    for ring in range(7):
        r = 2.2 + ring * 0.55
        count = int(r * 5.2)
        for i in range(count):
            roll = p.random.random()
            if roll < 0.28:
                continue
            a = math.tau * (i + p.random.uniform(0, 0.4)) / count
            wide = p.random.uniform(0.18, 0.5)
            at = on(TOP, bowl(r) - 0.08) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((r, 0, 0)) @ Matrix.Rotation(-math.atan(0.26 * max(r - 2.6, 0)), 4, "Y")
            p.slab("Accent" if roll > 0.86 else "Glow", at, box(-0.19, -wide, 0.19, wide), p.random.uniform(0.14, 0.3), 0.02)
    # Claws of bone that come out of the neck and close over the rim.
    for i in range(6):
        a = math.tau * (i + 0.25) / 6
        c, s = math.cos(a), math.sin(a)
        path = [(c * 2.0, s * 2.0, -3.6), (c * 4.6, s * 4.6, -2.6), (c * 5.9, s * 5.9, 0.2), (c * 6.3, s * 6.3, 3.0), (c * 5.5, s * 5.7, 4.3), (c * 4.7, s * 4.7, 4.0)]
        p.horn("Accent", path, [0.75, 0.65, 0.55, 0.5, 0.36, 0.05], 8, 0.85)
        for q in (1, 2, 3):
            p.ball("Accent", path[q], (0.8, 0.72, 0.62)[q - 1], 10)
    # The rabbit ears on the emitter.
    for s in (1, -1):
        p.turned("Accent", (s * 0.3, 0, 5.0), (s * 3.6, -0.6, 6.75), [(0, 0.3), (0.1, 0.16), (0.5, 0.14), (0.51, 0.2), (0.53, 0.2), (0.54, 0.1), (0.94, 0.08), (0.95, 0.18), (1, 0.12)], 8)
    # A broken cabinet around the neck, with a dead dial on each side and cloth that hangs from it.
    for k in range(4):
        at = wall(k * math.pi / 2, 2.7, -2.9)
        p.slab("Primary", at, p.chipped(box(-2.6, -1.8, 2.6, 1.7, 0.5), 2, 0.6), 1.1, 0.25, both=True)
        p.band("Accent", at, [(math.cos(math.tau * i / 20) * 0.95, math.sin(math.tau * i / 20) * 0.95) for i in range(20)], 0, 0.25, 1.05, 0.25)
        p.slab("Accent", at @ Matrix.Rotation(0.7 + k, 4, "Z"), box(-0.14, -0.7, 0.14, 0.7, 0.05), 1.45, 0.06)
        for x in (-2.1, 2.1):
            p.bolt(at, x, 1.0, 1.1, 0.22)
            p.bolt(at, x, -1.1, 1.1, 0.22)
    for i in range(8):
        a = math.tau * (i + 0.5) / 8
        c, s = math.cos(a), math.sin(a)
        long = p.random.uniform(0.8, 1.9)
        p.horn("Primary", [(c * 4.3, s * 4.3, 1.6), (c * 4.9, s * 4.9, 0.0), (c * 4.7, s * 4.7, -long)], [0.7, 0.6, 0.12], 6, 0.2, (-s, c, 0))
    return p
