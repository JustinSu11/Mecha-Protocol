"""Military rotor. An army helicopter's five-blade rotor on a faceted main gearbox with two turbine engines. It stands on the mech (-z)"""

from kit.tier_military import *  # noqa: F403
from parts.JunkWing import game

GRADE = "Military"
MESHES = meshes({"Primary.Fan": [("fan", None), ("keepfan", None)]})
MESHES.pop("Glow")
# How many triangles the model has that every mech carries.
PLAIN = 14000

BLADES = 5
# The height of the blades.
HIGH = 4.6
P3 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))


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


def zring(q, ch, z0, z1, r0, r1, c=0.16, sides=40):
    """A thick ring around the mast."""
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def post(q, ch, a, z0, z1, r, sides=20, c=0.14):
    """A round post up the z axis with chamfered ends."""
    h = z1 - z0
    a = Vector((a[0], a[1], 0))
    spun(q, ch, a + Vector((0, 0, z0)), a + Vector((0, 0, z1)), [(0, r - c), (c / h, r), (1 - c / h, r), (1, r - c)], sides)


def rod(q, a, b, r, ch="Detail"):
    """A control rod with a ball joint at each end."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    spun(q, ch, a, b, [(0, r), (1, r)], 10)
    spun(q, "Hardware", a.lerp(b, 0.42), a.lerp(b, 0.58), [(0, r * 1.2), (0.15, r * 1.75), (0.85, r * 1.75), (1, r * 1.2)], 6)
    for e, k in ((a, 1), (b, -1)):
        bmesh.ops.create_icosphere(q.mesh["Hardware"], subdivisions=2, radius=r * 2.1, matrix=Matrix.Translation(e))
        spun(q, "Accent", e + d * k * r * 1.6, e + d * k * r * 3.2, [(0, r * 1.5), (1, r * 1.2)], 10)


# Aerofoil: (part of the chord from the front, upper side, lower side)
FOIL = (
    (0, 0, 0),
    (0.025, 0.42, -0.34),
    (0.09, 0.72, -0.55),
    (0.2, 0.95, -0.66),
    (0.32, 1, -0.64),
    (0.48, 0.88, -0.52),
    (0.66, 0.6, -0.34),
    (0.83, 0.32, -0.18),
    (1, 0.06, -0.05),
)


def section(x, chord, thick, twist, aft=0.0, drop=0.0, u0=0.0, u1=1.0, grow=0.0):
    """One ring of the blade at `x` along it, from `u0` to `u1` of the chord. The front of the blade is +y."""
    at = lambda u, i: (
        FOIL[0][i]
        if u <= 0
        else next(a[i] + (b[i] - a[i]) * (u - a[0]) / (b[0] - a[0]) for a, b in zip(FOIL, FOIL[1:]) if a[0] <= u <= b[0])
    )
    us = sorted({u0, u1, *[f[0] for f in FOIL if u0 < f[0] < u1]})
    pts = [(u, at(u, 1) * thick + grow) for u in us] + [
        (u, at(u, 2) * thick - grow) for u in reversed(us) if at(u, 1) - at(u, 2) > 0.001 or grow
    ]
    c, s = math.cos(twist), math.sin(twist)
    out = []
    for u, z in pts:
        y = (0.32 - u) * chord + (grow if u == u0 == 0 else 0)
        out.append((x, y * c - z * s - aft, y * s + z * c + drop))
    return out


# Where the blade is along its length: (x, chord, thickness, twist, how far the tip is swept back)
WHERE = (
    (10.4, 6.4, 0.75, 0.17, 0),
    (12.4, 7.6, 0.72, 0.16, 0),
    (19, 7.6, 0.62, 0.11, 0),
    (25.6, 7.6, 0.52, 0.065, 0),
    (27.4, 6.9, 0.45, 0.05, 0.9),
    (29.4, 4.9, 0.3, 0.035, 2.9),
)


def where(x):
    for a, b in zip(WHERE, WHERE[1:]):
        if a[0] <= x <= b[0]:
            k = (x - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * k for i in range(1, 5)]
    return list(WHERE[-1][1:] if x > WHERE[-1][0] else WHERE[0][1:])


def span(q, ch, x0, x1, u0=0.0, u1=1.0, grow=0.0, drop=0.0):
    """A stretch of the blade, or a skin on top of it."""
    xs = sorted({x0, x1, *[w[0] for w in WHERE if x0 < w[0] < x1], *[x0 + (x1 - x0) * i / 4 for i in range(1, 4)]})
    q.loft(ch, FLAT, [section(x, *where(x), drop=drop, u0=u0, u1=u1, grow=grow) for x in xs])


def top(x, u):
    """A point on the upper skin and the way out of it."""
    chord, thick, twist, aft = where(x)
    ring_ = section(x, chord, thick, twist, aft, 0, max(0, u - 0.01), u + 0.01)
    a, b = Vector(ring_[0]), Vector(ring_[1])
    n = Vector((0, -math.sin(twist), math.cos(twist)))
    return (a + b) / 2, n


def on_top(x, u, lift=0.0):
    at, n = top(x, u)
    return FR(at + n * lift, n, (0, math.cos(where(x)[2]), math.sin(where(x)[2])))


def blade(q, marks, number):
    """One blade and everything out from the hub, built along +x."""
    z = HIGH
    X3 = lambda x, y, zz=0: Vector((x, y, z + zz))
    # the elastomeric bearing: a stack of rubber and steel
    spun(q, "Hardware", X3(3.0, 0), X3(5.6, 0), [(0, 0.9), (1, 0.9)], 16)
    for i in range(5):
        x = 3.4 + i * 0.42
        r = 1.45 - i * 0.07
        spun(q, "Detail" if i % 2 == 0 else "Hardware", X3(x, 0), X3(x + 0.34, 0), [(0, r - 0.1), (0.25, r), (0.75, r), (1, r - 0.1)], 18)
    # the flap hinge: a fork with its pin across
    for s in (-1, 1):
        q.slab(
            "Secondary",
            frame(X3(0, 0, s * 1.25), X, Y),
            [(2.2, -1.5), (5.4, -1.3), (6.4, -0.8), (6.4, 0.8), (5.4, 1.3), (2.2, 1.5)],
            0.5,
            0.14,
            both=True,
        )
    lug(q, X3(5.9, -1.7), X3(5.9, 1.7), 0.75)
    # the sleeve that turns the blade
    spun(
        q,
        "Secondary",
        X3(6.3, 0),
        X3(10.3, 0),
        [(0, 0.95), (0.04, 1.3), (0.2, 1.3), (0.24, 1.08), (0.72, 1.08), (0.76, 1.35), (0.96, 1.35), (1, 1.1)],
        20,
    )
    for x in (7.5, 8.2, 8.9):
        spun(q, "Detail", X3(x, 0), X3(x + 0.22, 0), [(0, 1.1), (0.3, 1.24), (0.7, 1.24), (1, 1.1)], 20)
    for x, r in ((6.7, 1.34), (9.95, 1.38)):
        for i in range(8):
            a = TAU * i / 8 + 0.2
            flush(q, FR(X3(x, math.cos(a) * r, math.sin(a) * r), (0, math.cos(a), math.sin(a)), (1, 0, 0)), 0, 0, 0, 0.15)
    # pitch horn to the front, and its link down to the swash plate
    q.slab("Primary", frame(X3(0, 0, -0.35), X, Y), [(6.5, 0.7), (7.9, 0.7), (6.6, 3.1), (5.6, 3.1)], 0.7, 0.14)
    lug(q, X3(6.05, 2.75, -0.6), X3(6.05, 2.75, 0.6), 0.45)
    # lead-lag damper behind: hub to sleeve
    q.piston(X3(2.6, -3.0, 0.2), X3(8.6, -1.9, 0.2), 0.62, 0.4)
    for at in (X3(2.6, -3.0, 0.2), X3(8.6, -1.9, 0.2)):
        lug(q, at - Vector((0, 0, 0.65)), at + Vector((0, 0, 0.65)), 0.55)
    q.slab("Secondary", frame(X3(0, 0, -0.1), X, Y), [(1.6, -3.5), (3.2, -3.5), (3.6, -1.0), (1.6, -1.0)], 0.6, 0.12)
    q.slab("Secondary", frame(X3(0, 0, -0.1), X, Y), [(8.0, -2.3), (9.3, -2.2), (9.5, -0.9), (7.8, -0.9)], 0.6, 0.12)
    hose_pts = [X3(3.2, -1.0, 1.8), X3(6.0, -2.0, 1.9), X3(9.0, -1.0, 1.7), X3(11.0, -1.6, 1.0)]
    braid(q, hose_pts, 0.13, "Accent", "Hardware")
    # the blade itself
    with q.placed(Matrix.Translation((0, 0, z))), marks.placed(Matrix.Translation((0, 0, z))):
        span(marks, "Primary", 10.6, 29.4)
        # steel strip on the leading edge
        span(marks, "Detail", 12.6, 27.0, 0.0, 0.14, 0.27)
        span(marks, "Hardware", 27.0, 29.45, 0.0, 0.2, 0.29)
        # bone white and dark tip bands
        span(marks, "Accent", 25.3, 26.5, 0.14, 1.0, 0.27)
        span(marks, "Secondary", 27.6, 29.45, 0.2, 1.0, 0.27)
        # the armoured root: two steps of plate around the foot of the blade
        span(q, "Secondary", 10.3, 13.4, 0.0, 0.92, 0.34)
        span(q, "Primary", 10.5, 12.0, 0.04, 0.8, 0.62)
        # spar cover: panels with exact gaps
        for x0, x1 in ((13.8, 17.4), (17.7, 21.3), (21.6, 25.0)):
            span(q, "Secondary", x0, x1, 0.2, 0.44, 0.1)
            for x in (x0 + 0.45, (x0 + x1) / 2, x1 - 0.45):
                for u in (0.235, 0.405):
                    flush(q, on_top(x, u, 0.1), 0, 0, 0, 0.14)
        for x in (10.9, 11.7, 12.9):
            for u in (0.12, 0.34, 0.56, 0.74):
                flush(q, on_top(x, u, 0.6 if x < 12 else 0.32), 0, 0, 0, 0.2)
        # trim tabs behind
        for x in (16.0, 19.0, 22.0):
            chord, thick, twist, aft = where(x)
            te = Vector(section(x, chord, thick, twist, aft)[len([f for f in FOIL]) - 1])
            q.slab("Detail", frame(te + Vector((-1.2, 0.2, -0.06)), X, Y), [(0, -0.75), (2.4, -0.75), (2.6, 0.2), (-0.2, 0.2)], 0.14, 0.04)
        stencil(marks, on_top(15.6, 0.68, 0.4), "0" + str(number), 1.5)
        chevrons(marks, on_top(23.4, 0.66, 0.4), 3, 1.3)
    # tip cap and its light housing
    chord, thick, twist, aft = where(29.4)
    spun(q, "Detail", Vector((29.3, -aft + 0.9, z)), Vector((29.7, -aft + 0.6, z)), [(0, 0.3), (0.7, 0.26), (1, 0.1)], 10)


def turbine(p, marks, s):
    """A turboshaft engine beside the gearbox, its dust filter in front and its exhaust behind."""
    x, z = s * 7.4, -6.3
    A = lambda y, dx=0, dz=0: Vector((x + dx, y, z + dz))
    spun(
        p,
        "Primary",
        A(-3.6),
        A(3.4),
        [(0, 1.7), (0.03, 1.95), (0.3, 1.95), (0.32, 2.15), (0.5, 2.15), (0.52, 1.9), (0.93, 1.9), (1, 1.6)],
        24,
    )
    for y in (-2.9, -1.0, 2.0):
        spun(p, "Secondary", A(y), A(y + 0.45), [(0, 2.0), (0.2, 2.2), (0.8, 2.2), (1, 2.0)], 24)
    for i in range(8):
        a = TAU * i / 8 + 0.4
        flush(marks, FR(A(-0.3, math.cos(a) * 2.15, math.sin(a) * 2.15), (math.cos(a), 0, math.sin(a)), Y), 0, 0, 0, 0.17)
    # intake: the dust filter like a mushroom, with slots all round
    spun(p, "Hardware", A(3.3), A(4.6), [(0, 1.25), (1, 1.25)], 20)
    for i in range(14):
        a = TAU * i / 14
        e = Vector((math.cos(a), 0, math.sin(a)))
        p.slab("Detail", FR(A(4.0) + e * 1.3, e, Y), box(-0.14, -0.6, 0.14, 0.6, 0.06), 0.35, 0.05)
    spun(p, "Secondary", A(4.5), A(6.6), [(0, 1.5), (0.1, 1.85), (0.45, 1.8), (0.75, 1.3), (1, 0.35)], 24)
    # a sand screen: ribs over the dome, and a band round its foot
    for i in range(10):
        a = TAU * i / 10
        e = Vector((math.cos(a), 0, math.sin(a)))
        pipe(p, "Detail", [A(4.75) + e * 1.88, A(5.45) + e * 1.78, A(6.1) + e * 1.28, A(6.62) + e * 0.35], 0.11, 5, 2)
    spun(p, "Hardware", A(4.6), A(4.95), [(0, 1.85), (0.2, 2.02), (0.8, 2.02), (1, 1.9)], 24)
    spun(p, "Detail", A(6.5), A(6.95), [(0, 0.55), (0.6, 0.5), (1, 0.2)], 12)
    # exhaust pipe turned outwards, heat stained steel
    pts = [A(-3.4), A(-4.8, s * 0.2), A(-6.0, s * 1.2), A(-6.4, s * 2.0)]
    pipe(p, "Detail", pts, 1.3, 20, 5)
    spun(p, "Hardware", A(-6.35, s * 1.9), A(-6.55, s * 2.35), [(0, 1.45), (0.5, 1.55), (1, 1.4)], 20)
    spun(p, "Hardware", A(-6.45, s * 2.1), A(-6.62, s * 2.45), [(0, 1.05), (1, 1.0)], 20)
    # its drive shaft into the gearbox, and two saddles that carry it
    lug(p, A(0.4, -s * 3.2, 0.2), A(0.4, -s * 1.8, 0.2), 1.1)
    for y in (-2.0, 2.6):
        p.slab("Hardware", frame(Vector((x, y, -9.0)), X, Z), [(-1.6, 0), (1.6, 0), (1.2, 1.3), (-1.2, 1.3)], 0.6, 0.1, both=True)
        p.slab("Secondary", frame(Vector((s * 5.6, y, -9.0)), X, Y), box(-2.6, -0.55, 2.6, 0.55, 0.2), 0.5, 0.1)
    fitting(p, A(2.8, 0, 1.9), (0, -0.3, 1), 0.28, "Accent")
    braid(p, [A(2.8, 0, 2.2), A(1.6, -s * 1.0, 3.1), Vector((s * 4.0, 0.8, -3.0))], 0.2, "Accent")


def build():
    b = Remake("MilitaryRotor", (60, 60, 20), COL, MESHES)
    look(b, **LOOK)
    p = b.main
    marks = b.node("keep", soft=0)
    p.bevel = 0.05
    up = lambda a: (math.cos(a), math.sin(a), 0)
    # ---- the mounting foot, on the 10 stud cube
    p.slab("Secondary", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.3), 0.8, 0.2)
    p.slab("Hardware", frame((0, 0, -9.3), X, Y), box(-4.6, -4.6, 4.6, 4.6, 1.2), 0.5, 0.1)
    for s in (-1, 1):
        row(p, frame((0, 0, -9.2), X, Y), (s * 4.45, -3.4), (s * 4.45, 3.4), 0, 5, 0.28)
        row(p, frame((0, 0, -9.2), X, Y), (-3.4, s * 4.45), (3.4, s * 4.45), 0, 5, 0.28)

    # ---- the main gearbox: eight faces
    def octa(z, r, c=0.72):
        return [
            (x * r, y * r, z)
            for x, y in (
                (1, c * 0.6),
                (c * 0.6, 1),
                (-c * 0.6, 1),
                (-1, c * 0.6),
                (-1, -c * 0.6),
                (-c * 0.6, -1),
                (c * 0.6, -1),
                (1, -c * 0.6),
            )
        ]

    p.loft("Primary", FLAT, [octa(-9.0, 3.9), octa(-8.3, 4.5), octa(-4.6, 4.5), octa(-3.0, 3.4)])
    p.loft("Hardware", FLAT, [octa(-7.0, 4.66), octa(-6.55, 4.66)])
    post(p, "Secondary", (0, 0), -3.2, -2.3, 3.5, 32)
    boltring(p, (0, 0, -2.25), X, Y, 3.0, 14, 0.24)
    post(p, "Hardware", (0, 0), -2.4, -1.6, 2.5, 32)
    for k in (0, 1):  # front and back: ribbed covers with quick latches
        a = math.pi / 2 + k * math.pi
        f = FR(P3(a, 4.5, -6.4), up(a), Z)
        ribbed(p, f, 4.6, 3.6, "Secondary", 0.45, 4)
        for u in (-1.5, 1.5):
            latch(p, f @ Matrix.Translation((u, 1.75, 0.05)), 0.7)
        g = FR(P3(a, 3.95, -3.8), Vector(up(a)) * 1.6 + Vector((0, 0, 1.1)), Z)
        stencil(marks, g, "M-05" if k == 0 else "A-2", 0.85, 0.08)
    for i in range(4):  # cooling fins on the four corners
        a = math.pi / 4 + i * math.pi / 2
        t = P3(a + math.pi / 2, 1)
        for j in range(7):
            z = -8.3 + j * 0.58
            p.slab("Detail", frame(P3(a, 3.6, z), up(a), t), [(0, -1.5), (1.5, -1.25), (1.5, 1.25), (0, 1.5)], 0.24, 0.07)
        for u in (-1.6, 1.6):
            q = P3(a, 3.9) + t * u
            post(p, "Hardware", (q.x, q.y), -8.6, -3.8, 0.24, 8)
    for s in (-1, 1):
        turbine(p, marks, s)
    eye(p, Vector((2.7, 2.7, -3.2)), (0.3, 0.3, 1), 0.8, (1, -1, 0))
    eye(p, Vector((-2.7, -2.7, -3.2)), (-0.3, -0.3, 1), 0.8, (1, -1, 0))
    # oil cooler on the back, with its slats
    p.slab("Secondary", FR((0, -5.0, -3.6), (0, -1, 0.45), Z), box(-2.3, -1.1, 2.3, 1.1, 0.4), 0.7, 0.15)
    for i in range(7):
        p.slab("Hardware", FR((-1.8 + i * 0.6, -5.66, -3.3), (0, -1, 0.45), Z), box(-0.14, -0.85, 0.14, 0.85, 0.06), 0.16, 0.04)
    # ---- swash plate: the lower ring stands still on three hydraulic jacks
    zring(p, "Secondary", -0.7, 0.05, 2.0, 4.0, 0.18)
    zring(p, "Detail", -0.55, -0.1, 3.9, 4.15, 0.08)
    for i in range(3):
        a = math.pi / 2 + TAU * i / 3 + 0.5
        p.piston(P3(a, 4.0, -3.6), P3(a, 3.5, -0.55), 0.55, 0.4)
        lug(p, P3(a, 4.0, -3.7) - P3(a + math.pi / 2, 0.7), P3(a, 4.0, -3.7) + P3(a + math.pi / 2, 0.7), 0.5)
        p.slab("Hardware", frame(P3(a, 3.0, -3.9), P3(a, 1), Z), box(0, -0.5, 1.4, 0.7, 0.2), 0.45, 0.1, both=True)
    # scissors link that keeps the lower ring from turning
    for a0, z0, z1 in ((-math.pi / 2, -2.6, -1.5), (-math.pi / 2, -0.4, -1.5)):
        p.slab(
            "Primary",
            frame(P3(a0, 3.6, 0), P3(a0, 1), Z),
            [(-0.2, z0 - 0.35), (1.1, z1 - 0.25), (1.1, z1 + 0.25), (-0.2, z0 + 0.35)],
            0.5,
            0.1,
            both=True,
        )
    lug(p, P3(-math.pi / 2, 4.6, -1.5) - Vector((0.6, 0, 0)), P3(-math.pi / 2, 4.6, -1.5) + Vector((0.6, 0, 0)), 0.42)

    # ======== everything below spins ========
    f = b.node("fan", soft=0)
    fm = b.node("keepfan", soft=0)  # numbers, chevrons and chips, which the plain model keeps
    post(f, "Hardware", (0, 0), -2.0, 6.0, 1.55, 28)
    for z in (-1.3, 1.5, 2.2):
        post(f, "Detail", (0, 0), z, z + 0.3, 1.85, 28)
    # the turning ring of the swash plate
    zring(f, "Primary", 0.2, 0.85, 1.6, 3.9, 0.16)
    zring(f, "Hardware", 0.08, 0.22, 2.2, 3.6, 0.04)
    boltring(f, (0, 0, 0.88), X, Y, 2.4, 10, 0.18)
    for i in range(BLADES):
        a = TAU * i / BLADES
        place = Matrix.Rotation(a, 4, "Z")
        horn_ = place @ Vector((6.05, 2.75, HIGH - 0.6))
        low = place @ Vector((3.7, 2.45, 0.6))
        rod(f, low, horn_, 0.26)
        with f.placed(place), fm.placed(place):
            f.slab("Secondary", frame((0, 0, 0.25), X, Y), [(2.6, 1.3), (4.2, 1.9), (4.2, 3.0), (3.2, 3.0), (1.8, 2.0)], 0.55, 0.12)
            blade(f, fm, i + 1)

    # the hub: two thick star plates, one arm for each blade
    def star(r0, r1, w):
        out = []
        for i in range(BLADES):
            a = TAU * i / BLADES
            for da, r in ((-w / r1, r1), (w / r1, r1), (math.pi / BLADES, r0)):
                out.append((math.cos(a + da) * r, math.sin(a + da) * r))
        return out

    f.slab("Primary", frame((0, 0, HIGH - 1.85), X, Y), star(2.7, 4.3, 1.25), 0.65, 0.18, both=True)
    f.slab("Primary", frame((0, 0, HIGH + 1.2), X, Y), star(2.7, 4.3, 1.25), 0.65, 0.18, both=True)
    post(f, "Secondary", (0, 0), HIGH - 1.3, HIGH + 1.3, 2.7, 32)
    for i in range(BLADES):
        a = TAU * i / BLADES
        for r, da in ((3.6, -0.2), (3.6, 0.2), (2.4, 0)):
            boltring(f, (math.cos(a + da) * r, math.sin(a + da) * r, HIGH + 1.85), X, Y, 0, 1, 0.3)
    zring(f, "Accent", HIGH + 1.8, HIGH + 2.1, 1.7, 2.1, 0.06, 32)
    # vibration absorber: an arm between every two blades, with a weight that hangs on it
    for i in range(BLADES):
        a = TAU * (i + 0.5) / BLADES
        f.slab(
            "Secondary",
            frame((0, 0, HIGH + 1.9), P3(a, 1), P3(a + math.pi / 2, 1)),
            [(1.4, -0.85), (4.6, -0.45), (4.6, 0.45), (1.4, 0.85)],
            0.45,
            0.12,
        )
        c = P3(a, 4.9)
        post(f, "Hardware", (c.x, c.y), HIGH + 1.55, HIGH + 2.75, 0.85, 20, 0.2)
        post(f, "Detail", (c.x, c.y), HIGH + 2.7, HIGH + 2.95, 0.5, 12, 0.08)
    # the cap on top of the mast, faceted, with its lifting eye
    spun(f, "Primary", (0, 0, HIGH + 2.0), (0, 0, HIGH + 3.7), [(0, 2.05), (0.15, 2.2), (0.55, 1.95), (0.9, 1.2), (1, 0.7)], 16)
    for i in range(8):
        a = TAU * i / 8
        flush(f, FR(P3(a, 2.15, HIGH + 2.45), up(a), Z), 0, 0, 0, 0.18)
    eye(f, Vector((0, 0, HIGH + 3.6)), (0, 0, 1), 0.9, (1, 0, 0))
    balance(b, "fan")
    return game(b, light={"Secondary": 0.6, "Detail": 0.8, "*": 0.85}, spin=(0, 0), specks=1.6)
