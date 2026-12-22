"""Contraband Crate: a smuggler's shipping crate. Its customs seal is cut, a handcuff hangs from the handle, and the
light comes out of a false bottom."""

import math

from mathutils import Matrix, Vector

from kit.crate import cap, eight, flat, front, grab, guards, pins, side, strap, stripes, tub
from kit.kit import Part, box, frame

SIZE = (14.9, 8.7, 9.4)
LOOK = ("#d3dedb", "#1d6470", "#f0603c", "#6ff5ff", "#1c2a33", "#8ba3a8")
OPEN = ("turn", (0, -3.6, 0.6), (1, 0, 0), 66)
X, Y = 6.0, 3.45
move = Matrix.Translation


def rib(p, x, path, thick):
    strap(p, "Secondary", x, 0.85, path, thick, 0.1)


def body():
    p = Part("ContrabandCrate", SIZE, seed=51)
    tub(p, "Primary", [(-2.75, eight(X, Y, 0.6)), (0.6, eight(X, Y, 0.6))], 0.8, -0.6)
    p.slab("Glow", flat(0, 0, -0.65), eight(X - 1.05, Y - 1.05, 0.5), 0.9, 0.2)
    # The false bottom: a drawer that somebody didn't push all the way back.
    p.slab("Glow", flat(0, 0, -3.0), eight(X - 0.35, Y - 0.35, 0.5), 0.3, 0.02)
    p.slab("Hardware", flat(0, 0, -4.2), eight(X, Y, 0.6), 1.22, 0.14, both=True)
    drawer = front(Y - 0.3, 0, -3.55)
    p.slab("Primary", drawer, box(-3.9, -0.5, 3.9, 0.42, 0.16), 1.05, 0.12)
    p.slab("Glow", drawer, box(-3.6, 0.38, 3.6, 0.52, 0.02), 0.8, 0.02)
    for x in (-2.5, 2.5):
        p.slab("Hardware", drawer, box(x - 0.55, -0.22, x + 0.55, 0.14, 0.08), 1.2, 0.05)
    guards(p, "Secondary", X, Y, -4.3, 0.4, 1.25, 0.32)
    p.band("Glow", flat(), eight(X, Y, 0.6), 0.08, 0.5, 0.45, 0.2)
    for x in (-3.0, 3.0):
        rib(p, x, [(Y - 0.02, 0.42), (Y - 0.02, -2.75)], 0.32)
        p.bolt(front(Y + 0.28, x, -2.3), 0, 0, 0, 0.18)
    # Panels between the ribs: a lit scanner on one side, stenciled bars on the other.
    m = front(Y - 0.05, 0, -1.15)
    p.slab("Primary", m, box(-2.3, -1.2, 2.3, 1.2, 0.35), 0.3, 0.1)
    for s in (1, -1):
        c = front(Y - 0.05, s * 4.15, -1.1)
        p.slab("Hardware", c, box(-0.55, -1.05, 0.55, 1.05, 0.15), 0.3, 0.08)
        for i in range(4):
            p.slab("Glow" if s > 0 else "Accent", c, box(-0.35, -0.8 + i * 0.44, 0.35, -0.56 + i * 0.44, 0.04), 0.38, 0.03)
    # The lower half of the torn stripe runs down the front and over the drawer.
    p.slab("Accent", front(Y - 0.05, 0, 0), [(-0.75, -2.95), (0.75, -2.95), (0.75, 0.3), (0.45, 0.15), (0.1, 0.38), (-0.3, 0.17), (-0.75, 0.36)], 0.4, 0.05)
    p.slab("Accent", drawer, box(-0.75, -0.42, 0.75, 0.34, 0.06), 1.13, 0.05)
    # The customs seal: a dark octagon that sets it apart from the stripe, and a disc cut in two with light in the cut.
    seal = front(Y + 0.3, 0, -1.3)
    ring = [(math.cos(math.pi / 4 * i + math.pi / 8) * 1.62, math.sin(math.pi / 4 * i + math.pi / 8) * 1.62) for i in range(8)]
    p.slab("Hardware", seal, ring, 0.3, 0.08)
    p.band("Detail", seal, ring, 0.06, 0.24, 0.26, 0.14)
    cut = seal @ Matrix.Rotation(math.radians(38), 4, "Z")
    p.slab("Glow", cut, box(-0.98, -0.12, 0.98, 0.12, 0.04), 0.36, 0.02)
    for turn in (0, math.pi):
        half = [(math.cos(math.pi / 14 * i) * 1.05, 0.12 + math.sin(math.pi / 14 * i) * 0.95) for i in range(15)]
        p.slab("Accent", cut @ Matrix.Rotation(turn, 4, "Z"), half, 0.5, 0.08)
    # Feet, handles, and the handcuff.
    for a in (1, -1):
        p.slab("Hardware", flat(a * 4.2, 0, -4.7), box(-0.9, -3.2, 0.9, 3.2, 0.3), 0.6, 0.12)
        c = side(a * (X - 0.05), 0, -1.0)
        p.slab("Secondary", c, box(-1.8, -1.1, 1.8, 1.1, 0.35), 0.28, 0.1)
        grab(p, c @ move((0, 0.25, 0.22)), 2.4, 0.95, 0.2)
    link = [(math.cos(math.pi / 9 * i) * 0.28, math.sin(math.pi / 9 * i) * 0.42) for i in range(18)]
    x0 = X + 1.1
    for i, z in enumerate((-1.0, -1.52, -2.04)):
        way = (0, 1, 0) if i % 2 == 0 else (1, 0, 0)
        off = Vector((0.07, 0, 0)) if i % 2 == 0 else Vector((0, -0.07, 0))
        p.band("Detail", frame(Vector((x0 + 0.05, 0.75, z)) - off, way, (0, 0, 1)), link, 0, 0.15, 0, 0.15)
    cuff = frame((x0 - 0.1, 0.75, -3.05), (0, 1, 0), (0, 0, 1))
    p.band("Detail", cuff, [(math.cos(math.pi / 14 * i) * 0.8, math.sin(math.pi / 14 * i) * 0.8) for i in range(28)], 0, 0.22, 0, 0.3)
    p.slab("Detail", cuff @ move((0, 0.7, -0.06)), box(-0.38, -0.2, 0.38, 0.26, 0.08), 0.42, 0.05)
    b = front(-Y + 0.05, 0, -1.1) @ Matrix.Rotation(math.pi, 4, "Y")
    p.slab("Secondary", b, box(-3.4, -1.2, 3.4, 1.2, 0.4), 0.28, 0.1)
    p.vent(b @ move((0, 0, 0.25)), 4.6, 1.6, 4)
    pins(p, 0.6, -3.6, [(-4.4, -1.6), (1.6, 4.4)], 0.38)
    return p


def lid():
    p = Part("ContrabandCrateLid", SIZE, seed=52)
    outside = [(0.72, eight(X + 0.03, Y + 0.03, 0.6)), (1.75, eight(X + 0.03, Y + 0.03, 0.6)), (2.35, eight(X - 0.6, Y - 0.6, 0.5)), (2.55, eight(X - 0.85, Y - 0.85, 0.45))]
    cap(p, "Primary", outside, 0.85, 1.4)
    guards(p, "Secondary", X, Y, 0.8, 1.8, 1.25, 0.32, False)
    for x in (-3.0, 3.0):
        rib(p, x, [(Y + 0.01, 0.78), (Y + 0.01, 1.75), (Y - 0.62, 2.35), (Y - 0.87, 2.55), (-Y + 0.87, 2.55), (-Y + 0.62, 2.35), (-Y - 0.01, 1.75), (-Y - 0.01, 1.2)], 0.36)
        p.slab("Hardware", front(Y + 0.3, x, 1.2), box(-0.35, -0.3, 0.35, 0.3, 0.1), 0.2, 0.05)
        p.slab("Glow", front(Y + 0.45, x, 1.2), box(-0.2, -0.12, 0.2, 0.12, 0.03), 0.12, 0.02)
    # The torn upper half of the seal runs over the top.
    strap(p, "Accent", 0, 1.5, [(Y + 0.01, 0.8), (Y + 0.01, 1.75), (Y - 0.62, 2.35), (Y - 0.87, 2.55), (-Y + 0.87, 2.55)], 0.14, 0.04)
    stripes(p, "Primary", flat(0, 0, 2.68) @ Matrix.Rotation(math.pi / 2, 4, "Z"), 4.4, 1.1, 6, depth=0.06)
    # Top panels with a tracker on one of them.
    for s in (1, -1):
        p.slab("Secondary", flat(s * 1.7, 0, 2.5), box(-0.62, -1.9, 0.62, 1.9, 0.2), 0.22, 0.08)
        p.slab("Secondary", flat(s * 4.25, 0, 2.5), box(-0.5, -1.9, 0.5, 1.9, 0.2), 0.22, 0.08)
    p.slab("Hardware", flat(4.25, 0.9, 2.7), box(-0.42, -0.6, 0.42, 0.6, 0.12), 0.35, 0.08)
    p.slab("Glow", flat(4.25, 1.1, 3.0), box(-0.18, -0.2, 0.18, 0.2, 0.04), 0.1, 0.02)
    p.turned("Hardware", (4.25, 0.55, 3.0), (4.25, 0.55, 4.0), [(0, 0.16), (0.2, 0.1), (0.9, 0.07), (1, 0.1)], 12)
    pins(p, 0.6, -3.6, [(-1.5, 1.5)], 0.38)
    return p
