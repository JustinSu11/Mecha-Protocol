"""Quickstep: the Military blink. A stopwatch under the small ring, arrows on the cooling fins and the spikes of a running shoe at its feet."""

import math

from mathutils import Matrix, Vector

from kit.blink import SMALL, base, wall
from kit.block import FRONT, TOP, on
from kit.kit import Part, box

GRADE = "Military"
TURN = Matrix.Rotation(math.pi, 4, "Z")
ORIGIN = Vector((0, 0, 0))


def build():
    p = Part("MilitaryBlink", (14, 14, 14), seed=1205)
    p.rays = 1200
    base(p, "Quick charge")
    for back in (False, True):
        side = TURN if back else Matrix.Identity(4)
        with p.placed(side):
            # Guards in front of the fins, with three arrows that point up and out.
            for s in (1, -1):
                guard = [(2.9, -4.9), (6.2, -4.9), (6.8, -4.2), (6.8, -2.6), (4.6, -1.0), (2.9, -1.6)]
                p.slab("Primary", on(FRONT, 4.2), [(s * x, z) for x, z in (guard if s > 0 else guard[::-1])], 0.9, 0.2, both=True)
                for k in range(3):
                    z = 0.0 + k * 1.75
                    arrow = [(3.0, z), (4.85, z + 1.2), (6.7, z), (6.7, z + 0.85), (4.85, z + 2.05), (3.0, z + 0.85)]
                    p.slab("Accent" if k % 2 else "Primary", on(FRONT, 4.0), [(s * x, y) for x, y in (arrow if s > 0 else arrow[::-1])], 0.75, 0.14, both=True)
                for x, z in ((3.6, -4.2), (6.1, -4.2), (3.6, -2.4), (5.9, -2.9)):
                    p.bolt(on(FRONT, 5.1), s * x, z, 0, 0.26)
            # The stopwatch.
            watch = on(FRONT, 1.6, 0, 0, -3.5)
            p.turned("Primary", watch @ ORIGIN, watch @ Matrix.Translation((0, 0, 1.6)) @ ORIGIN, [(0, 1.7), (0.15, 1.9), (0.75, 1.9), (0.9, 1.7), (0.9, 1.4), (0.7, 1.4), (0.7, 0.2)], 28)
            p.slab("Glow", watch @ Matrix.Rotation(-0.6, 4, "Z"), [(-0.1, -0.35), (0.1, -0.35), (0.07, 1.2), (-0.07, 1.2)], 1.3, 0.03)
            for i in range(12):
                tick = watch @ Matrix.Rotation(math.tau * i / 12, 4, "Z")
                p.slab("Accent", tick, box(-0.07, 1.0 if i % 3 else 0.85, 0.07, 1.32), 1.22, 0.02)
    # A plate over the ring, with a handle.
    p.slab("Primary", on(FRONT, -1.7), [(-2.7, 4.2), (2.7, 4.2), (2.7, 5.0), (1.9, 5.8), (-1.9, 5.8), (-2.7, 5.0)], 3.4, 0.25, both=True)
    p.horn("Accent", [(-1.3, 0, 5.6), (-1.1, 0, 6.45), (1.1, 0, 6.45), (1.3, 0, 5.6)], [0.3], 10)
    for s in (1, -1):
        # A hose from the fins over the ring, and the side plate with spikes below.
        p.hose([(s * 4.0, -2.5, 4.2), (s * 2.9, -2.6, 5.6), (s * 1.6, -1.6, 5.4)], 0.24, "Detail", 10)
        at = wall(0 if s > 0 else math.pi, 5.9, -3.2)
        p.slab("Primary", at, box(-3.2, -1.9, 3.2, 0.9, 0.5), 0.75, 0.2, both=True)
        p.vent(at @ Matrix.Translation((0, -0.4, 0.75)), 3.6, 1.2, 4, "Detail")
        for k in range(4):
            y = -2.7 + k * 1.8
            p.turned("Accent", (s * 5.7, y, -4.8), (s * 5.7, y, -6.9), [(0, 0.55), (0.35, 0.55), (0.4, 0.4), (1, 0.08)], 8)
    p.turned("Accent", (0, 0, SMALL + 2.9), (0, 0, 4.4), [(0, 0.7), (1, 0.9)], 12)
    p.slab("Primary", on(TOP, -5.0), box(-2.6, -4.6, 2.6, 4.6, 0.6), 0.6, 0.15)
    return p
