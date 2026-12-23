"""Riot skate leg. A shield plate on the thigh with a shock absorber on each side, a wide boot of white plates and mesh with a tube
ram bar, and a forked truck with two wheels under mudguards. y is forward."""

from kit.tier_riot import *  # noqa: F403

GRADE = "Riot"
PLAIN = 9000
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Hardware.Thigh": [("thigh", ("Hardware", "Detail"))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Accent.Shin": [("shin", ("Accent",))],
    "Hardware.Shin": [("shin", ("Hardware", "Detail"))],
    "Secondary.Foot": [("foot", ("Secondary", "Accent"))],
    "Hardware.Foot": [("foot", ("Hardware", "Detail", "Primary"))],
    "Detail.Wheels1": [("wheels1", None)],
    "Detail.Wheels2": [("wheels2", None)],
}

X_, Y_, Z_ = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, 0, 2)), Vector((0, 0, -14))
RADIUS, REACH, AXLE = 3.8, 4.1, -21.2


def axes(a, b):
    """Up along the piece (from b to a) and square to it, to the front."""
    up = (a - b).normalized()
    front = X_.cross(up)
    return up, front if front.y > 0 else -front


def beam(q, ch, a, b, w0, d0, w1, d1, front):
    rings = []
    for p, w, d in ((a, w0, d0), (b, w1, d1)):
        c = min(w, d) * 0.22
        o = [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]
        rings.append([p + X_ * x + front * y for x, y in o])
    q.loft(ch, F, rings, True)


def piston(q, a, b, r):
    a, b = Vector(a), Vector(b)
    d = b - a
    m = a + d * 0.6
    spun(q, "Hardware", a, m, [(0, r * 0.8), (0.06, r * 1.15), (0.9, r * 1.15), (1, r)], 14)
    spun(q, "Accent", m - d * 0.03, m + d * 0.05, [(0, r * 1.2), (0.2, r * 1.42), (0.8, r * 1.42), (1, r * 1.1)], 14)
    spun(q, "Detail", m, b, [(0, r * 0.62), (1, r * 0.62)], 14)
    for e, u in ((a, -d.normalized()), (b, d.normalized())):
        spun(q, "Detail", e - X_ * r * 1.3, e + X_ * r * 1.3, [(0, r * 0.7), (0.15, r), (0.85, r), (1, r * 0.7)], 10)


def joint(q, at, half, r, n=8):
    lug(q, at - X_ * half, at + X_ * half, r)
    for s in (-1, 1):
        fr = face(at + X_ * s * (half + 0.02), Y_, Z_, (s, 0, 0))
        frame(at + X_ * s * half, Y_, Z_)
        for i in range(n):
            t = TAU * i / n
            q.bolt(fr, math.cos(t) * r * 0.74, math.sin(t) * r * 0.74, 0.05, 0.27, "Detail")
        for x in (0.45, half * 0.55):
            spun(
                q,
                "Accent" if x > 1 else "Secondary",
                at + X_ * s * x,
                at + X_ * s * (x + 0.55),
                [(0, r), (0.2, r * 1.07), (0.8, r * 1.07), (1, r)],
                24,
            )


def thigh(q):
    mid = (HIP + KNEE) / 2
    top = face(Vector((0, 0, 23.7)), X_, Y_, Z_)
    q.slab("Primary", top, box(-5.4, -5.4, 5.4, 5.4, 1.1), 1.3, 0.2)
    q.slab("Hardware", face(Vector((0, 0, 23.3)), X_, Y_, Z_), box(-4.4, -4.4, 4.4, 4.4, 0.8), 0.5, 0.1)
    for s in (-1, 1):
        edge(q, face(Vector((0, s * 5.42, 24.35)), X_, Z_, (0, s, 0)), 8.4, 0.95)
        hexrow(q, face(Vector((s * 5.42, 0, 24.35)), Y_, Z_, (s, 0, 0)), (-3.6, 0), (3.6, 0), 5, 0.02, 0.3)
    joint(q, HIP, 4.4, 2.75)
    for s in (-1, 1):
        f = face(Vector((s * 4.7, 0, 22.0)), Y_, Z_, (s, 0, 0))
        q.slab("Primary", f, [(-3.6, 1.7), (-1.6, -2.4), (1.6, -2.4), (3.6, 1.7)], 0.7, 0.15)
        spun(q, "Detail", HIP + X_ * s * 5.3, HIP + X_ * s * 5.9, [(0, 1.1), (0.6, 1.1), (1, 0.75)], 14)
        hexrow(q, f, (-2.4, 1.0), (2.4, 1.0), 4, 0.7, 0.28)
    beam(q, "Hardware", HIP - Z_ * 1.5, KNEE + Z_ * 1.2, 2.9, 2.6, 2.5, 2.3, Y_)
    for z in (17.5, 13.5, 9.5, 5.6):
        c = Vector((0, 0, z))
        beam(q, "Detail", c + Z_ * 0.4, c - Z_ * 0.4, 3.3, 2.95, 3.3, 2.95, Y_)
    f = face(mid + Y_ * 3.7 + Z_ * 0.2, X_, Z_, Y_)
    shield(q, f, 7.6, 10.6, "Secondary", "Primary", 0.6)
    cage(q, f @ Matrix.Translation((0, 1.0, 0.75)), 4.0, 3.6, 0.45, 0.8, 0.1, 0.22)
    # cheek plates that wrap the front shield round the sides
    for s in (-1, 1):
        n = Vector((s, 0.55, 0)).normalized()
        right = Z_.cross(n).normalized()
        cf = face(Vector((s * 3.9, 2.75, 11.4)), right, Z_, n)
        q.slab("Secondary", cf, box(-1.35, -5.0, 1.35, 5.0, 0.7), 0.45, 0.12)
        edge(q, cf @ Matrix.Translation((0, -4.1, 0)), 2.4, 1.0, 0.47)
        hexrow(q, cf, (0, -2.6), (0, 4.0), 5, 0.45, 0.28)
    # a shock absorber on each side
    for s in (-1, 1):
        a, c = Vector((s * 4.7, 0, 18.0)), Vector((s * 4.7, 0, 5.4))
        spring(q, a.lerp(c, 0.12), a.lerp(c, 0.7), 0.85, 6, 0.28, "Accent", "Hardware")
        piston(q, a, c, 0.62)
        for p in (a, c):
            pipe(q, "Hardware", [p - X_ * s * 2.3, p], 0.65, 10, 1)
            spun(q, "Primary", p - Z_ * 0.7, p + Z_ * 0.7, [(0, 0.8), (0.2, 1.15), (0.8, 1.15), (1, 0.8)], 14)
    cage(q, face(mid - Y_ * 3.7, X_, Z_, -Y_), 5.4, 9.6, 0.9, 1.05, 0.11, 0.24)
    for s in (-1, 1):
        pts = [Vector((s * 1.4, -2.0, 18.6)), Vector((s * 1.8, -3.2, 11.5)), Vector((s * 1.4, -2.0, 4.8))]
        pipe(q, "Detail", pts, 0.45, 8, 3)
        for p in (pts[0], pts[2]):
            spun(q, "Accent", p - Z_ * 0.45, p + Z_ * 0.45, [(0, 0.5), (0.2, 0.72), (0.8, 0.72), (1, 0.5)], 14)


def shin(q):
    joint(q, KNEE, 4.6, 2.55)
    # knee guard
    f = face(Vector((0, 3.45, 1.6)), X_, Z_, Y_)
    shield(q, f, 5.0, 4.6, "Primary", "Secondary", 0.6, False, True)
    for s in (-1, 1):
        pipe(q, "Hardware", [Vector((s * 1.8, 2.0, -0.6)), Vector((s * 1.8, 3.5, 0.6))], 0.5, 8, 1)
    # core, wider downward
    beam(q, "Hardware", Vector((0, 0, 0.5)), Vector((0, 0, -13.0)), 2.1, 2.0, 3.3, 3.0, Y_)
    for z in (-2.6, -6.2, -9.8):
        beam(q, "Detail", Vector((0, 0, z + 0.35)), Vector((0, 0, z - 0.35)), 2.9, 2.7, 3.0, 2.8, Y_)
    # front plate like a boot
    up = Vector((0, -2.7, 10.0)).normalized()
    f = face(Vector((0, 4.35, -7.6)), X_, up, X_.cross(up) if X_.cross(up).y > 0 else -X_.cross(up))
    out = [(-4.6, -5.0), (4.6, -5.0), (4.9, -2.6), (2.9, 5.2), (-2.9, 5.2), (-4.9, -2.6)]
    q.slab("Hardware", f @ Matrix.Translation((0, 0, -0.25)), [(x * 1.07, y * 1.04) for x, y in out], 0.4, 0.08)
    q.slab("Secondary", f, out, 0.7, 0.18)
    q.slab("Primary", f @ Matrix.Translation((0, 0, 0.62)), [(-2.3, -2.6), (2.3, -2.6), (1.5, 3.2), (-1.5, 3.2)], 0.3, 0.08)
    edge(q, f @ Matrix.Translation((0, -4.1, 0)), 8.6, 1.3, 0.72)
    edge(q, f @ Matrix.Translation((0, 4.35, 0)), 4.8, 0.9, 0.72)
    cage(q, f @ Matrix.Translation((0, 0.3, 0.95)), 2.8, 4.4, 0.4, 0.75, 0.1, 0.2)
    for s in (-1, 1):
        hexrow(q, f, (s * 4.1, -2.4), (s * 2.45, 3.6), 5, 0.7, 0.28)
        hinge(q, f, s * 1.5, 5.6, 1.4, 0.34, 0.3)
    rambar(
        q,
        [f @ Vector((-4.8, -0.6, 0.1)), f @ Vector((-4.9, -2.8, 1.5)), f @ Vector((4.9, -2.8, 1.5)), f @ Vector((4.8, -0.6, 0.1))],
        0.45,
        (1,),
    )
    # side plates
    for s in (-1, 1):
        sf = face(Vector((s * 4.0, -0.2, -8.0)), -Y_ * s, Z_, X_ * s)
        side = [(-3.0, 5.0), (2.0, 5.0), (4.6, -4.6), (-4.6, -4.6)]
        if sf.col[0].y < 0:
            side = [(-x, y) for x, y in side][::-1]
        q.slab("Hardware", sf @ Matrix.Translation((0, 0, -0.2)), [(x * 1.07, y * 1.05) for x, y in side], 0.35, 0.08)
        q.slab("Secondary", sf, side, 0.55, 0.15)
        edge(q, sf @ Matrix.Translation((0, -3.75, 0)), 7.6, 1.1, 0.57)
        for x in (-1.9, 1.7):
            hexrow(q, sf, (x * 0.8, 3.9), (x * 1.6, -2.4), 4, 0.55, 0.27)
        cage(q, sf @ Matrix.Translation((0, 0.6, 0.7)), 2.8, 3.4, 0.35, 0.75, 0.1, 0.2)
        for z in (-5.0, -11.0):
            pipe(q, "Hardware", [Vector((s * 2.2, 0, z)), Vector((s * 4.0, 0, z))], 0.55, 8, 1)
    # calf: pistons in mesh
    for s in (-1, 1):
        piston(q, Vector((s * 1.4, -3.7, -1.6)), Vector((s * 1.4, -4.2, -11.8)), 0.8)
        for p in (Vector((s * 1.4, -3.7, -1.6)), Vector((s * 1.4, -4.2, -11.8))):
            pipe(q, "Hardware", [p + Y_ * 2.4, p], 0.55, 8, 1)
    cage(q, face(Vector((0, -4.6, -7.0)), X_, Z_, -Y_), 5.0, 7.6, 0.9, 1.0, 0.11, 0.24)


def foot(q):
    joint(q, ANKLE, 4.1, 2.15, 6)
    beam(q, "Hardware", ANKLE - Z_ * 1.0, Vector((0, 0, -17.4)), 2.4, 1.8, 2.8, 2.0, Y_)
    q.slab("Hardware", face(Vector((0, 0, -17.6)), X_, Y_, Z_), box(-3.6, -2.0, 3.6, 2.0, 0.6), 1.0, 0.2)
    for s in (-1, 1):
        x = s * 3.15
        for t in (-1, 1):
            beam(q, "Hardware", Vector((x, t * 0.9, -17.4)), Vector((x, t * REACH, AXLE)), 0.45, 1.0, 0.4, 0.7, Y_)
            spun(
                q, "Detail", Vector((s * 2.6, t * REACH, AXLE)), Vector((s * 4.0, t * REACH, AXLE)), [(0, 0.95), (0.7, 0.95), (1, 0.6)], 14
            )
            piston(q, Vector((s * 4.1, t * 1.0, -17.2)), Vector((s * 4.1, t * (REACH - 0.3), AXLE + 0.9)), 0.38)
        hexrow(q, face(Vector((s * 3.6, 0, -17.6)), Y_, Z_, (s, 0, 0)), (-1.4, 0), (1.4, 0), 3, 0.05, 0.28)
    # a mudguard over each wheel
    for t in (-1, 1):

        def band(r0, r1, w, ch, a0=30, a1=128):
            rings = []
            for i in range(9):
                a = math.radians(a0 + (a1 - a0) * i / 8)
                c, s_ = math.cos(a) * t, math.sin(a)
                rings.append(
                    [
                        Vector((x, t * REACH + c * r, AXLE + s_ * r))
                        for x, r in ((-w, r0), (w, r0), (w, r1 - 0.15), (w - 0.2, r1), (-w + 0.2, r1), (-w, r1 - 0.15))
                    ]
                )
            q.loft(ch, F, rings, True)

        band(4.05, 4.55, 3.0, "Secondary")
        band(4.0, 4.7, 3.25, "Accent", 30, 40)
        band(4.0, 4.7, 3.25, "Hardware", 70, 80)
        band(4.0, 4.7, 3.25, "Accent", 118, 128)
        for a in (52, 98):
            c, s_ = math.cos(math.radians(a)) * t, math.sin(math.radians(a))
            for x in (-2.2, 0, 2.2):
                p = Vector((x, t * REACH + c * 4.5, AXLE + s_ * 4.5))
                spun(q, "Detail", p, p + Vector((0, c, s_)) * 0.35, [(0, 0.28), (0.7, 0.28), (1, 0.18)], 6)


def wheel(q):
    at = Vector((0, 0, 0))
    # tire with an open middle, so the spokes show
    q.loft(
        "Primary",
        F,
        [
            [at + Vector((x, math.cos(TAU * i / 24) * r, math.sin(TAU * i / 24) * r)) for i in range(24)]
            for x, r in (
                (-2.0, 2.55),
                (-2.5, 2.8),
                (-2.5, 3.25),
                (-2.0, 3.65),
                (2.0, 3.65),
                (2.5, 3.25),
                (2.5, 2.8),
                (2.0, 2.55),
                (-2.0, 2.55),
            )
        ],
        False,
    )
    for i in range(12):
        a = TAU * i / 12
        e, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        fr = face(at + e * 3.5, X_, t, e)
        q.slab("Hardware", fr, [(-2.2, -0.5), (0, -0.2), (2.2, -0.5), (2.2, 0.25), (0, 0.55), (-2.2, 0.25)], 0.3, 0.08)
    spun(q, "Hardware", at - X_ * 1.0, at + X_ * 1.0, [(0, 2.6), (1, 2.6)], 24)
    for s in (-1, 1):
        fr = face(at + X_ * s * 1.0, Y_, Z_, (s, 0, 0))
        for i in range(5):
            a = TAU * i / 5 + 0.3
            m = Matrix.Rotation(a, 4, "Z")
            q.slab("Detail", fr @ m, [(0.5, -0.55), (2.65, -0.38), (2.65, 0.38), (0.5, 0.55)], 0.85, 0.15)
            q.bolt(fr, math.cos(a + TAU / 10) * 1.75, math.sin(a + TAU / 10) * 1.75, 0.05, 0.3, "Detail")
        spun(q, "Accent", at + X_ * s * 1.6, at + X_ * s * 2.5, [(0, 1.05), (0.6, 1.0), (1, 0.6)], 16)


def build():
    b = Remake("RiotSkateLeg", (12, 16, 50), COL, MESHES)
    look(b, **LOOK)
    t = b.node("thigh", at=(0, 0, 0))
    s = b.node("shin", at=(0, 0, 0))
    f = b.node("foot", at=(0, 0, 0))
    thigh(t)
    shin(s)
    foot(f)
    for name, y in (("wheels1", REACH), ("wheels2", -REACH)):
        wheel(b.node(name, at=(0, y, AXLE)))
    b.round = (1, 2)
    chips(t, 12, 4, "Secondary", 0.45)
    chips(s, 14, 5, "Secondary", 0.45)
    return b
