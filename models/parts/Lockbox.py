"""Lockbox: a bank vault cut out of its wall. A steel octagon with a round door, eight locking bolts and a five-spoke wheel."""

import math

from mathutils import Matrix, Vector

from kit.crate import back, flat, front, octagon, side
from kit.kit import Part, along, box, frame

SIZE = (12.4, 9.8, 10)
LOOK = ("#2b5f9e", "#16283f", "#c9d3da", "#a9e4ff", "#1b222b", "#9aa3ab")
# The door swings to the player's left on the crane hinge.
OPEN = ("turn", (4.75, 3.05, 0), (0, 0, 1), -104)
move = Matrix.Translation


def spin(a):
    return Matrix.Rotation(a, 4, "Z")


def body():
    p = Part("Lockbox", SIZE, seed=21)
    # The block: a dark core with a hole for the door, and thick blue armor on the eight sides.
    octagon(p, "Secondary", -4.3, 2.3, 4.35, 3.3, 2.5)
    octagon(p, "Hardware", 1.35, 2.75, 4.85, 3.55, None)
    octagon(p, "Hardware", -4.45, -3.5, 4.75, 0, 0)
    octagon(p, "Primary", 2.0, 3.0, 4.6, 3.75, None)
    for i in range(8):
        a = math.pi / 4 * i
        out = Vector((math.cos(a), 0, math.sin(a)))
        place = frame(out * 4.3 + Vector((0, -1.1, 0)), Vector((0, 1, 0)), Vector((0, 1, 0)).cross(out) * -1)
        if i == 6:
            continue
        p.armor("Primary", place, box(-2.2, -1.5, 2.2, 1.5, 0.45), 0.45, None, "Accent" if i % 2 else "Secondary", chips=1)
        if i in (1, 3):
            p.fins("Hardware", place @ move((0, 0, 0.4)) @ spin(math.pi / 2), 1.5, 0.45, 2.4, 5)
        if i in (0, 4):
            p.vent(place @ move((0, 0, 0.45)) @ spin(math.pi / 2), 1.7, 2.6, 5)
    # The light: the back of the vault, and a ring behind the rim of the door.
    p.turned("Glow", (0, -1.0, 0), (0, -0.7, 0), [(0, 3.3), (1, 3.3)], 40)
    circle = [(math.cos(math.pi / 24 * i) * 3.6, math.sin(math.pi / 24 * i) * 3.6) for i in range(48)]
    p.band("Glow", front(2.1), circle, 0, 0.28, 0, 0.5)
    # Shelves for the loot, so the open vault is deep and not a white disk.
    for z in (-1.15, 1.15):
        p.slab("Secondary", flat(0, 0.6, z), box(-3.05, -1.4, 3.05, 1.0, 0.1), 0.3, 0.08)
    p.turned("Hardware", (0, -0.75, 0), (0, -0.4, 0), [(0, 1.3), (0.6, 1.3), (1, 1.0)], 24)
    for i in range(3):
        a = math.pi / 3 * i
        p.slab("Hardware", front(-0.75) @ spin(a), box(-3.3, -0.16, 3.3, 0.16), 0.2, 0.05)
    # Bolt heads around the frame, and the strike plates that the eight bolts slide out of.
    f = front(3.0)
    for i in range(8):
        a = math.pi / 4 * i + math.pi / 8
        at = f @ spin(a) @ move((4.35, 0, 0))
        p.slab("Hardware", at, [(-0.55, -0.62), (0.5, -0.8), (0.5, 0.8), (-0.55, 0.62)], 0.42, 0.1)
        p.bolt(at, 0.1, 0, 0.42, 0.26)
    # The crane hinge on the frame.
    for z in (-1.75, 1.75):
        p.slab("Hardware", front(2.6, 4.7, z), box(-0.75, -0.62, 0.7, 0.62, 0.18), 0.6, 0.12)
        p.turned("Detail", (4.75, 3.3, z - 0.72), (4.75, 3.3, z + 0.72), [(0, 0.3), (0.1, 0.4), (0.9, 0.4), (1, 0.3)], 16)
    # Feet that cradle the octagon.
    for x in (-3.1, 3.1):
        s = 1 if x > 0 else -1
        shape = [(-1.5, 0), (1.5, 0), (1.5, 0.5), (0.9, 2.2), (0.35, 2.2), (-1.5, 0.75)]
        shape = shape if s > 0 else [(-a, b) for a, b in reversed(shape)]
        for y in (0.1, 5.4):
            p.slab("Hardware", frame((x, -3.9 + y + 1.1, -5.0), (-1, 0, 0), (0, 0, 1)), [(-a, b) for a, b in reversed(shape)], 1.1, 0.14, both=True)
    # Coolant lines over the right shoulder.
    for k in (0, 0.55):
        p.hose([(-3.9 - k * 0.3, 2.4, 2.9 + k), (-4.6, 0.9, 3.6 + k), (-4.6, -2.0, 3.6 + k), (-3.8, -3.8, 2.6 + k)], 0.2, "Hardware")
    b = back(-4.45)
    p.vent(b, 3.6, 3.0, 6)
    return p


def lid():
    p = Part("LockboxLid", SIZE, seed=22)
    # A stepped plug: each step is what makes a vault door look thick.
    steps = [(0, 2.7), (0.1, 2.85), (0.38, 2.85), (0.4, 3.2), (0.52, 3.2), (0.54, 3.42), (0.6, 3.48), (0.84, 3.48), (0.9, 3.36), (0.9, 2.95), (0.86, 2.9), (0.86, 1.0)]
    p.turned("Accent", (0, 1.7, 0), (0, 4.2, 0), steps, 48)
    f = front(3.8)
    p.turned("Secondary", (0, 3.75, 0), (0, 3.92, 0), [(0, 2.62), (0.7, 2.62), (1, 2.52)], 48)
    p.turned("Primary", (0, 3.8, 0), (0, 4.02, 0), [(0, 2.0), (0.7, 2.0), (1, 1.9)], 48)
    # Eight bolts reach over the rim into the frame.
    for i in range(8):
        at = f @ spin(math.pi / 4 * i + math.pi / 8)
        a, b = at @ Vector((1.7, 0, 0.42)), at @ Vector((3.68, 0, 0.42))
        p.turned("Detail", a, b, [(0, 0.2), (0.05, 0.27), (0.94, 0.27), (1, 0.2)], 14)
        p.slab("Hardware", at, box(2.15, -0.42, 2.85, 0.42, 0.12), 0.8, 0.1)
    for i in range(16):
        at = f @ spin(math.pi / 8 * i)
        if i % 2 == 0:
            p.bolt(at, 3.18, 0, 0.12, 0.17)
    # The wheel.
    c = Vector((0, 4.0, 0))
    p.turned("Hardware", c, c + Vector((0, 0.55, 0)), [(0, 1.75), (0.3, 1.75), (0.45, 1.55), (0.8, 1.55), (1, 1.35)], 32)
    p.turned("Accent", c + Vector((0, 0.35, 0)), c + Vector((0, 0.9, 0)), [(0, 0.95), (0.5, 0.95), (0.6, 0.85), (1, 0.75)], 24)
    p.turned("Glow", c + Vector((0, 0.8, 0)), c + Vector((0, 0.93, 0)), [(0, 0.5), (0.6, 0.5), (1, 0.4)], 6)
    for i in range(5):
        a = 2 * math.pi * i / 5 + math.pi / 2
        way = Vector((math.cos(a), 0, math.sin(a)))
        tip = c + Vector((0, 0.62, 0)) + way * 2.55
        p.horn("Accent", [c + Vector((0, 0.6, 0)) + way * 0.7, c + Vector((0, 0.72, 0)) + way * 1.6, tip], [0.3, 0.2, 0.2], 10)
        p.turned("Hardware", tip - way * 0.35, tip + way * 0.42, [(0, 0.2), (0.12, 0.33), (0.4, 0.27), (0.7, 0.36), (0.92, 0.33), (1, 0.18)], 14)
    # Two arms to the crane hinge.
    for z in (-1.75, 1.75):
        p.slab("Secondary", front(4.1, 0, z * 0.9), [(-5.2, -0.5), (-2.2, -0.42), (-1.9, 0), (-2.2, 0.42), (-5.2, 0.5), (-5.45, 0.2), (-5.45, -0.2)], 0.34, 0.1)
        p.bolt(front(4.44, 2.75, z * 0.9), 0, 0, 0, 0.26)
        p.turned("Hardware", (4.75, 3.9, z * 0.9 - 0.5), (4.75, 3.9, z * 0.9 + 0.5), [(0, 0.4), (0.12, 0.5), (0.88, 0.5), (1, 0.4)], 16)
    return p
