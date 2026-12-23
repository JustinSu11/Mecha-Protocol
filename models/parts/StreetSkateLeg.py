"""Street skate leg. Glossy cobalt covers, a drilled boot shin, twin white stripes, chrome pipes, coil-over shocks, V-bands, two chrome-rimmed wheels."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
P_, S_, A_ = ("Primary",), ("Secondary", "Ivory"), ("Accent", "Copper", "Red", "Gold", "Foam")
D_ = ("Detail", "Hardware", "Rock", "Void")
MESHES = {
    "Primary.Thigh": [("thigh", P_)],
    "Secondary.Thigh": [("thigh", S_)],
    "Accent.Thigh": [("thigh", A_)],
    "Detail.Thigh": [("thigh", D_)],
    "Primary.Shin": [("shin", P_)],
    "Accent.Shin": [("shin", A_ + S_)],
    "Detail.Shin": [("shin", D_)],
    "Primary.Foot": [("foot", P_)],
    "Accent.Foot": [("foot", A_ + S_)],
    "Detail.Foot": [("foot", D_)],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}
PLAIN = 9500
X = Vector((1, 0, 0))


def flush(q, at, out, r=0.17):
    at, n = Vector(at), Vector(out).normalized()
    spun(q, "Accent", at - n * 0.08, at + n * 0.1, [(0, r * 1.25), (0.7, r * 1.25), (1, r)], 14)
    spun(q, "Hardware", at + n * 0.05, at + n * 0.13, [(0, r * 0.55), (1, r * 0.5)], 6)


def P(x, y, z):
    return Vector((x, y, z))


def drum(q, at, r, half, cover):
    """A joint drum along x with a cap on both sides: V-band lip, cobalt cover, chrome hub, flush bolts."""
    y, z = at
    lug(q, P(-half, y, z), P(half, y, z), r)
    for s in (1, -1):
        e = P(s * half, y, z)
        o = P(s, 0, 0)
        spun(q, "Accent", e - o * 0.2, e + o * 0.35, [(0, r * 0.96), (0.6, r * 0.96), (1, r * 0.86)], 28)
        spun(q, cover, e + o * 0.3, e + o * 0.7, [(0, r * 0.8), (0.6, r * 0.78), (1, r * 0.66)], 24)
        spun(q, "Accent", e + o * 0.65, e + o * 0.95, [(0, r * 0.34), (0.7, r * 0.3), (1, r * 0.16)], 20)
        for k in range(6):
            a = TAU * k / 6 + 0.5
            flush(q, e + o * 0.72 + P(0, math.cos(a), math.sin(a)) * r * 0.52, o, 0.2)


def piston(q, a, b, r):
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    L = (b - a).length
    spun(q, "Detail", a, a + d * L * 0.6, [(0, r), (1, r)], 16)
    spun(q, "Accent", a + d * L * 0.55, b, [(0, r * 0.62), (1, r * 0.62)], 14)
    vband(q, a + d * L * 0.57, d, r)
    for e in (a, b):
        spun(q, "Hardware", e - X * r * 1.2, e + X * r * 1.2, [(0, r * 0.7), (0.2, r), (0.8, r), (1, r * 0.7)], 14)
        spun(q, "Accent", e - X * r * 1.4, e + X * r * 1.4, [(0, r * 0.4), (1, r * 0.4)], 14)


def wheel(q):
    """Radius 3.8, 5 wide, axle along x through the node's origin."""
    spun(
        q,
        "Hardware",
        (-2.5, 0, 0),
        (2.5, 0, 0),
        [
            (0, 2.9),
            (0.05, 3.5),
            (0.14, 3.8),
            (0.3, 3.8),
            (0.33, 3.55),
            (0.38, 3.8),
            (0.62, 3.8),
            (0.67, 3.55),
            (0.7, 3.8),
            (0.86, 3.8),
            (0.95, 3.5),
            (1, 2.9),
        ],
        32,
    )
    for s in (1, -1):
        e = Vector((s * 2.45, 0, 0))
        o = Vector((s, 0, 0))
        spun(q, "Accent", e - o * 0.2, e + o * 0.3, [(0, 3.0), (0.6, 3.0), (1, 2.8), (1, 2.45), (0, 2.3)], 32)
        for k in range(5):
            t = TAU * k / 5 + 0.3
            u = Vector((0, math.cos(t), math.sin(t)))
            v = X.cross(u)
            q.slab("Accent", face(e + o * 0.02, v, u, o), [(-0.62, 0.5), (0.62, 0.5), (0.34, 2.5), (-0.34, 2.5)], 0.3, 0.08)
        spun(q, "Detail", e, e + o * 0.55, [(0, 1.1), (0.7, 1.0), (1, 0.8)], 20)
        spun(q, "Accent", e + o * 0.5, e + o * 0.75, [(0, 0.5), (1, 0.3)], 14)
        for k in range(5):
            t = TAU * k / 5 + 0.3 + TAU / 10
            flush(q, e + o * 0.45 + Vector((0, math.cos(t), math.sin(t))) * 0.8, o, 0.17)


def stripe2(q, f, y0, y1, d, w=0.6):
    for x0 in (-w - 0.15, 0.15):
        q.slab("Secondary", f @ Matrix.Translation((0, 0, d)), box(x0, y0, x0 + w, y1, 0.1), 0.15, 0.04)


def build():
    b = Remake("StreetSkateLeg", (12, 16, 50), STREET, MESHES)
    look3(b)
    thigh, shin, foot = b.node("thigh"), b.node("shin"), b.node("foot")
    wheel(b.node("wheels1", (0, 4.1, -21.2)))
    wheel(b.node("wheels2", (0, -4.1, -21.2)))
    hip, knee, ankle = (0.0, 21.0), (0.0, 2.0), (0.0, -14.0)
    Yv, Zv = Vector((0, 1, 0)), Vector((0, 0, 1))

    # ---------------- thigh
    q = thigh
    q.slab("Hardware", frame((0, 0, 24.45), X, Yv), box(-5.6, -5.0, 5.6, 5.0, 1.3), 0.55, 0.14)
    q.slab("Primary", frame((0, 0, 23.9), X, Yv), box(-5.0, -4.4, 5.0, 4.4, 1.1), 0.6, 0.14)
    for x in (-4.5, 4.5):
        for y in (-2.8, 0, 2.8):
            flush(q, (x, y, 23.9), (0, 0, -1), 0.34)
    drum(q, hip, 2.8, 4.3, "Primary")
    for s in (1, -1):
        g = face((s * 3.3, 0, 21.0), Yv, Zv, (s, 0, 0))
        q.slab("Detail", g, [(-3.4, 2.9), (-1.7, -1.0), (1.7, -1.0), (3.4, 2.9)], 0.55, 0.12)
    spun(q, "Hardware", (0, 0, 19.5), (0, 0, 3.0), [(0, 2.3), (0.1, 1.9), (0.9, 1.9), (1, 2.2)], 14)
    for z in (16.6, 12.0, 7.4):
        spun(q, "Detail", (0, 0, z), (0, 0, z - 0.6), [(0, 2.2), (0.2, 2.65), (0.8, 2.65), (1, 2.2)], 20)
    f = face((0, 2.6, 11.4), X, Zv, Yv)
    out = [(-3.0, 7.2), (3.0, 7.2), (4.0, 4.6), (3.5, -4.6), (2.0, -6.4), (-2.0, -6.4), (-3.5, -4.6), (-4.0, 4.6)]
    drilled(q, f, out, [(x, y) for x in (-2.45, 2.45) for y in (-3.4, -1.1, 1.2, 3.5)], 0.6, "Primary", 0.75)
    stripe2(q, f, -6.1, 6.9, 0.75, 0.85)
    for x, y in ((-2.8, 5.9), (2.8, 5.9), (-2.4, -4.9), (2.4, -4.9)):
        flush(q, f @ Vector((x, y, 0.77)), Yv, 0.32)
    for z in (16.0, 7.4):
        q.slab("Detail", face((0, 1.7, z), X, Zv, Yv), box(-2.4, -0.55, 2.4, 0.55, 0.2), 1.0, 0.1)
    louvres(q, face((0, -3.0, 11.6), X, Zv, -Yv), 5.4, 8.6, 5)
    q.slab("Detail", face((0, -2.0, 11.6), X, Zv, -Yv), box(-1.6, -3.6, 1.6, 3.6, 0.5), 1.0, 0.1)
    for s in (1, -1):
        coilover(q, (s * 4.55, -0.3, 19.2), (s * 4.55, 0.2, 5.0), 0.95)
        for z in (19.2, 5.0):
            q.slab("Detail", face((s * 1.8, 0, z), Yv, Zv, (s, 0, 0)), box(-1.0, -0.8, 1.0, 0.8, 0.3), 2.3, 0.1)
        pipe(q, "Accent", [(s * 2.0, -2.4, 19.0), (s * 3.1, -3.8, 16.0), (s * 3.3, -4.2, 11.0), (s * 3.3, -4.2, 6.6)], 0.62, 16, 4)
        pipetip(q, (s * 3.3, -4.2, 6.8), (0, -0.05, -1), 2.6, 0.62)
        vband(q, (s * 3.3, -4.15, 11.0), (0, 0, -1), 0.62)
        anline(q, [(s * 2.0, 1.6, 19.0), (s * 3.4, 3.0, 17.0), (s * 2.6, 1.8, 5.6), (s * 2.0, 1.4, 3.6)], 0.28)
    drum(q, knee, 2.6, 3.6, "Primary")
    for s in (1, -1):
        g = face((s * 2.1, 0, 2.0), Yv, Zv, (s, 0, 0))
        q.slab("Detail", g, [(-1.9, -0.4), (1.9, -0.4), (1.5, 4.6), (-1.5, 4.6)], 0.6, 0.12)
    chips(q, 10, 3, "Primary", 0.6)

    # ---------------- shin: knee guard and a boot that gets wider down
    q = shin
    spun(q, "Hardware", (-2.4, 0, 2.0), (2.4, 0, 2.0), [(0, 1.8), (1, 1.8)], 20)
    f = face((0, 3.1, 2.2), X, Zv, Yv)  # knee guard
    q.slab("Primary", f, [(-2.4, 2.6), (0, 3.6), (2.4, 2.6), (3.0, -0.6), (1.4, -2.8), (-1.4, -2.8), (-3.0, -0.6)], 0.85, 0.22)
    stripe2(q, f, -2.4, 2.8, 0.85, 0.55)
    for x, y in ((-2.1, -0.4), (2.1, -0.4), (-1.7, 1.9), (1.7, 1.9)):
        flush(q, f @ Vector((x, y, 0.87)), Yv, 0.3)
    q.slab("Detail", face((0, 1.6, 1.0), X, Zv, Yv), box(-1.6, -1.4, 1.6, 1.4, 0.4), 1.6, 0.1)
    spun(q, "Hardware", (0, 0, 0.5), (0, 0, -12.4), [(0, 1.7), (1, 2.3)], 14)
    for z in (-1.8, -6.0, -10.4):
        vband(q, (0, 0, z), (0, 0, -1), 2.05)
    # front of the boot: two drilled covers, leaning out
    A, B = Vector((0, 2.9, -1.2)), Vector((0, 4.3, -12.6))
    up = (A - B).normalized()
    n = X.cross(up).normalized()
    if n.y < 0:
        n = -n
    f = face((A + B) / 2, X, up, n)
    out = [(-2.6, 5.7), (2.6, 5.7), (4.4, -4.4), (3.0, -5.9), (-3.0, -5.9), (-4.4, -4.4)]
    drilled(q, f, out, [(s * x, y) for s in (1, -1) for x, y in ((2.1, 2.4), (2.45, 0.2), (2.8, -2.0))], 0.6, "Primary", 0.75)
    stripe2(q, f, -5.6, 5.4, 0.75, 0.8)
    for x, y in ((-2.1, 4.6), (2.1, 4.6), (-3.3, -4.6), (3.3, -4.6)):
        flush(q, f @ Vector((x, y, 0.77)), n, 0.32)
    q.slab("Detail", face((0, 2.3, -6.8), X, Zv, Yv), box(-1.8, -3.6, 1.8, 3.6, 0.4), 1.2, 0.1)
    for s in (1, -1):
        g = face((s * 3.3, -0.2, -7.4), Yv, Zv, (s, 0, 0))
        q.slab("Primary", g, [(-2.4, 5.6), (1.8, 5.6), (3.2, -4.8), (-3.6, -4.8)], 0.55, 0.16)
        for y in (-3.3, -2.1, -0.9, 0.3, 1.5):
            q.slab("Hardware", g @ Matrix.Translation((0, y, 0.52)), box(-1.7, -0.3, 1.7, 0.3, 0.25), 0.1, 0.03)
        for x0 in (2.6, 3.5):
            q.slab("Secondary", g @ Matrix.Translation((0, x0, 0.55)), box(-1.8, 0, 1.8, 0.5, 0.1), 0.13, 0.04)
        for x, y in ((-1.8, 5.0), (1.2, 5.0), (2.5, -4.1), (-2.9, -4.1)):
            flush(q, g @ Vector((x, y, 0.57)), (s, 0, 0), 0.3)
        q.slab("Detail", face((s * 1.6, -0.2, -7.4), Yv, Zv, (s, 0, 0)), box(-1.2, -3.0, 1.2, 3.0, 0.4), 1.8, 0.1)
        # polished pipes down the calf
        pipe(q, "Accent", [(s * 1.4, -1.8, 0.0), (s * 2.0, -3.8, -2.6), (s * 2.1, -4.6, -6.0), (s * 2.1, -5.0, -9.6)], 0.8, 16, 4)
        pipetip(q, (s * 2.1, -5.0, -9.4), (0, -0.1, -1), 3.2, 0.8)
        vband(q, (s * 2.1, -4.6, -6.0), (0, -0.15, -1), 0.8)
        anline(q, [(s * 2.2, 1.0, 0.2), (s * 4.3, 1.6, -1.6), (s * 4.5, 0.6, -11.6), (s * 2.8, 0.4, -12.6)], 0.26)
    chips(q, 8, 5, "Primary", 0.5)

    # ---------------- foot: a forked truck
    q = foot
    drum(q, ankle, 2.0, 3.5, "Primary")
    q.slab("Hardware", frame((0, 0, -17.0), X, Yv), box(-3.6, -1.8, 3.6, 1.8, 0.6), 1.6, 0.2)
    for s in (1, -1):
        g = face((s * 2.85, 0, -21.2), Yv, Zv, (s, 0, 0))
        q.slab(
            "Detail",
            g,
            [(-4.8, -0.5), (-3.6, -0.8), (0, 3.0), (3.6, -0.8), (4.8, -0.5), (4.5, 0.8), (1.6, 6.0), (-1.6, 6.0), (-4.5, 0.8)],
            0.7,
            0.16,
        )
        for y in (4.1, -4.1):
            c = Vector((s * 3.45, y, -21.2))
            spun(q, "Accent", c, c + X * s * 0.6, [(0, 0.95), (0.6, 0.9), (1, 0.6)], 20)
            flush(q, c + X * s * 0.62, (s, 0, 0), 0.34)
        coilover(q, (s * 4.3, 0, -13.8), (s * 4.3, 2.8, -19.6), 0.72)
        coilover(q, (s * 4.3, 0, -13.8), (s * 4.3, -2.8, -19.6), 0.72)
        anline(q, [(s * 2.4, -1.6, -15.0), (s * 3.9, -2.4, -16.4), (s * 3.7, -1.0, -19.0)], 0.24)
    for y, sign in ((4.1, 1), (-4.1, -1)):
        where = Matrix(((0, 0, 1, 0), (sign, 0, 0, y), (0, 1, 0, -21.2), (0, 0, 0, 1)))
        # mudguard: angle 0 points out to the end of the foot, 90 up
        a0, a1 = math.radians(38), math.radians(142)
        arc(q, "Primary", where, 4.2, 4.75, a0, a1, -3.0, 3.0, 0.2, 12, 0.9)
        for z0 in (-0.85, 0.2):
            arc(q, "Secondary", where, 4.72, 4.9, a0, a1, z0, z0 + 0.65, 0.05, 12)
        for a in (50, 130):
            t = math.radians(a)
            for x in (-2.2, 2.2):
                n = Vector((0, sign * math.cos(t), math.sin(t)))
                flush(q, Vector((x, y, -21.2)) + n * 4.77, n, 0.3)
    q.slab("Detail", frame((0, 0, -18.0), X, Yv), box(-3.0, -1.0, 3.0, 1.0, 0.3), 1.2, 0.1)
    chips(q, 6, 7, "Primary", 0.4)
    return b
