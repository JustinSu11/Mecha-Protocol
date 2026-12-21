"""Rustbox: a loot crate welded together from a wrecked car. It mostly holds Junk parts, so it is scrap itself: a car's nose
for a front, its hood for a lid and the spare tire on top."""

import math

from mathutils import Matrix, Vector

from kit.crate import flat, front, grab, guards, latch, pins, side, stripes
from kit.kit import Part, box

SIZE = (12.0, 10.0, 9.6)
LOOK = ("#9a4f2b", "#5d8a86", "#e0a63a", "#ffc46b", "#2a2623", "#9c958a")
OPEN = ("turn", (0, -3.95, 1.0), (1, 0, 0), 72)
X, Y = 5.2, 3.8


def ring(x, y):
    """Points along the bale's outline from above, close enough together to crumple, and always equally many."""
    corners = box(-X, -Y, X, Y, 0.8)
    out = []
    for a, b in zip(corners, corners[1:] + corners[:1]):
        a, b = Vector(a), Vector(b)
        count = max(round((b - a).length / 1.15), 1)
        out += [a.lerp(b, i / count) for i in range(count)]
    return [Vector((a.x * x / X, a.y * y / Y)) for a in out]


def crumpled(p, z, x, y, amount):
    """One crease around the block, bent in and out at random."""
    out = []
    for a in ring(x, y):
        k = 1 - p.random.uniform(0, amount) / a.length
        out.append((a.x * k, a.y * k, z + p.random.uniform(-0.13, 0.13)))
    return out


def level(points, z):
    return [(a[0], a[1], z) for a in points]


def sheet(p, channel, z0, z1, x, y, floor=None):
    """One squashed car body, bulging out between its two edges. With a floor it is hollow from there up."""
    n = max(round((z1 - z0) / 0.55), 2)
    rings = [level(crumpled(p, 0, x - 0.15, y - 0.15, 0.1), z0)]
    rings += [crumpled(p, z0 + (z1 - z0) * i / n, x, y, 0.3) for i in range(1, n)]
    rings.append(level(crumpled(p, 0, x - 0.12, y - 0.12, 0.08), z1))
    if floor is not None:
        inner = ring(x - 1.1, y - 1.1)
        rings += [level(inner, z1), level(inner, floor)]
    p.loft(channel, flat(), rings)


def wheel(p, place, r=1.75, width=1.35):
    """A worn tire on a bent rim, its axle along the plane's w."""
    a, b = place @ Vector((0, 0, 0)), place @ Vector((0, 0, width))
    tire = [(0, r * 0.6), (0.02, r * 0.84), (0.16, r * 0.97), (0.3, r), (0.7, r), (0.84, r * 0.97), (0.98, r * 0.84), (1, r * 0.6)]
    p.turned("Hardware", a, b, tire, 32)
    for i in range(18):
        m = place @ Matrix.Rotation(math.pi / 9 * i, 4, "Z") @ Matrix.Translation((r * 0.95, 0, width * 0.18))
        p.slab("Hardware", m, [(0, -0.17), (0.17, -0.12), (0.17, 0.12), (0, 0.17)], width * 0.64, 0.05)
    p.turned("Detail", place @ Vector((0, 0, width * 0.7)), place @ Vector((0, 0, width + 0.1)), [(0, r * 0.62), (0.7, r * 0.64), (1, r * 0.56)], 24)
    p.turned("Hardware", place @ Vector((0, 0, width)), place @ Vector((0, 0, width + 0.16)), [(0, r * 0.44), (1, r * 0.4)], 20)
    p.ring_of_bolts(place, r * 0.27, 5, width + 0.14, 0.12)
    p.turned("Detail", place @ Vector((0, 0, width)), place @ Vector((0, 0, width + 0.42)), [(0, 0.2), (0.8, 0.2), (1, 0.12)], 12)


def headlight(p, place, r, lit):
    p.turned("Hardware", place @ Vector((0, 0, -0.5)), place @ Vector((0, 0, 0.42)), [(0, r * 0.7), (0.4, r), (0.9, r), (1, r * 0.86)], 24)
    p.turned("Detail", place @ Vector((0, 0, 0.35)), place @ Vector((0, 0, 0.6)), [(0, r * 0.95), (0.6, r * 0.95), (1, r * 0.78)], 24)
    p.turned("Glow" if lit else "Hardware", place @ Vector((0, 0, 0.5)), place @ Vector((0, 0, 0.7)), [(0, r * 0.74), (0.5, r * 0.7), (1, r * 0.4)], 20)


def body():
    p = Part("Rustbox", SIZE, seed=7)
    sheet(p, "Primary", -4.5, -2.2, X, Y)
    sheet(p, "Secondary", -2.2, -1.2, X - 0.05, Y - 0.05)
    sheet(p, "Primary", -1.2, 1.0, X, Y, floor=-0.5)
    p.slab("Glow", flat(0, 0, -0.55), box(-X + 1.4, -Y + 1.4, X - 1.4, Y - 1.4, 0.5), 0.9, 0.2)
    # The frame: bent angle iron on every edge.
    guards(p, "Detail", X, Y, -4.7, 0.85, 1.15, 0.26)
    for z in (-4.75, 0.3):
        p.band("Hardware", flat(), box(-X, -Y, X, Y, 0.8), -0.16, 0.5, z, 0.55)
    for a in (1, -1):
        for b in (1, -1):
            p.slab("Hardware", flat(a * 4.1, b * 2.8, -5.15), box(-0.9, -0.8, 0.9, 0.8, 0.25), 0.6, 0.12)
    # The nose of the car: grille, one working headlight, a bent bumper and a plate.
    f = front(Y - 0.1, 0, -1.55)
    p.slab("Hardware", f, [(-3.8, -1.0), (3.75, -1.05), (3.85, 0.85), (3.4, 1.1), (-3.5, 1.05), (-3.85, 0.7)], 0.45, 0.14)
    for i in range(8):
        x, lean = -1.5 + i * 0.42, p.random.uniform(-0.08, 0.08)
        p.slab("Detail", f, [(x, -0.72), (x + 0.2, -0.72), (x + 0.2 + lean, 0.72), (x + lean, 0.72)], 0.65, 0.05)
    headlight(p, front(Y + 0.3, 2.65, -1.5), 0.88, True)
    headlight(p, front(Y + 0.25, -2.7, -1.6) @ Matrix.Rotation(0.2, 4, "Y"), 0.84, False)
    q = front(Y - 0.1, 0, -3.45)
    p.slab("Detail", q, [(-5.2, -0.6), (-1.2, -0.42), (0.4, -0.66), (5.1, -0.42), (5.25, 0.35), (0.5, 0.12), (-1.0, 0.42), (-5.0, 0.22)], 1.0, 0.2)
    p.slab("Accent", front(Y + 0.8, 0.9, -3.5) @ Matrix.Rotation(-0.08, 4, "Z"), box(-1.0, -0.42, 1.0, 0.42, 0.1), 0.18, 0.05)
    # The sides: patches and a carry handle.
    for s in (1, -1):
        c = side(s * (X - 0.12), 0, -1.6)
        p.patch("Accent" if s > 0 else "Secondary", c, 0.0, -1.35, 3.6, 1.5, 0.06)
        if s > 0:
            stripes(p, "Hardware", c @ Matrix.Translation((0, -1.35, 0.2)) @ Matrix.Rotation(0.06, 4, "Z"), 2.4, 0.85, 5)
        grab(p, c @ Matrix.Translation((0, 0.55, 0)), 2.6, 1.0, 0.2)
    latch(p, 0, Y + 0.05, 1.0, True, 1.4)
    pins(p, 1.0, -3.95, [(-3.9, -1.6), (1.6, 3.9)], 0.4)
    return p


def lid():
    p = Part("RustboxLid", SIZE, seed=12)
    sheet(p, "Secondary", 1.08, 2.1, X + 0.02, Y + 0.02)
    # The hood, hammered flat.
    rings = [level(crumpled(p, 0, X - 0.2, Y - 0.2, 0.1), 2.0), crumpled(p, 2.55, X - 0.45, Y - 0.45, 0.2), crumpled(p, 2.8, X - 1.1, Y - 1.05, 0.2)]
    p.loft("Primary", flat(), rings)
    guards(p, "Detail", X, Y, 1.15, 2.45, 1.15, 0.26, False)
    p.band("Hardware", flat(), box(-X, -Y, X, Y, 0.8), -0.16, 0.5, 1.08, 0.5)
    for x in (-2.6, 0, 2.6):
        p.slab("Hardware", flat(x, 0, 0.75), box(-0.3, -2.3, 0.3, 2.3, 0.1), 0.5, 0.08)
    # The spare tire, strapped down.
    wheel(p, flat(1.3, 0.0, 2.55), 2.05, 1.15)
    p.patch("Accent", flat(-3.0, 0.7, 2.75), 0, 0, 1.8, 1.3, 0.3)
    p.horn("Detail", [(-3.6, -1.6, 2.4), (-3.4, -1.6, 3.3), (-2.0, -1.6, 3.3), (-1.8, -1.6, 2.4)], [0.18], 10)
    latch(p, 0, Y + 0.05, 1.0, False, 1.4)
    pins(p, 1.0, -3.95, [(-1.5, 1.5)], 0.4)
    return p
