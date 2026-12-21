"""Doomsday Crate: a warhead in its cradle. Four claws hold a capped reactor, and the cap goes up to show the core."""

import math

from mathutils import Matrix, Vector

from kit.crate import flat, front, mirrored, stripes
from kit.kit import Part, box, frame

SIZE = (11.6, 11.6, 11.2)
LOOK = ("#7a1c22", "#1f1a22", "#ff5a26", "#fff08a", "#17181d", "#85888c")
OPEN = ("slide", (0, 0, 3.7))
move = Matrix.Translation


def spin(a):
    return Matrix.Rotation(a, 4, "Z")


def body():
    p = Part("DoomsdayCrate", SIZE, seed=41)
    # The base: a stepped drum with vents.
    p.turned("Hardware", (0, 0, -5.2), (0, 0, -1.7), [(0, 3.7), (0.05, 3.95), (0.2, 3.95), (0.24, 3.5), (0.62, 3.5), (0.66, 3.85), (0.9, 3.85), (0.96, 3.6), (1, 3.6)], 48)
    p.turned("Primary", (0, 0, -4.35), (0, 0, -3.1), [(0, 3.4), (0.08, 3.72), (0.92, 3.72), (1, 3.4)], 48)
    # The core: a lit column behind bars, between two collars.
    p.caged_glow((0, 0, -1.8), (0, 0, 2.6), 2.2, 10)
    for z in (-1.75, 0.2, 2.2):
        p.turned("Hardware", (0, 0, z), (0, 0, z + 0.42), [(0, 2.3), (0.2, 2.5), (0.8, 2.5), (1, 2.3)], 32)
    # The seam: light under the rim of the cap.
    p.turned("Glow", (0, 0, -1.75), (0, 0, -1.4), [(0, 3.3), (1, 3.3)], 40)
    for i in range(4):
        r = flat() @ spin(math.pi / 4 + math.pi / 2 * i)

        def at(d, z, s=0.0):
            return r @ Vector((d, s, z))

        # A claw: a wide foot, a knee and a hooked finger with a pad on the cap.
        side = frame(at(0, 0, 0.62), r.to_3x3() @ Vector((1, 0, 0)), (0, 0, 1))
        shape = [(3.3, -5.3), (6.6, -5.3), (6.9, -4.8), (6.3, -3.9), (5.6, -1.9), (5.35, 0.3), (4.55, 2.2), (4.0, 1.9), (4.35, 0.0), (4.3, -1.6), (3.3, -2.5)]
        p.slab("Secondary", side, shape, 1.24, 0.2, both=True)
        plate = frame(at(0, 0, 0.78), r.to_3x3() @ Vector((1, 0, 0)), (0, 0, 1))
        p.slab("Accent", plate, [(4.9, -4.5), (6.0, -4.5), (5.3, -1.95), (5.05, 0.1), (4.75, 0.1), (4.8, -1.8)], 1.56, 0.12, both=True)
        p.turned("Hardware", at(4.75, -2.3, -0.98), at(4.75, -2.3, 0.98), [(0, 0.5), (0.08, 0.66), (0.92, 0.66), (1, 0.5)], 20)
        p.slab("Hardware", frame(at(3.95, 1.0), r.to_3x3() @ Vector((0, 1, 0)), (0, 0, 1)), box(-0.75, -0.9, 0.75, 0.7, 0.2), 0.5, 0.12)
        for s in (-0.98, 0.98):
            p.piston(at(4.15, -4.6, s), at(4.55, -0.1, s), 0.32)
            p.turned("Hardware", at(4.55, -0.1, s * 0.6), at(4.55, -0.1, s * 1.35), [(0, 0.3), (0.2, 0.38), (0.9, 0.38), (1, 0.28)], 14)
        for d, z in ((5.75, -4.1), (5.2, -2.95)):
            for s in (-0.78, 0.78):
                p.bolt(frame(at(d, z, s), r.to_3x3() @ Vector((-1 if s > 0 else 1, 0, 0)), (0, 0, 1)), 0, 0, 0, 0.22)
        # Hoses from the drum to the core's collar.
        q = flat() @ spin(math.pi / 2 * i)
        p.hose([q @ Vector((3.4, 0.9, -4.4)), q @ Vector((4.5, 0.9, -3.9)), q @ Vector((4.4, 0.9, -2.6)), q @ Vector((3.5, 0.9, -2.2))], 0.24, "Hardware")
        p.hose([q @ Vector((3.4, -0.9, -4.4)), q @ Vector((4.5, -0.9, -3.9)), q @ Vector((4.4, -0.9, -2.6)), q @ Vector((3.5, -0.9, -2.2))], 0.24, "Hardware")
    return p


def lid():
    p = Part("DoomsdayCrateLid", SIZE, seed=42)
    # The warhead: a hollow cap with stepped bands, closing on a blunt nose.
    low, high = -1.15, 5.2
    f = lambda z: (z - low) / (high - low)
    out = [(f(z), r) for z, r in [(-1.15, 3.5), (-1.0, 3.72), (-0.2, 3.72), (-0.1, 3.5), (1.75, 3.5), (1.85, 3.3), (2.7, 3.1), (3.5, 2.65), (4.05, 2.15), (4.1, 1.9)]]
    p.turned("Primary", (0, 0, low), (0, 0, high), [(f(2.75), 2.6), (0, 2.75)] + out, 48)
    # Two hot bands.
    for z, r in ((-0.72, 3.62), (1.75, 3.42)):
        ring = [(math.cos(math.pi / 24 * i) * (r + 0.22), math.sin(math.pi / 24 * i) * (r + 0.22)) for i in range(48)]
        p.band("Accent", flat(), ring, 0, 0.5, z, 0.62)
        for i in range(16):
            a = math.pi / 8 * i
            m = flat() @ spin(a) @ move((r + 0.2, 0, z + 0.31))
            p.rivet(frame(m.translation, m.to_3x3() @ Vector((0, 1, 0)), (0, 0, 1)), 0, 0, 0, 0.13)
    # The nose: a dark fuse with a lifting eye.
    p.turned("Hardware", (0, 0, 3.95), (0, 0, 5.05), [(0, 1.95), (0.15, 2.05), (0.4, 2.05), (0.5, 1.6), (0.8, 1.45), (1, 1.0)], 32)
    p.ring_of_bolts(flat(0, 0, 4.4), 1.8, 8, 0, 0.17)
    p.turned("Glow", (0, 0, 4.95), (0, 0, 5.15), [(0, 0.7), (0.6, 0.7), (1, 0.5)], 20)
    # Tail fins between the claws, on the sides and the back.
    for i in range(4):
        r = flat() @ spin(math.pi / 2 * i)
        if i == 1:
            continue
        p.slab("Secondary", frame(r @ Vector((0, 0.2, 0)), r.to_3x3() @ Vector((1, 0, 0)), (0, 0, 1)), [(3.2, -0.05), (4.6, -0.05), (4.75, 0.5), (4.1, 2.6), (2.5, 4.3), (1.8, 4.2)], 0.4, 0.12, both=True)
    # Ribs down the dome, over the claws, and a band of vents between them.
    for i in range(4):
        r = flat() @ spin(math.pi / 4 + math.pi / 2 * i)
        way = r.to_3x3() @ Vector((1, 0, 0))
        p.slab("Hardware", frame(r @ Vector((0, 0.42, 0)), way, (0, 0, 1)), [(2.9, 2.1), (3.45, 2.1), (3.5, 2.7), (3.1, 3.5), (2.55, 4.15), (1.8, 4.3), (1.8, 3.6), (2.5, 3.1)], 0.84, 0.12, both=True)
        p.slab("Hardware", frame(r @ Vector((3.35, 0, 0.6)), r.to_3x3() @ Vector((0, 1, 0)), (0, 0, 1)), box(-0.7, -0.75, 0.7, 0.85, 0.2), 0.36, 0.1)
    # The interlock on the front: a dark hexagon plate and the lit warning triangle in it.
    d = front(3.3, 0, 0.75)
    p.slab("Hardware", d, [(-1.75, -1.0), (-1.1, -1.55), (1.1, -1.55), (1.75, -1.0), (1.75, 0.9), (0.9, 1.75), (-0.9, 1.75), (-1.75, 0.9)], 0.75, 0.2)
    p.slab("Accent", d, [(-1.45, -1.05), (1.45, -1.05), (1.45, -0.85), (0.15, 1.4), (-0.15, 1.4), (-1.45, -0.85)], 0.92, 0.1)
    p.slab("Glow", d, [(-1.0, -0.8), (1.0, -0.8), (0, 0.95)], 1.0, 0.05)
    p.slab("Hardware", d, [(-0.14, -0.2), (0.14, -0.2), (0.2, 0.5), (-0.2, 0.5)], 1.08, 0.04)
    p.slab("Hardware", d, box(-0.15, -0.6, 0.15, -0.34, 0.06), 1.08, 0.04)
    for x in (-1.4, 1.4):
        p.bolt(d, x, 0.75, 0.75, 0.2)
    return p
