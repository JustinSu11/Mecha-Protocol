"""Riot rotor. A police riot vehicle that flies: four broad black blades with yellow and black tips on a jointed rotor head under a
square mesh lid, and a gearbox behind hinged mesh guards, slanted shield plates and a ram bar. It stands on the mech (-z)."""

from kit.tier_riot import *  # noqa: F403
from parts.JunkWing import dome, game
from parts.MilitaryRotor import post, rod, section, zring

GRADE = "Riot"
MESHES = meshes({"Primary.Fan": [("fan", None), ("keepfan", None)]})
MESHES.pop("Glow")
# How many triangles the model has that every mech carries.
PLAIN = 14000

# The height of the blades.
HIGH = 4.0
P3 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))
# Where the blade is along its length: (x, chord, thickness, twist, sweep back). Broad and straight, with the back corner cut off.
WHERE = ((10.2, 8.2, 0.85, 0.16, 0), (13, 9.2, 0.8, 0.15, 0), (26.6, 9.2, 0.6, 0.07, 0), (29.5, 6.2, 0.45, 0.05, -0.7))


_spun = spun


def spun(p, ch, a, b, prof, sides=10):
    _spun(p, ch, a, b, prof, min(sides, 10))


def lug(p, a, b, r):
    """The kit's joint as one drum: all its caps and bolts don't show on a mast this size."""
    spun(p, "Hardware", a, b, [(0, r * 0.7), (0.1, r), (0.9, r), (1, r * 0.7)], 8)


def braid(q, pts, r, c1="Red", ch="Detail"):
    pipe(q, ch, pts, r, 5, 2)


def boltring(q, at, u, v, r, n, size=0.26, turn=0.0, ch="Detail"):
    """Nothing: heads this small are no part of the plain model."""


def where(x):
    for a, b in zip(WHERE, WHERE[1:]):
        if a[0] <= x <= b[0]:
            k = (x - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * k for i in range(1, 5)]
    return list(WHERE[-1][1:] if x > WHERE[-1][0] else WHERE[0][1:])


def span(q, ch, x0, x1, u0=0.0, u1=1.0, grow=0.0):
    """A stretch of the blade, or a skin on top of it."""
    xs = sorted({x0, x1, *[w[0] for w in WHERE if x0 < w[0] < x1], *[x0 + (x1 - x0) * i / 3 for i in range(1, 3)]})
    q.loft(ch, FLAT, [section(x, *where(x), u0=u0, u1=u1, grow=grow) for x in xs])


def top(x, u, lift=0.0):
    """A point on the upper skin of the blade."""
    chord, thick, twist, aft = where(x)
    a = Vector(section(x, chord, thick, twist, aft, 0, max(0, u - 0.004), u + 0.004)[0])
    return a + Vector((0, -math.sin(twist), math.cos(twist))) * lift


def band(q, ch, x0, x1, slant, u0=0.03, u1=0.97, lift=0.09):
    """A slanted band of paint on top of the blade: x0 to x1 at the front, shifted out by `slant` at the back."""
    rings = []
    for i in range(7):
        u = u0 + (u1 - u0) * i / 6
        k = slant * (u - u0) / (u1 - u0)
        a, b = top(x0 + k, u), top(x1 + k, u)
        up = Vector((0, 0, lift))
        rings.append([tuple(a - up), tuple(b - up), tuple(b + up), tuple(a + up)])
    q.loft(ch, FLAT, rings)


def on_top(x, u, lift=0.0):
    twist = where(x)[2]
    return face(top(x, u, lift) + Vector((0, 0, HIGH)), X, (0, math.cos(twist), math.sin(twist)), (0, -math.sin(twist), math.cos(twist)))


def blade(q, marks):
    """One blade and everything out from the hub, built along +x."""
    z = HIGH
    X3 = lambda x, y, zz=0: Vector((x, y, z + zz))
    # the flap hinge: a fork with its pin across, and the bearing stack
    spun(q, "Hardware", X3(2.8, 0), X3(6.2, 0), [(0, 1.0), (1, 1.0)], 14)
    for i in range(4):
        x, r = 3.3 + i * 0.5, 1.45 - i * 0.08
        spun(q, "Detail" if i % 2 == 0 else "Hardware", X3(x, 0), X3(x + 0.4, 0), [(0, r - 0.1), (0.25, r), (0.75, r), (1, r - 0.1)], 16)
    for s in (-1, 1):
        q.slab(
            "Primary",
            frame(X3(0, 0, s * 1.2), X, Y),
            [(2.2, -1.6), (5.4, -1.4), (6.6, -0.8), (6.6, 0.8), (5.4, 1.4), (2.2, 1.6)],
            0.5,
            0.14,
            True,
        )
    lug(q, X3(6.0, -1.8), X3(6.0, 1.8), 0.75)
    # the sleeve that turns the blade, with its collars
    spun(
        q,
        "Secondary",
        X3(6.4, 0),
        X3(10.6, 0),
        [(0, 1.0), (0.05, 1.35), (0.25, 1.35), (0.3, 1.05), (0.7, 1.05), (0.75, 1.4), (0.95, 1.4), (1, 1.1)],
        20,
    )
    for x in (8.0, 8.8):
        spun(q, "Accent", X3(x, 0), X3(x + 0.35, 0), [(0, 1.05), (0.3, 1.25), (0.7, 1.25), (1, 1.05)], 20)
    # pitch horn and lead-lag damper
    q.slab("Hardware", frame(X3(0, 0, -0.35), X, Y), [(6.5, 0.7), (7.9, 0.7), (6.6, 3.2), (5.6, 3.2)], 0.7, 0.14)
    lug(q, X3(6.05, 2.85, -0.6), X3(6.05, 2.85, 0.6), 0.45)
    q.piston(X3(2.6, -3.1, 0.2), X3(9.2, -2.2, 0.2), 0.7, 0.4)
    for at in (X3(2.6, -3.1, 0.2), X3(9.2, -2.2, 0.2)):
        lug(q, at - Vector((0, 0, 0.7)), at + Vector((0, 0, 0.7)), 0.6)
    q.slab("Primary", frame(X3(0, 0, -0.1), X, Y), [(1.6, -3.6), (3.2, -3.6), (3.8, -1.0), (1.6, -1.0)], 0.6, 0.12)
    q.slab("Primary", frame(X3(0, 0, -0.1), X, Y), [(8.6, -2.5), (9.9, -2.4), (10.1, -0.9), (8.4, -0.9)], 0.6, 0.12)
    # a mesh guard over the sleeve and its damper, hinged at the back
    f = face(X3(8.35, -0.55, 1.45), X, Y, Z)
    cage(q, f, 3.6, 4.0, 0.75, 0.85, 0.11, 0.2)
    hinge(q, f, 0, -2.3, 2.2, 0.3, 0.55)
    with q.placed(Matrix.Translation((0, 0, z))):
        with marks.placed(Matrix.Translation((0, 0, z))):
            span(marks, "Primary", 10.6, 29.5)
        # steel strip on the leading edge
        with marks.placed(Matrix.Translation((0, 0, z))):
            span(marks, "Detail", 12.6, 29.45, 0.0, 0.13, 0.27)
        # the white root plate, two steps of it
        span(q, "Secondary", 10.3, 13.6, 0.0, 0.9, 0.34)
        span(q, "Hardware", 10.5, 12.2, 0.05, 0.75, 0.62)
        for x in (10.9, 12.0, 13.1):
            for u in (0.14, 0.4, 0.66):
                f_ = on_top(x, u, 0.64 if x < 12.2 else 0.36)
                dome(marks, f_ @ Vector((0, 0, 0)), f_.to_3x3() @ Vector((0, 0, 1)), 0.36)
        # three slanted shield plates along the spar
        for x0 in (14.6, 17.9, 21.2):
            band(q, "Secondary", x0, x0 + 2.7, 1.1, 0.2, 0.66, 0.14)
            for dx, u in ((0.5, 0.26), (2.2, 0.26), (1.35, 0.6), (3.0, 0.6)):
                f_ = on_top(x0 + dx, u, 0.14)
                dome(marks, f_ @ Vector((0, 0, 0)), f_.to_3x3() @ Vector((0, 0, 1)), 0.34)
        # a yellow ring near the tip that shows from below, too
        with marks.placed(Matrix.Translation((0, 0, z))):
            span(marks, "Accent", 25.6, 26.6, 0.0, 0.99, 0.25)
        with marks.placed(Matrix.Translation((0, 0, z))):
            span(marks, "Secondary", 16.0, 17.2, 0.0, 0.99, 0.25)
        # the tip: yellow and black, slanted
        for i in range(5):
            with marks.placed(Matrix.Translation((0, 0, z))):
                band(marks, "Accent" if i % 2 == 0 else "Hardware", 24.4 + i * 0.82, 25.22 + i * 0.82, 0.95, 0.0, 0.99, 0.3 + 0.005 * i)
    # the tip guard: a short bumper tube in front of the corner
    chord = where(27)[0]
    lead = 0.32 * chord
    rambar(q, [(25.0, lead - 0.4, z), (25.6, lead + 0.75, z), (28.6, lead + 0.75, z), (29.2, lead - 1.4, z)], 0.3, (), 1)
    for x in (16.5, 20.5):
        te = Vector(section(x, *where(x))[len(section(x, *where(x))) // 2])
        q.slab("Detail", frame(te + Vector((-1.2, 0.25, z - 0.06)), X, Y), [(0, -0.8), (2.4, -0.8), (2.6, 0.2), (-0.2, 0.2)], 0.14, 0.04)


def side_guard(q, a, w, h, at_r, z):
    """A hinged mesh guard on one side of the gearbox, facing the angle a."""
    out = P3(a, 1)
    f = face(P3(a, at_r, z), P3(a + math.pi / 2, 1), Z, out)
    q.slab("Primary", f @ Matrix.Translation((0, 0, -0.2)), box(-w / 2, -h / 2, w / 2, h / 2, 0.5), 0.3, 0.08)
    cage(q, f, w - 0.5, h - 0.4, 0.95, 0.9, 0.1, 0.23)
    for s in (-1, 1):
        hinge(q, f, s * w * 0.24, h / 2 + 0.1, 1.5, 0.34, 0.85)


def build():
    b = Remake("RiotRotor", (60, 60, 20), COL, MESHES)
    look(b, **dict(LOOK, Primary=(0.15, 0.62), Secondary=(0.15, 0.55), Accent=(0.2, 0.55)))
    p = b.main
    marks = b.node("keep", soft=0)
    p.bevel = 0.05
    # ---- the mounting foot on the 10 stud cube, with a black and yellow edge
    p.slab("Secondary", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 0.8), 0.9, 0.2)
    p.slab("Hardware", frame((0, 0, -9.2), X, Y), box(-4.5, -4.5, 4.5, 4.5, 0.8), 0.45, 0.1)
    for i in range(4):
        a = i * math.pi / 2
        edge(marks, face(P3(a, 5.02, -9.55), P3(a + math.pi / 2, 1), Z, P3(a, 1)), 8.0, 0.75, 0.0)
    for s in (-1, 1):
        for k in range(5):
            marks.bolt(frame((0, 0, -8.75), X, Y), s * 4.0, -3.6 + 1.8 * k, 0, 0.3, "Detail")
            marks.bolt(frame((0, 0, -8.75), X, Y), -3.6 + 1.8 * k, s * 4.0, 0, 0.3, "Detail")
    # ---- the main gearbox: a square tower with cut corners
    ring4 = lambda z, r, c=0.3: [
        (x * r, y * r, z) for x, y in ((1, 1 - c), (1 - c, 1), (c - 1, 1), (-1, 1 - c), (-1, c - 1), (c - 1, -1), (1 - c, -1), (1, c - 1))
    ]
    p.loft("Primary", FLAT, [ring4(-8.8, 4.6), ring4(-8.3, 5.4), ring4(-3.4, 5.4), ring4(-2.4, 3.6)])
    p.loft("Secondary", FLAT, [ring4(-8.2, 5.56), ring4(-7.6, 5.56)])
    p.loft("Accent", FLAT, [ring4(-4.2, 5.56), ring4(-3.5, 5.56)])
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        marks.bolt(frame(P3(a, 3.5, -2.45), X, Y), 0, 0, 0, 0.45, "Detail")
    # mesh guards in front, behind and on both flanks
    for i in range(4):
        side_guard(p, i * math.pi / 2, 7.2, 5.6, 5.7, -5.9)
    # slanted shield plates on the four corners: a skirt that leans out
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        out = Vector((math.cos(a), math.sin(a), 0.55)).normalized()
        up = Vector((-math.cos(a) * 0.55, -math.sin(a) * 0.55, 1)).normalized()
        f = face(P3(a, 8.7, -6.2), P3(a + math.pi / 2, 1), up, out)
        shield(p, f, 5.6, 6.4, "Secondary", "Primary", 0.5)
        # the stays that hold them
        for z in (-8.0, -4.6):
            pipe(p, "Hardware", [P3(a, 4.6, z), P3(a, 9.2 if z < -6 else 7.8, z)], 0.45, 8, 1)
    # ---- the ram bar across the front, low, with black and yellow sleeves
    rambar(p, [(-6.4, 5.0, -8.3), (-6.4, 10.6, -7.8), (6.4, 10.6, -7.8), (6.4, 5.0, -8.3)], 0.65, (1,), 1)
    rambar(p, [(-4.6, 10.6, -7.8), (-4.6, 10.0, -4.6), (4.6, 10.0, -4.6), (4.6, 10.6, -7.8)], 0.42, (), 1)
    for x in (-4.6, 4.6):
        clampblock(p, (x, 10.6, -7.8), (1, 0, 0), 0.65)
    # exhausts out of the back, and their shield
    for x in (-2.2, 2.2):
        pipe(p, "Detail", [(x, -5.4, -7.4), (x, -8.0, -7.3), (x * 1.5, -9.6, -5.2)], 0.9, 14, 4)
        spun(p, "Hardware", (x * 1.45, -9.45, -5.45), (x * 1.62, -9.95, -4.75), [(0, 1.05), (0.4, 1.18), (1, 1.0)], 16)
    # ---- the gearbox lid, swash plate and its jacks
    post(p, "Secondary", (0, 0), -2.6, -1.8, 3.3, 24)
    boltring(p, (0, 0, -1.75), X, Y, 2.8, 12, 0.26)
    post(p, "Hardware", (0, 0), -2.0, -1.2, 2.3, 24)
    zring(p, "Primary", -0.8, -0.05, 1.9, 4.0, 0.18)
    zring(p, "Accent", -0.62, -0.22, 3.9, 4.18, 0.08)
    for i in range(3):
        a = math.pi / 2 + TAU * i / 3 + 0.5
        p.piston(P3(a, 3.9, -3.2), P3(a, 3.5, -0.65), 0.55, 0.4)
        lug(p, P3(a, 3.9, -3.3) - P3(a + math.pi / 2, 0.7), P3(a, 3.9, -3.3) + P3(a + math.pi / 2, 0.7), 0.5)

    # ======== everything below spins ========
    f = b.node("fan", soft=0)
    fm = b.node("keepfan", soft=0)
    post(f, "Hardware", (0, 0), -1.4, 6.0, 1.5, 24)
    for z in (-1.0, 1.4):
        post(f, "Detail", (0, 0), z, z + 0.35, 1.85, 24)
    zring(f, "Secondary", 0.1, 0.75, 1.6, 3.9, 0.16)
    boltring(f, (0, 0, 0.78), X, Y, 2.5, 8, 0.22)
    for i in range(4):
        place = Matrix.Rotation(i * math.pi / 2, 4, "Z")
        rod(f, place @ Vector((3.7, 2.5, 0.5)), place @ Vector((6.05, 2.85, HIGH - 0.6)), 0.27)
        with f.placed(place), fm.placed(place):
            f.slab("Primary", frame((0, 0, 0.2), X, Y), [(2.6, 1.3), (4.2, 1.9), (4.2, 3.1), (3.2, 3.1), (1.8, 2.0)], 0.55, 0.12)
            blade(f, fm)
    # the hub: two thick square plates on the diagonals
    hub = [(3.9, -1.7), (3.9, 1.7), (1.7, 3.9), (-1.7, 3.9), (-3.9, 1.7), (-3.9, -1.7), (-1.7, -3.9), (1.7, -3.9)]
    f.slab("Secondary", frame((0, 0, HIGH - 1.85), X, Y), hub, 0.65, 0.18, True)
    f.slab("Secondary", frame((0, 0, HIGH + 1.2), X, Y), hub, 0.65, 0.18, True)
    post(f, "Primary", (0, 0), HIGH - 1.3, HIGH + 1.3, 2.6, 24)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        for r in (3.4, 2.3):
            dome(fm, (math.cos(a) * r, math.sin(a) * r, HIGH + 1.85), (0, 0, 1), 0.42)
    # the cap, and the square mesh lid over the head
    spun(f, "Primary", (0, 0, HIGH + 1.8), (0, 0, HIGH + 3.3), [(0, 1.9), (0.4, 1.8), (0.8, 1.2), (1, 0.6)], 16)
    zring(f, "Accent", HIGH + 1.85, HIGH + 2.2, 1.9, 2.25, 0.07, 24)
    lid = face((0, 0, HIGH + 1.9), P3(math.pi / 4, 1), P3(3 * math.pi / 4, 1), Z)
    cage(f, lid, 6.6, 6.6, 2.15, 0.95, 0.12, 0.34)
    for s in (-1, 1):
        hinge(f, lid, s * 1.7, 3.5, 1.5, 0.34, 2.15)
    for i in range(4):
        e = face(lid @ Vector((0, 0, 2.15)), P3(math.pi / 4, 1), P3(3 * math.pi / 4, 1), Z) @ Matrix.Rotation(i * math.pi / 2, 4, "Z")
        edge(fm, e @ Matrix.Translation((0, 3.3, 0.22)), 5.6, 0.55)
    balance(b, "fan")
    return game(b, light={"Primary": 0.6, "Secondary": 0.4, "Accent": 0.65, "Detail": 0.6}, spin=(0, 0), specks=1.6)
