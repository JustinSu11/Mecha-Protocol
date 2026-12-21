"""Lockbox: a submarine inspection hatch. A blue enamel case with clipped corners and a big pale wheel on its door."""

import math

from mathutils import Matrix

from kit.block import LEFT, RIGHT, on
from kit.crate import back, feet, front
from kit.kit import Part, box

SIZE = (11, 8, 10)
LOOK = ("#3379bc", "#152e51", "#abd9f3", "#ffffff")
# The door swings out around a hinge on the crate's right.
OPEN = ("turn", (5.0, 2.8, 0), (0, 0, 1), -105)


def body():
    p = Part("Lockbox", SIZE, seed=821)
    feet(p, 9.0, 6.0, -5.0, 0.4)
    p.slab("Primary", front(-3.6, 0, 0.2), box(-5.5, -4.8, 5.5, 4.8, 1.9), 6.4, 0.35, both=True)
    # Clamp pads on both sides, and a frame of dark steel around the door.
    for side in (LEFT, RIGHT):
        p.slab("Accent", on(side, 5.0, 0, 0, 0.2), box(-2.2, -2.6, 2.2, 2.6, 0.4), 0.3, 0.1)
        p.ring_of_bolts(on(side, 5.3, 0, 0, 0.2), 2.4, 4, 0, 0.18, math.pi / 4)
    p.band("Secondary", front(2.75, 0, 0.2), box(-5.5, -4.8, 5.5, 4.8, 1.9), 0.05, 0.45, 0, 0.12)
    p.slab("Glow", front(2.7, 0, 0.2), box(-4.4, -3.8, 4.4, 3.8, 1.4), 0.12, 0.05)
    # Corner bolts on the back, and the hinge.
    for x in (-3.9, 3.9):
        for z in (-3.2, 3.6):
            p.bolt(back(-3.6, x, z), 0, 0, 0, 0.26)
    for z in (-2.6, 2.6):
        p.turned("Hardware", (5.0, 2.8, z - 0.9), (5.0, 2.8, z + 0.9), [(0, 0.3), (0.1, 0.4), (0.9, 0.4), (1, 0.3)], 12)
    return p


def lid():
    p = Part("LockboxLid", SIZE, seed=822)
    p.slab("Primary", front(2.8, 0, 0.2), box(-4.9, -4.3, 4.9, 4.3, 1.6), 0.5, 0.18, both=True)
    p.turned("Secondary", (0, 3.25, 0.2), (0, 3.55, 0.2), [(0, 4.1), (0.6, 4.1), (1, 3.95)], 32)
    # The wheel: a pale rim, four spokes and a recessed blue hub.
    p.turned("Accent", (0, 3.5, 0.2), (0, 3.85, 0.2), [(0, 3.55), (0.3, 3.7), (0.7, 3.7), (1, 3.5)], 36)
    p.turned("Secondary", (0, 3.8, 0.2), (0, 3.9, 0.2), [(0, 2.95), (1, 2.85)], 36)
    for turn in range(4):
        m = front(3.88, 0, 0.2) @ Matrix.Rotation(turn * math.pi / 2, 4, "Z")
        p.slab("Accent", m, box(-0.32, 0.8, 0.32, 3.0, 0.1), 0.08, 0.03)
    p.turned("Accent", (0, 3.85, 0.2), (0, 3.95, 0.2), [(0, 1.15), (1, 1.0)], 8)
    p.turned("Primary", (0, 3.92, 0.2), (0, 3.97, 0.2), [(0, 0.85), (1, 0.75)], 8)
    p.turned("Glow", (0, 3.95, 0.2), (0, 3.99, 0.2), [(0, 0.42), (1, 0.36)], 8)
    return p
