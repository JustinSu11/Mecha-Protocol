"""Rustbox: a car crushed into a cube, strapped shut. It mostly holds Junk parts, so it is scrap itself. The top bends open."""

import math

from mathutils import Matrix, Vector

from kit.crate import flat, front, pins, side, strap, stripes
from kit.kit import Part, box

SIZE = (12.0, 10.0, 11.0)
LOOK = ("#9a4f2b", "#5d8a86", "#e0a63a", "#ffc46b", "#2a2623", "#9c958a")
OPEN = ("turn", (0, -3.7, 1.3), (1, 0, 0), 70)
X, Y = 5.0, 3.9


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
    rings = [level(crumpled(p, 0, x - 0.35, y - 0.35, 0.2), z0)]
    rings += [crumpled(p, z0 + (z1 - z0) * i / n, x, y, 0.62) for i in range(1, n)]
    rings.append(level(crumpled(p, 0, x - 0.3, y - 0.3, 0.15), z1))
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
    sheet(p, "Detail", -4.9, -4.0, X - 0.2, Y - 0.2)
    sheet(p, "Primary", -4.0, -2.1, X, Y)
    sheet(p, "Secondary", -2.1, -0.9, X - 0.1, Y - 0.05)
    sheet(p, "Primary", -0.9, 1.0, X, Y, floor=-0.4)
    p.slab("Glow", flat(0, 0, -0.45), box(-X + 1.4, -Y + 1.4, X - 1.4, Y - 1.4, 0.5), 0.9, 0.2)
    # The nose of the car, flattened onto the front: grille, one working headlight and a bent bumper.
    f = front(Y - 0.1, 0, -1.15)
    p.slab("Hardware", f, [(-4.3, -1.0), (4.0, -1.15), (4.35, 0.75), (3.6, 1.1), (-3.8, 0.95), (-4.4, 0.6)], 0.42, 0.14)
    for i in range(9):
        lean = p.random.uniform(-0.1, 0.1)
        x = -1.7 + i * 0.42
        p.slab("Detail", f, [(x, -0.72), (x + 0.2, -0.72), (x + 0.2 + lean, 0.66), (x + lean, 0.66)], 0.62, 0.05)
    headlight(p, front(Y + 0.3, 2.95, -1.1), 0.88, True)
    headlight(p, front(Y + 0.25, -3.05, -1.25) @ Matrix.Rotation(0.22, 4, "Y"), 0.82, False)
    q = front(Y - 0.15, 0, -2.85)
    p.slab("Detail", q, [(-4.9, -0.65), (-1.2, -0.35), (0.4, -0.75), (4.8, -0.35), (5.0, 0.35), (0.5, 0.05), (-1.0, 0.45), (-4.7, 0.2)], 1.05, 0.2)
    p.slab("Accent", front(Y + 0.8, 0.9, -2.95) @ Matrix.Rotation(-0.13, 4, "Z"), box(-1.0, -0.42, 1.0, 0.42, 0.1), 0.16, 0.05)
    # What sticks out of the sides: a leaf spring, a door panel, an exhaust and a gear.
    s = side(X - 0.35, 0, 0)
    p.patch("Accent", s @ Matrix.Translation((0, 0, 0.3)), -0.2, -2.9, 3.6, 1.7, 0.1)
    stripes(p, "Hardware", s @ Matrix.Translation((-0.2, -2.9, 0.5)) @ Matrix.Rotation(0.1, 4, "Z"), 2.4, 0.9, 5)
    p.patch("Secondary", s @ Matrix.Translation((0, 0, 0.25)), 1.4, 0.0, 2.2, 1.4, -0.2, welded=True)
    p.horn("Hardware", [(X - 0.8, -1.9, -0.6), (X + 0.3, -1.9, -0.7), (X + 0.75, -1.9, -0.1), (X + 0.8, -1.95, 0.9)], [0.4, 0.4, 0.36], 14)
    p.turned("Detail", (X + 0.8, -1.95, 0.7), (X + 0.82, -1.97, 1.7), [(0, 0.4), (0.1, 0.52), (0.9, 0.52), (1, 0.44)], 16)
    t = side(-X + 0.3, 0.4, -1.4)
    p.turned("Detail", t @ Vector((0, 0, 0)), t @ Vector((0, 0, 0.6)), [(0, 1.1), (0.8, 1.1), (1, 0.95)], 24)
    for i in range(12):
        p.slab("Detail", t @ Matrix.Rotation(math.pi / 6 * i, 4, "Z") @ Matrix.Translation((1.05, 0, 0.05)), box(0, -0.16, 0.34, 0.16, 0.06), 0.45, 0.05)
    p.ring_of_bolts(t, 0.6, 6, 0.6, 0.14)
    # Two steel straps hold the bale. They end under the rim.
    for x in (-2.35, 2.05):
        w = 0.62
        p.slab("Accent", front(Y - 0.05, x, 0.2), box(-w / 2, -0.55, w / 2, 0.75, 0.05), 0.42, 0.08)
        p.bolt(front(Y + 0.35, x, 0.25), 0, 0, 0, 0.16)
        strap(p, "Accent", x, w, [(Y + 0.1, -3.2), (Y - 0.25, -4.75), (-Y + 0.25, -4.75), (-Y + 0.1, 0.8)], 0.16, 0.04)
    pins(p, 1.3, -3.75, [(-3.6, -1.6), (1.6, 3.6)], 0.42)
    return p


def lid():
    p = Part("RustboxLid", SIZE, seed=12)
    sheet(p, "Secondary", 1.08, 2.2, X + 0.05, Y + 0.05)
    # The hood, folded over the top.
    rings = [level(crumpled(p, 0, X - 0.35, Y - 0.35, 0.2), 2.1), crumpled(p, 2.75, X - 0.55, Y - 0.5, 0.5), crumpled(p, 3.15, X - 1.35, Y - 1.2, 0.5)]
    p.loft("Primary", flat(), rings)
    p.slab("Hardware", front(Y - 0.15, 0, 1.65), box(-1.1, -0.95, 1.1, 0.5, 0.2), 0.75, 0.16)
    p.turned("Detail", (0, Y + 0.5, 1.45), (0, Y + 0.85, 1.45), [(0, 0.55), (0.6, 0.55), (1, 0.42)], 20)
    p.slab("Hardware", front(Y + 0.8, 0, 1.45), box(-0.1, -0.3, 0.1, 0.3, 0.04), 0.1, 0.02)
    # The axle and its two wheels still stick out of the top.
    p.turned("Hardware", (-2.9, -0.5, 3.75), (2.8, -0.2, 3.95), [(0, 0.34), (0.42, 0.34), (0.44, 0.75), (0.56, 0.75), (0.58, 0.34), (1, 0.34)], 16)
    wheel(p, Matrix.Translation((2.45, -0.25, 3.85)) @ Matrix.Rotation(math.pi / 2 - 0.05, 4, "Y") @ Matrix.Rotation(0.2, 4, "X"))
    wheel(p, Matrix.Translation((-2.55, -0.55, 3.75)) @ Matrix.Rotation(-math.pi / 2 - 0.12, 4, "Y") @ Matrix.Rotation(-0.24, 4, "X"))
    p.horn("Detail", [(-1.4, 1.6, 2.6), (-1.0, 1.8, 3.7), (0.2, 1.7, 4.0), (1.2, 1.5, 3.4), (1.5, 1.4, 2.6)], [0.2], 10)
    p.patch("Accent", flat(2.6, 1.9, 3.0), 0, 0, 1.7, 1.2, 0.4)
    for x in (-2.6, 0, 2.6):
        p.slab("Hardware", flat(x, 0, 0.75), box(-0.3, -2.5, 0.3, 2.5, 0.1), 0.5, 0.08)
    pins(p, 1.3, -3.75, [(-1.5, 1.5)], 0.42)
    return p
