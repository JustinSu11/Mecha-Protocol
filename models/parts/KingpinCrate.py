"""Kingpin Crate: the boss's own fist, gold rings on every finger, closed around something hot. It opens its hand for you."""

import math

from mathutils import Matrix, Vector

from kit.crate import flat, front
from kit.kit import Part, box, frame

SIZE = (12.0, 9.6, 11.8)
LOOK = ("#474b5c", "#7a1526", "#f0b93a", "#ff3b5c", "#17171d", "#e9dfc8")
OPEN = ("turn", (0, -0.9, 3.4), (1, 0, 0), 80)
move = Matrix.Translation
# Each finger: the middle of it, how wide it is, and how far it stands out.
FINGERS = [(2.85, 1.7, 0.0), (0.95, 1.78, 0.3), (-0.95, 1.72, 0.15), (-2.78, 1.55, -0.25)]


def across(x):
    """A plane through the hand from back to front, growing to the right."""
    return frame((x, 0, 0), (0, 1, 0), (0, 0, 1))


def body():
    p = Part("KingpinCrate", SIZE, seed=61)
    # The sleeve and the shirt cuff.
    p.turned("Secondary", (0, -0.4, -5.7), (0, -0.4, -3.9), [(0, 4.1), (0.08, 4.4), (0.8, 4.2), (0.9, 4.2), (1, 3.9)], 40)
    p.turned("Accent", (0, -0.4, -5.5), (0, -0.4, -5.1), [(0, 4.4), (0.2, 4.56), (0.8, 4.54), (1, 4.36)], 40)
    p.turned("Detail", (0, -0.4, -4.0), (0, -0.4, -3.3), [(0, 3.75), (0.15, 3.85), (0.85, 3.75), (1, 3.55)], 40)
    for i in range(20):
        m = flat(0, -0.4, 0) @ Matrix.Rotation(math.pi / 10 * i, 4, "Z")
        p.slab("Accent", frame(m @ Vector((4.18, -0.05, -5.0)), m.to_3x3() @ Vector((0, 1, 0)), (0, 0, 1)), box(0, 0, 0.1, 0.95, 0.02), 0.14, 0.02)
    q = front(3.35, 0, -3.65)
    p.turned("Accent", q @ Vector((0, 0, -0.3)), q @ Vector((0, 0, 0.4)), [(0, 0.62), (0.7, 0.62), (1, 0.48)], 24)
    p.turned("Glow", q @ Vector((0, 0, 0.3)), q @ Vector((0, 0, 0.55)), [(0, 0.4), (0.5, 0.36), (1, 0.15)], 8)
    # The heel of the hand, the palm and its hot middle.
    p.turned("Hardware", (0, -0.5, -4.1), (0, -0.5, -2.3), [(0, 3.1), (0.5, 3.3), (0.55, 3.0), (0.6, 3.0), (0.75, 3.3), (1, 3.0)], 32)
    heel = [(-3.4, -2.5), (2.4, -2.5), (3.0, -2.0), (3.0, -1.35), (2.5, -1.0), (-3.4, -1.0)]
    p.slab("Primary", across(-3.8), heel, 7.6, 0.35, both=True)
    palm = [(-3.5, -1.8), (-0.9, -1.8), (-0.9, 1.9), (-1.3, 2.3), (-2.7, 2.3), (-3.5, 1.5)]
    p.slab("Primary", across(-3.75), palm, 7.5, 0.3, both=True)
    p.caged_glow((-3.2, 0.75, 1.15), (3.2, 0.75, 1.15), 1.4, 10)
    for x in (-3.45, 2.95):
        p.turned("Hardware", (x, 0.75, 1.15), (x + 0.5, 0.75, 1.15), [(0, 1.3), (0.2, 1.5), (0.8, 1.5), (1, 1.3)], 28)
        p.slab("Hardware", across(x), box(-1.2, 0.5, 0.4, 1.8, 0.2), 0.5, 0.1, both=True)
    p.slab("Glow", front(-0.95, 0, 0.5), box(-3.2, -1.3, 3.2, 1.9, 0.4), 0.35, 0.1)
    # The back of the hand: gold tendons over an armor plate.
    b = front(-3.45, 0, 0.3) @ Matrix.Rotation(math.pi, 4, "Y")
    p.armor("Primary", b, box(-3.3, -2.0, 3.3, 2.2, 0.9), 0.5, layer="Secondary")
    for x, _, _ in FINGERS:
        p.piston((x, -3.0, -0.4), (x, -2.2, 2.3), 0.36)
    # Knuckles, on the pin that the fingers turn on.
    for x in (-4.05, 3.78):
        p.slab("Hardware", across(x), [(-2.5, 1.2), (-0.95, 1.2), (-0.1, 3.0), (-0.2, 3.9), (-0.9, 4.2), (-1.6, 3.9), (-1.9, 3.0)], 0.36, 0.1, both=True)
    p.turned("Hardware", (-3.9, -0.9, 3.4), (3.95, -0.9, 3.4), [(0, 0.5), (0.02, 0.62), (0.98, 0.62), (1, 0.5)], 24)
    # The thumb folds across the front, under the fingers.
    p.turned("Hardware", (3.3, -0.6, -1.75), (4.7, -0.6, -1.75), [(0, 1.0), (0.8, 1.0), (1, 0.8)], 28)
    p.bones("Primary", [(4.3, -0.7, -1.75), (4.35, 2.2, -1.75), (2.9, 4.0, -1.75), (0.2, 4.35, -1.85)], [1.05, 1.05, 0.98, 0.72], "Hardware", 0.92)
    t, way = Vector((2.15, 4.1, -1.77)), Vector((-1.0, 0.12, -0.03)).normalized()
    p.turned("Accent", t - way * 0.34, t + way * 0.34, [(0, 1.02), (0.15, 1.2), (0.85, 1.2), (1, 1.02)], 24)
    return p


def lid():
    p = Part("KingpinCrateLid", SIZE, seed=62)
    for i, (x, w, out) in enumerate(FINGERS):
        m = across(x - w / 2)
        thin = across(x - w / 2 + 0.16)
        o = out
        # Three links, each a thick plate over a dark bone, with a pin between them.
        p.slab("Hardware", thin, [(-1.2, 2.8), (2.9 + o, 2.85), (3.3 + o, 0.2), (3.75 + o, 0.2), (3.75 + o, 3.5), (3.0 + o, 3.95), (-1.2, 4.0)], w - 0.32, 0.12, both=True)
        p.slab("Primary", m, [(-0.35, 3.0), (2.0 + o, 3.0), (2.25 + o, 3.3), (2.15 + o, 4.15), (1.7 + o, 4.5), (0.0, 4.5), (-0.45, 4.1)], w, 0.2, both=True)
        p.slab("Primary", m, [(3.0 + o, 0.75), (3.75 + o, 0.65), (4.2 + o, 1.0), (4.25 + o, 2.4), (3.9 + o, 2.75), (3.05 + o, 2.7)], w, 0.2, both=True)
        p.slab("Primary", m, [(2.5 + o, -0.75), (3.35 + o, -0.8), (3.95 + o, -0.3), (3.95 + o, 0.3), (3.6 + o, 0.5), (2.6 + o, 0.35), (2.3 + o, -0.1)], w, 0.2, both=True)
        # Gold caps on the knuckles.
        p.slab("Accent", across(x - w / 2 - 0.05), [(-1.55, 3.5), (-0.55, 3.3), (-0.3, 4.2), (-0.55, 4.75), (-1.2, 4.7), (-1.65, 4.2)], w + 0.1, 0.2, both=True)
        p.slab("Accent", across(x - w / 2 + 0.05), [(2.35 + o, 3.35), (3.1 + o, 2.95), (4.25 + o, 2.95), (4.35 + o, 3.5), (3.7 + o, 4.35), (2.6 + o, 4.6), (2.3 + o, 4.2)], w - 0.1, 0.24, both=True)
        # A ring on every finger, each with its own stone.
        r = front(4.22 + o, x, 1.55)
        p.slab("Accent", flat(x, 0, 1.2), box(-w / 2 - 0.09, 2.85 + o, w / 2 + 0.09, 4.42 + o, 0.3), 0.7, 0.14, both=True)
        k = w / 2 - 0.22
        stones = [
            [(-k, -0.35), (0, -0.75), (k, -0.35), (k, 0.35), (0, 0.75), (-k, 0.35)],
            [(-k - 0.1, 0), (0, -0.95), (k + 0.1, 0), (0, 0.95)],
            box(-k, -0.6, k, 0.6, 0.2),
            box(-k, -0.45, k, 0.45, 0.35),
        ]
        p.slab("Accent", r, stones[i], 0.42, 0.1)
        p.slab("Glow", r, [(a * 0.68, b * 0.68) for a, b in stones[i]], 0.62, 0.14)
    return p
