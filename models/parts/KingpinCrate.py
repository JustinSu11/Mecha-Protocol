"""Kingpin Crate: a crown on a strongbox. Violet armor between gold buttresses, and the whole crown lifts with the lid."""

import math

from mathutils import Matrix, Vector

from kit.crate import cap, corner, eight, flat, front, panel, pins, side, strap, tub
from kit.kit import Part, box, frame

SIZE = (13.4, 10.6, 11.4)
LOOK = ("#55278c", "#1b1530", "#e8ae38", "#fff0b0", "#17151f", "#ffd97a")
OPEN = ("turn", (0, -4.1, -0.35), (1, 0, 0), 72)
move = Matrix.Translation

RIM = eight(5.5, 3.9, 1.5)


def gem(p, place, w, h, d):
    """A cut stone: a flat table with a girdle of sloped facets."""
    def ring(k, z):
        return [(x * k, y * k, z) for x, y in [(0, -h), (w * 0.6, -h * 0.55), (w, 0), (w * 0.6, h * 0.55), (0, h), (-w * 0.6, h * 0.55), (-w, 0), (-w * 0.6, -h * 0.55)]]
    p.loft("Glow", place, [ring(1, 0), ring(1, d * 0.25), ring(0.62, d)])


def body():
    p = Part("KingpinCrate", SIZE, seed=61)
    tub(p, "Primary", [(-4.3, eight(4.9, 3.4, 1.4)), (-3.2, RIM), (-0.75, RIM)], 0.75, -2.2)
    p.slab("Hardware", flat(0, 0, -4.9), eight(5.2, 3.7, 1.4), 0.75, 0.2)
    # A gold sill under the seam, and the light in it.
    p.band("Accent", flat(), RIM, -0.32, 0.8, -1.15, 0.62)
    p.band("Glow", flat(), RIM, 0.25, 0.6, -0.55, 0.24)
    p.slab("Glow", flat(0, 0, -2.25), eight(4.6, 3.0, 1.1), 0.35, 0.05)
    for x in (-2.9, 0, 2.9):
        p.slab("Accent", flat(x, 0, -2.0), box(-0.2, -3.1, 0.2, 3.1), 0.35, 0.08)
    # Gold buttresses on the corners that end in clawed feet.
    for sx in (-1, 1):
        for sy in (-1, 1):
            c = corner(sx * 4.75, sy * 3.15, 0)
            u = c.to_3x3() @ Vector((1, 0, 0))
            w = c.to_3x3() @ Vector((0, 0, 1))
            shape = [(-0.3, -5.5), (1.1, -5.5), (1.45, -5.1), (1.3, -4.6), (0.8, -4.1), (0.7, -1.9), (1.05, -1.2), (1.05, -0.6), (-0.3, -0.6)]
            # `frame` grows along u x v, so the plate is centered on the corner by hand.
            p.slab("Accent", frame(c.translation + u * 0.62, w, (0, 0, 1)), shape, 1.24, 0.16, both=True)
            p.slab("Secondary", frame(c.translation + w * 0.72 + Vector((0, 0, -3.0)), u, (0, 0, 1)), box(-0.34, -0.95, 0.34, 0.95, 0.12), 0.14, 0.05)
            for z in (-3.6, -2.4):
                p.bolt(frame(c.translation + w * 0.86 + Vector((0, 0, z)), u, (0, 0, 1)), 0, 0, 0, 0.17)
    # Front and side panels: dark plates with gold trim.
    for x in (-2.85, 2.85):
        q = front(3.9, x, -2.35)
        panel(p, q, 2.5, 2.1, "Secondary", "Accent")
        for i in range(3):
            p.slab("Accent", q @ move((0, 0.42 - i * 0.42, 0.2)), [(-0.62, 0.14), (0, -0.14), (0.62, 0.14), (0.62, 0.32), (0, 0.04), (-0.62, 0.32)], 0.14, 0.03)
    for s in (-1, 1):
        q = side(s * 5.5, 0, -2.35)
        panel(p, q, 3.9, 2.1, "Secondary", "Accent")
        p.vent(q @ move((0, 0, 0.2)), 2.6, 1.2, 4)
    panel(p, frame((0, -3.9, -2.6), (1, 0, 0), (0, 0, 1)), 6.0, 1.9, "Secondary", "Accent")
    # The keeper under the lock.
    p.slab("Accent", front(3.9, 0, -2.6), [(-0.75, -1.5), (0.75, -1.5), (1.35, 0.2), (1.35, 1.2), (-1.35, 1.2), (-1.35, 0.2)], 0.42, 0.14)
    pins(p, -0.35, -4.1, [(-3.8, -2.0), (2.0, 3.8)])
    return p


def lid():
    p = Part("KingpinCrateLid", SIZE, seed=62)
    cap(p, "Primary", [(-0.25, RIM), (0.95, RIM), (2.0, eight(4.6, 3.0, 1.2)), (2.7, eight(3.4, 1.9, 0.8))], 0.75, 1.0)
    # The crown: a heavy band around the lid, with points that lean out.
    p.band("Accent", flat(), RIM, -0.42, 0.82, -0.27, 0.49)
    p.band("Secondary", flat(), RIM, -0.24, 0.5, 0.2, 0.75)
    p.band("Accent", flat(), RIM, -0.46, 0.5, 0.9, 0.36)

    def point(place, w, h):
        shape = [(-w, 0), (w, 0), (w * 0.62, h * 0.38), (w * 0.3, h * 0.62), (0, h), (-w * 0.3, h * 0.62), (-w * 0.62, h * 0.38)]
        p.slab("Accent", place, shape, 0.5, 0.15, both=True)
        p.slab("Secondary", place @ move((0, h * 0.06, 0.42)), [(x * 0.55, y * 0.55 + 0.1) for x, y in shape], 0.14, 0.04)
        gem(p, place @ move((0, h * 0.27, 0.54)), w * 0.26, h * 0.13, 0.2)
        tip = place @ Vector((0, h, 0.25))
        up = place.to_3x3() @ Vector((0, 1, 0))
        # A spear head on a collar.
        p.turned("Accent", tip - up * 0.35, tip + up * 0.1, [(0, 0.2), (0.2, 0.36), (0.8, 0.36), (1, 0.2)], 12)
        p.turned("Detail", tip, tip + up * 1.0, [(0, 0.12), (0.3, 0.3), (0.45, 0.26), (1, 0.02)], 4)

    lean = 0.28
    for x, h, w in ((0, 3.5, 1.7), (-3.05, 2.3, 1.3), (3.05, 2.3, 1.3)):
        point(frame((x, 3.75, 1.1), (-1, 0, 0), (0, lean, 1)), w, h)
        point(frame((x, -4.0, 1.1), (1, 0, 0), (0, -lean * 0.3, 1)), w, h * 0.72) if x else None
    for sx in (-1, 1):
        point(frame((sx * 5.35, 0, 1.1), (0, sx, 0), (sx * lean, 0, 1)), 1.5, 2.3)
        for sy in (-1, 1):
            c = corner(sx * 4.72, sy * 3.12, 1.1)
            w = c.to_3x3() @ Vector((0, 0, 1))
            point(frame(c.translation - w * 0.1, c.to_3x3() @ Vector((1, 0, 0)), w * lean + Vector((0, 0, 1))), 0.9, 1.5)
    # Studs along the dark band.
    for s in (-1, 1):
        for x in (1.9, 3.1, 4.0):
            p.rivet(front(4.14, s * x, 0.56), 0, 0, 0, 0.2)
    # Gold ribs over the dome, and a boss on top.
    path = [(3.4, 1.4), (2.95, 2.05), (1.85, 2.72), (-1.85, 2.72), (-2.95, 2.05), (-3.4, 1.4)]
    for x in (-1.9, 1.9):
        strap(p, "Accent", x, 0.5, path, 0.2, 0.08)
    p.slab("Accent", flat(0, 0, 2.55), eight(1.7, 1.1, 0.5), 0.45, 0.15)
    p.turned("Hardware", (0, 0, 2.9), (0, 0, 3.35), [(0, 0.9), (0.5, 0.9), (1, 0.7)], 20)
    # The lock: a great stone in a gold setting, hanging over the seam.
    k = front(3.95, 0, -0.35)
    p.slab("Accent", k, [(0, -2.3), (1.0, -1.35), (1.75, 0.0), (1.55, 1.15), (0.8, 1.6), (-0.8, 1.6), (-1.55, 1.15), (-1.75, 0.0), (-1.0, -1.35)], 0.75, 0.2)
    p.slab("Hardware", k, [(0, -1.75), (0.75, -1.05), (1.3, 0.0), (1.1, 0.85), (0.6, 1.15), (-0.6, 1.15), (-1.1, 0.85), (-1.3, 0.0), (-0.75, -1.05)], 0.85, 0.08)
    gem(p, k @ move((0, -0.2, 0.8)), 0.92, 1.2, 0.55)
    for a in (0.55, 2.6, 3.9, 5.5):
        q = k @ Matrix.Rotation(a, 4, "Z")
        p.slab("Accent", k @ move((math.cos(a) * 0.95, math.sin(a) * 1.05 - 0.2, 0.8)) @ Matrix.Rotation(a, 4, "Z"), [(-0.4, -0.13), (0.25, -0.2), (0.25, 0.2), (-0.4, 0.13)], 0.42, 0.06)
    pins(p, -0.35, -4.1, [(-1.8, 1.8)])
    p.slab("Hardware", frame((0, -3.85, 0.2), (1, 0, 0), (0, 0, 1)), box(-1.6, -0.5, 1.6, 0.4, 0.15), 0.4, 0.1)
    return p
