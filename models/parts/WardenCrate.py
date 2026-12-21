"""Warden Crate: a strongbox built like the yard's jailer. The lid is a helm with a glowing visor, the front is a cell, and
the keys hang on its side."""

import math

from mathutils import Matrix, Vector

from kit.crate import eight, flat, front, guards, latch, pins, side, strap, tub
from kit.kit import Part, box, frame, inset

SIZE = (12.7, 11.3, 10.4)
LOOK = ("#76843f", "#3b474a", "#dcc079", "#ff9a2b", "#1f2726", "#a7b0a6")
OPEN = ("turn", (0, -4.05, 0.6), (1, 0, 0), 66)
X, Y = 5.0, 3.9
move = Matrix.Translation


def body():
    p = Part("WardenCrate", SIZE, seed=31)
    tub(p, "Primary", [(-4.5, eight(X, Y, 0.7)), (0.6, eight(X, Y, 0.7))], 0.85, -0.7)
    p.slab("Glow", flat(0, 0, -0.75), eight(X - 1.1, Y - 1.1, 0.5), 0.9, 0.2)
    guards(p, "Secondary", X, Y, -4.7, 0.45, 1.5, 0.36)
    p.band("Hardware", flat(), eight(X, Y, 0.7), -0.25, 0.5, -4.8, 0.85)
    p.band("Hardware", flat(), eight(X, Y, 0.7), -0.2, 0.5, 0.1, 0.48)
    for a in (1, -1):
        for b in (1, -1):
            p.slab("Hardware", flat(a * 3.9, b * 2.9, -5.2), box(-1.1, -0.9, 1.1, 0.9, 0.3), 0.6, 0.12)
    # The cell: a lit window behind thick bars, in a riveted frame.
    m = front(Y - 0.08, 0, -2.0)
    window = box(-3.0, -1.55, 3.0, 1.55, 0.5)
    p.slab("Glow", m, inset(window, 0.3), 0.14, 0.03)
    p.band("Accent", m, window, 0, 0.5, 0.1, 0.55)
    p.rivets(m, inset(window, 0.25), 0.62, 0.95)
    for i in range(5):
        x = -1.9 + i * 0.95
        p.turned("Hardware", m @ Vector((x, -1.4, 0.36)), m @ Vector((x, 1.4, 0.36)), [(0, 0.24), (0.08, 0.24), (0.1, 0.17), (0.46, 0.17), (0.48, 0.24), (0.52, 0.24), (0.54, 0.17), (0.9, 0.17), (0.92, 0.24), (1, 0.24)], 12)
    p.slab("Hardware", m, box(-2.6, -0.16, 2.6, 0.16, 0.05), 0.55, 0.06)
    # The sides: vents, and the keys on their ring.
    for s in (1, -1):
        c = side(s * (X - 0.05), 0, -2.0)
        p.slab("Secondary", c, box(-1.9, -1.6, 1.9, 1.5, 0.4), 0.26, 0.1)
        p.vent(c @ move((0, -0.35, 0.22)), 2.6, 1.8, 5)
    ring = side(X + 0.85, 0.35, -1.25)
    circle = [(math.cos(math.pi / 14 * i) * 1.15, math.sin(math.pi / 14 * i) * 1.15) for i in range(28)]
    p.slab("Hardware", side(X, 0.35, -0.15), box(-0.35, -0.4, 0.35, 0.35, 0.1), 1.3, 0.08)
    p.band("Accent", ring, circle, 0, 0.24, 0, 0.24)
    p.band("Accent", ring, circle, 0, 0.24, -0.15, 0.2)
    for a, long in ((-0.45, 1.3), (0.05, 1.6), (0.5, 1.2)):
        k = ring @ Matrix.Rotation(a, 4, "Z") @ move((0, -1.0, 0.1 + a * 0.35))
        eye = [(math.cos(math.pi / 8 * i) * 0.45, -0.36 + math.sin(math.pi / 8 * i) * 0.45) for i in range(16)]
        p.band("Detail", k, eye, 0, 0.18, 0, 0.2)
        p.slab("Detail", k, box(-0.12, -0.8 - long, 0.12, -0.7, 0.04), 0.22, 0.05)
        for t in (0.12, 0.52):
            p.slab("Detail", k, box(0.1, -0.8 - long + t, 0.52, -0.58 - long + t, 0.04), 0.2, 0.04)
    for x in (-3.9, 3.9):
        latch(p, x, Y + 0.3, 0.6, True)
    pins(p, 0.6, -4.05, [(-3.8, -1.6), (1.6, 3.8)], 0.42)
    return p


def lid():
    p = Part("WardenCrateLid", SIZE, seed=32)
    # The helm: a lid with a slanted brow and a sharp middle, on the crate's own footprint.
    def ring(z, k, prow):
        x, y = X * k, Y * k
        return [(a, b, z) for a, b in ((0, y + prow), (-x + 1.6, y), (-x, y - 0.7), (-x, -y + 0.7), (-x + 0.7, -y), (x - 0.7, -y), (x, -y + 0.7), (x, y - 0.7), (x - 1.6, y))]

    p.loft("Primary", flat(), [ring(0.68, 1.0, 0.45), ring(2.5, 1.0, 0.8), ring(3.5, 0.84, 0.7), ring(4.15, 0.58, 0.5)])
    guards(p, "Secondary", X, Y, 0.8, 2.6, 1.5, 0.36, False)
    p.band("Accent", flat(), [(a, b) for a, b, _ in ring(0, 1.0, 0.8)], -0.16, 0.35, 2.4, 0.4)
    p.slab("Hardware", flat(0, 0, 0.35), eight(X - 1.1, Y - 1.1, 0.5), 0.5, 0.1)
    # The visor: two angry slits under heavy brows, cheek plates and breathing holes.
    for s in (1, -1):
        a, b = Vector((0, Y + 0.6, 0)), Vector((s * (X - 1.35), Y + 0.08, 0))
        u = (b - a).normalized()
        m = frame(a, u, (0, 0, 1))
        flip = lambda pts: pts
        if m.to_3x3().col[2].y < 0:
            m = m @ Matrix.Rotation(math.pi, 4, "Y")
            flip = lambda pts: [(-x, y) for x, y in reversed(pts)]
        p.slab("Glow", m, flip([(0.2, 1.1), (3.5, 1.5), (3.5, 2.3), (0.2, 1.8)]), 0.3, 0.03)
        p.slab("Primary", m, flip([(0.0, 1.62), (0.9, 1.62), (3.75, 2.2), (3.75, 2.75), (0.0, 2.75)]), 0.75, 0.14)
        low = [(0.0, -0.1), (2.6, 0.2), (3.75, 0.75), (3.75, 1.62), (1.1, 1.18), (0.0, 1.18)]
        p.slab("Secondary", m, flip(low), 0.6, 0.12)
        for i in range(4):
            x = 0.75 + i * 0.6
            p.slab("Hardware", m, flip([(x, 0.4 + i * 0.05), (x + 0.24, 0.42 + i * 0.05), (x + 0.24, 0.9 + i * 0.05), (x, 0.88 + i * 0.05)]), 0.68, 0.03)
        p.turned("Hardware", (s * (X - 0.1), 0.2, 1.9), (s * (X + 0.45), 0.2, 1.9), [(0, 1.05), (0.8, 1.05), (1, 0.9)], 28)
        p.turned("Accent", (s * (X + 0.4), 0.2, 1.9), (s * (X + 0.7), 0.2, 1.9), [(0, 0.7), (0.6, 0.7), (1, 0.55)], 24)
        p.bolt(side(s * (X + 0.65), 0.2, 1.9), 0, 0, 0, 0.28)
    p.slab("Accent", frame((-0.32, 0, 0), (0, 1, 0), (0, 0, 1)), [(Y + 0.4, -0.35), (Y + 1.35, -0.1), (Y + 1.75, 1.2), (Y + 1.6, 2.5), (Y + 1.0, 3.0), (Y + 0.4, 2.8)], 0.64, 0.15, both=True)
    # Bands over the top, so the helm is plates and not a bowl.
    for x in (-2.35, 2.35):
        path = [(Y + 0.2, 2.72), (Y * 0.84 + 0.25, 3.5), (Y * 0.58 + 0.12, 4.13), (-Y * 0.58, 4.13), (-Y * 0.84, 3.48), (-Y, 2.5)]
        strap(p, "Secondary", x, 0.8, path, 0.26, 0.08)
        for y in (-1.5, 0, 1.5):
            p.bolt(flat(x, y, 4.36), 0, 0, 0, 0.19)
    # The comb along the top.
    comb = [(4.2, 2.6), (4.75, 2.9), (3.6, 3.9), (2.0, 4.65), (-2.0, 4.65), (-3.6, 3.8), (-4.0, 3.0), (-3.2, 3.0)]
    p.slab("Secondary", frame((-0.4, 0, 0), (0, 1, 0), (0, 0, 1)), comb, 0.8, 0.16, both=True)
    for y in (-1.6, -0.55, 0.55, 1.6):
        p.slab("Accent", flat(0, y, 4.35), box(-0.55, -0.22, 0.55, 0.22, 0.08), 0.5, 0.08)
    for x in (-3.9, 3.9):
        latch(p, x, Y + 0.3, 0.6, False)
    pins(p, 0.6, -4.05, [(-1.5, 1.5)], 0.42)
    return p
