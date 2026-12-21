"""Kingpin Crate: the boss's own strongbox, black and oxblood with gold on every edge. The boss's hand holds it shut, a gold
ring on every finger, and lifts with the lid."""

import math

from mathutils import Matrix, Vector

from kit.crate import cap, eight, flat, front, guards, pins, side, tub
from kit.kit import Part, box, frame

SIZE = (12.4, 11.0, 10.4)
LOOK = ("#474b5c", "#7a1526", "#f0b93a", "#ff3b5c", "#17171d", "#e9dfc8")
OPEN = ("turn", (0, -4.05, 1.0), (1, 0, 0), 68)
X, Y = 5.2, 3.9
move = Matrix.Translation
# Each finger: its middle, its width, and how far down the front it reaches.
FINGERS = [(2.1, 1.28, 0.3), (0.72, 1.32, 0.0), (-0.66, 1.3, 0.1), (-1.98, 1.18, 0.5)]


def across(x):
    """A plane through the crate from back to front, growing to the right."""
    return frame((x, 0, 0), (0, 1, 0), (0, 0, 1))


def body():
    p = Part("KingpinCrate", SIZE, seed=61)
    tub(p, "Primary", [(-4.3, eight(X, Y, 0.65)), (1.0, eight(X, Y, 0.65))], 0.85, -0.5)
    p.slab("Glow", flat(0, 0, -0.55), eight(X - 1.1, Y - 1.1, 0.5), 1.0, 0.2)
    guards(p, "Accent", X, Y, -4.3, 0.75, 1.3, 0.34)
    p.band("Hardware", flat(), eight(X, Y, 0.65), -0.2, 0.5, -4.5, 0.8)
    p.band("Accent", flat(), eight(X, Y, 0.65), -0.22, 0.4, -3.75, 0.22)
    p.band("Accent", flat(), eight(X, Y, 0.65), -0.2, 0.45, 0.62, 0.36)
    # Clawed gold feet.
    for a in (1, -1):
        for b in (1, -1):
            m = flat(a * (X - 0.55), b * (Y - 0.55), 0) @ Matrix.Rotation(math.atan2(b, a), 4, "Z")
            p.slab("Accent", frame(m @ Vector((0, 0.55, 0)), m.to_3x3() @ Vector((1, 0, 0)), (0, 0, 1)), [(-0.8, -5.3), (1.35, -5.3), (1.5, -4.95), (1.0, -4.5), (0.85, -3.6), (0.4, -3.2), (-0.4, -4.0)], 1.1, 0.16, both=True)
    # Oxblood panels in gold frames, with a caged light beside the hand on each side.
    f = front(Y - 0.05, 0, -1.6)
    panel = box(-3.8, -1.75, 3.8, 1.85, 0.5)
    p.slab("Secondary", f, panel, 0.25, 0.08)
    p.band("Accent", f, panel, 0.05, 0.34, 0.22, 0.18)
    for s in (1, -1):
        p.slab("Hardware", f, box(s * 3.05 - 0.42, -1.2, s * 3.05 + 0.42, 1.3, 0.12), 0.42, 0.06)
        for i in range(4):
            p.slab("Glow", f, box(s * 3.05 - 0.28, -0.98 + i * 0.56, s * 3.05 + 0.28, -0.66 + i * 0.56, 0.06), 0.5, 0.03)
        c = side(s * (X - 0.05), 0, -1.6)
        shape = box(-2.4, -1.75, 2.4, 1.85, 0.5)
        p.slab("Secondary", c, shape, 0.25, 0.08)
        p.band("Accent", c, shape, 0.05, 0.34, 0.22, 0.18)
        # A gold knocker on each side.
        p.turned("Accent", c @ Vector((0, 0.7, 0.2)), c @ Vector((0, 0.7, 0.75)), [(0, 0.6), (0.4, 0.6), (0.6, 0.42), (1, 0.36)], 24)
        ring = [(math.cos(math.pi / 14 * i) * 1.05, -0.35 + math.sin(math.pi / 14 * i) * 1.05) for i in range(28)]
        p.band("Accent", c, ring, 0, 0.26, 0.5, 0.26)
        p.band("Accent", c, ring, 0, 0.26, 0.4, 0.15)
    b = front(-Y + 0.05, 0, -1.6) @ Matrix.Rotation(math.pi, 4, "Y")
    p.slab("Secondary", b, panel, 0.25, 0.08)
    p.band("Accent", b, panel, 0.05, 0.34, 0.22, 0.18)
    # The great stone under the hand.
    s = front(Y + 0.1, 0, -2.75)
    gem = [(0, -0.75), (0.62, -0.32), (0.62, 0.32), (0, 0.75), (-0.62, 0.32), (-0.62, -0.32)]
    p.slab("Accent", s, [(a * 1.45, b_ * 1.35) for a, b_ in gem], 0.42, 0.12)
    p.slab("Glow", s, gem, 0.72, 0.22)
    pins(p, 1.0, -4.05, [(-3.9, -1.6), (1.6, 3.9)], 0.42)
    return p


def lid():
    p = Part("KingpinCrateLid", SIZE, seed=62)
    outside = [(1.08, eight(X + 0.03, Y + 0.03, 0.65)), (1.95, eight(X + 0.03, Y + 0.03, 0.65)), (2.75, eight(X - 0.75, Y - 0.75, 0.55)), (3.0, eight(X - 1.0, Y - 1.0, 0.5))]
    cap(p, "Primary", outside, 0.9, 1.6)
    p.band("Accent", flat(), eight(X, Y, 0.65), -0.2, 0.45, 1.1, 0.34)
    guards(p, "Accent", X, Y, 1.2, 2.1, 1.3, 0.34, False)
    top = eight(X - 1.1, Y - 1.1, 0.5)
    p.slab("Secondary", flat(0, 0, 2.95), top, 0.18, 0.06)
    p.band("Accent", flat(), top, 0.05, 0.36, 3.1, 0.16)
    # The arm comes over the lid from the back: sleeve, shirt cuff and the back of the hand.
    p.slab("Secondary", front(-3.1, 0, 0), [(-2.7, 2.9), (2.7, 2.9), (2.9, 3.4), (2.4, 4.5), (1.5, 4.95), (-1.5, 4.95), (-2.4, 4.5), (-2.9, 3.4)], 1.5, 0.2, both=True)
    p.slab("Accent", front(-1.95, 0, 0), [(-2.8, 2.9), (2.8, 2.9), (3.0, 3.4), (2.5, 4.58), (1.55, 5.05), (-1.55, 5.05), (-2.5, 4.58), (-3.0, 3.4)], 0.4, 0.12, both=True)
    p.slab("Detail", front(-1.6, 0, 0), [(-2.45, 2.9), (2.45, 2.9), (2.6, 3.4), (2.15, 4.3), (1.35, 4.7), (-1.35, 4.7), (-2.15, 4.3), (-2.6, 3.4)], 0.65, 0.12, both=True)
    hand = [(-1.2, 3.0), (2.0, 3.0), (2.0, 4.1), (1.6, 4.45), (-0.6, 4.6), (-1.2, 4.3)]
    p.slab("Primary", across(-2.6), hand, 5.4, 0.25, both=True)
    p.slab("Secondary", flat(0.05, 0.25, 4.42) @ Matrix.Rotation(-0.06, 4, "X"), box(-1.7, -0.75, 1.7, 0.75, 0.3), 0.3, 0.1)
    p.slab("Glow", flat(0.05, 0.25, 4.7) @ Matrix.Rotation(-0.06, 4, "X"), box(-0.8, -0.35, 0.8, 0.35, 0.25), 0.2, 0.08)
    # The thumb lies along the lid.
    p.bones("Primary", [(2.6, -0.4, 3.75), (3.35, 0.9, 3.7), (3.55, 2.3, 3.45), (3.4, 3.3, 3.0)], [0.72, 0.68, 0.6, 0.45], "Hardware", 0.85)
    for i, (x, w, up) in enumerate(FINGERS):
        m = across(x - w / 2)
        # A dark bone inside, three plates over it: along the lid, down the front, and in at the tip.
        bone = [(1.6, 3.2), (3.2, 3.2), (4.05, 2.4), (4.05, -0.6 + up), (4.75, -0.6 + up), (4.8, 2.9), (4.0, 3.95), (1.6, 4.0)]
        p.slab("Hardware", across(x - w / 2 + 0.13), bone, w - 0.26, 0.1, both=True)
        p.slab("Primary", m, [(2.1, 3.15), (3.35, 3.15), (3.6, 3.4), (3.5, 4.1), (3.2, 4.3), (2.1, 4.35)], w, 0.16, both=True)
        p.slab("Primary", m, [(4.12, 0.75 + up), (4.95, 0.7 + up), (5.15, 0.95 + up), (5.15, 2.3), (4.95, 2.55), (4.15, 2.5)], w, 0.16, both=True)
        p.slab("Primary", m, [(4.1, -0.95 + up), (4.7, -0.95 + up), (5.05, -0.6 + up), (5.05, 0.3 + up), (4.85, 0.5 + up), (4.15, 0.45 + up)], w, 0.16, both=True)
        # Gold on the knuckles.
        p.slab("Accent", across(x - w / 2 - 0.04), [(1.35, 3.5), (2.2, 3.4), (2.4, 4.2), (2.15, 4.65), (1.65, 4.65), (1.25, 4.25)], w + 0.08, 0.16, both=True)
        p.slab("Accent", across(x - w / 2 + 0.04), [(3.55, 3.35), (4.2, 2.65), (5.1, 2.6), (5.2, 3.0), (4.6, 3.95), (3.75, 4.3), (3.5, 4.0)], w - 0.08, 0.2, both=True)
        # A ring on every finger, each with its own stone.
        z = 1.25 + up * 0.6
        p.slab("Accent", flat(x, 0, z), box(-w / 2 - 0.07, 4.06, w / 2 + 0.07, 5.27, 0.2), 0.55, 0.1, both=True)
        k = w / 2 - 0.16
        stones = [
            [(-k, -0.28), (0, -0.6), (k, -0.28), (k, 0.28), (0, 0.6), (-k, 0.28)],
            [(-k - 0.08, 0), (0, -0.75), (k + 0.08, 0), (0, 0.75)],
            box(-k, -0.48, k, 0.48, 0.16),
            box(-k, -0.38, k, 0.38, 0.28),
        ]
        r = front(5.12, x, z + 0.27)
        p.slab("Accent", r, stones[i], 0.34, 0.08)
        p.slab("Glow", r, [(a * 0.68, b * 0.68) for a, b in stones[i]], 0.5, 0.1)
    pins(p, 1.0, -4.05, [(-1.5, 1.5)], 0.42)
    return p
