"""Street reverse-joint leg. Glossy cobalt covers, drilled and louvred, twin white stripes, chrome pipes with heat tint, coil-overs and V-bands. y is forward, z is up."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
HOLDS = {
    "Primary": ("Primary",),
    "Secondary": ("Secondary", "Ivory"),
    "Accent": ("Accent", "Copper", "Red", "Gold", "Foam"),
    "Detail": ("Detail", "Hardware", "Rock", "Void"),
}
MESHES = {f"{m}.{p}": [(p.lower(), c)] for p in ("Thigh", "Shin", "Foot") for m, c in HOLDS.items()}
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


def build():
    b = Remake("StreetReverseLeg", (12, 20, 50), STREET, MESHES)
    look3(b)
    thigh, shin, foot = b.node("thigh"), b.node("shin"), b.node("foot")
    hip, knee, ankle = (0.0, 21.2), (-7.6, 3.0), (4.0, -17.0)

    # ---------------- thigh: mount plate, hip drum in a yoke
    q = thigh
    q.slab("Hardware", frame((0, 0, 24.45), X, Y), box(-5.6, -4.8, 5.6, 4.8, 1.3), 0.55, 0.14)
    q.slab("Primary", frame((0, 0, 23.9), X, Y), box(-5.0, -4.2, 5.0, 4.2, 1.1), 0.6, 0.14)
    for x in (-4.5, 4.5):
        for y in (-2.6, 0, 2.6):
            flush(q, (x, y, 23.9), (0, 0, -1), 0.34)
    drum(q, hip, 2.7, 4.2, "Primary")
    for s in (1, -1):
        f = face((s * 3.3, 0, 21.2), Y, Z, (s, 0, 0))
        q.slab("Detail", f, [(-3.2, 2.7), (-1.6, -0.9), (1.6, -0.9), (3.2, 2.7)], 0.55, 0.12)
    # the bone
    A, B = P(0, *hip), P(0, *knee)
    d = (B - A).normalized()
    n = X.cross(d).normalized()
    if n.y < 0:
        n = -n
    L = (B - A).length
    at = lambda t, x=0.0, o=0.0: A + d * t + n * o + X * x
    spun(q, "Hardware", at(1.5), at(L - 1.0), [(0, 2.0), (0.1, 1.6), (0.9, 1.6), (1, 1.9)], 12)
    for t in (4.6, 9.0, 13.4, 16.6):
        spun(q, "Detail", at(t), at(t + 0.6), [(0, 1.9), (0.2, 2.25), (0.8, 2.25), (1, 1.9)], 20)
    # front cover, drilled, with the twin stripe
    f = face(at(10.2, 0, 2.5), X, -d, n)
    out = [(-3.1, 7.0), (3.1, 7.0), (4.3, 4.2), (3.6, -4.8), (2.0, -6.6), (-2.0, -6.6), (-3.6, -4.8), (-4.3, 4.2)]
    drilled(q, f, out, [(x, y) for x in (-2.55, 2.55) for y in (-3.6, -1.3, 1.0, 3.3)], 0.6, "Primary", 0.7)
    for x0 in (-1.2, 0.3):
        q.slab("Secondary", f @ Matrix.Translation((0, 0, 0.7)), box(x0, -6.3, x0 + 0.9, 6.7, 0.15), 0.16, 0.05)
    for x in (-3.0, 3.0):
        flush(q, f @ Vector((x, 5.7, 0.72)), n, 0.32)
    for x in (-2.6, 2.6):
        flush(q, f @ Vector((x, -4.9, 0.72)), n, 0.32)
    for t in (4.6, 13.4):
        q.slab("Detail", face(at(t, 0, 1.6), X, -d, n), box(-2.4, -0.55, 2.4, 0.55, 0.2), 1.0, 0.1)
    # side covers: louvred, on brackets
    for s in (1, -1):
        g = face(at(9.6, s * 3.9, 0.1), n, -d, (s, 0, 0))
        louvres(q, g, 4.2, 9.6, 6)
        for y in (-3.6, 3.6):
            h = g @ Matrix.Translation((0, y, -0.75))
            q.slab("Detail", h, box(-1.5, -0.6, 1.5, 0.6, 0.2), 0.8, 0.1)
        q.slab("Secondary", g @ Matrix.Translation((1.65, 0, 0.22)), box(-0.2, -4.0, 0.2, 4.0, 0.1), 0.14, 0.04)
        # polished pipe down the back corner, heat tinted tip
        pipe(q, "Accent", [at(2.4, s * 2.0, -1.2), at(4.0, s * 3.9, -2.6), at(7.0, s * 4.4, -2.9), at(12.0, s * 4.4, -2.9)], 0.72, 16, 4)
        pipetip(q, at(11.8, s * 4.4, -2.9), d, 3.4, 0.72)
        vband(q, at(8.6, s * 4.4, -2.9), d, 0.72)
        anline(q, [at(1.8, s * 2.6, 1.2), at(4.0, s * 4.6, 2.4), at(10, s * 3.0, 1.9), at(L - 2.0, s * 2.3, 1.4)], 0.3)
    # actuator behind: a big coil-over
    coilover(q, at(2.6, 0, -3.1), at(L - 2.4, 0, -2.9), 1.25)
    for t in (2.6, L - 2.4):
        for s in (1, -1):
            q.slab("Detail", face(at(t, s * 0.95, -1.4), n, d, (s, 0, 0)), box(-2.0, -0.7, 0.6, 0.7, 0.3), 0.4, 0.08)
    drum(q, knee, 2.1, 4.3, "Primary")
    for s in (1, -1):  # the fork around the knee
        g = face((s * 3.3, knee[0], knee[1]), n, -d, (s, 0, 0))
        q.slab("Detail", g, [(-1.6, -0.6), (1.6, -0.6), (1.9, 3.6), (-1.9, 3.6)], 0.6, 0.12)
    chips(q, 10, 3, "Primary", 0.6)

    # ---------------- shin: slimmer, one plate in front, twin pistons behind
    q = shin
    A, B = P(0, *knee), P(0, *ankle)
    d = (B - A).normalized()
    n = X.cross(d).normalized()
    if n.y < 0:
        n = -n
    L = (B - A).length
    at = lambda t, x=0.0, o=0.0: A + d * t + n * o + X * x
    spun(q, "Hardware", P(-3.0, *knee), P(3.0, *knee), [(0, 1.5), (1, 1.5)], 20)
    for s in (1, -1):
        g = face(at(0, s * 1.9, 0), n, -d, (s, 0, 0))
        q.slab("Detail", g, [(-1.5, 0.8), (-1.0, -L + 0.6), (1.0, -L + 0.6), (1.5, 0.8)], 0.55, 0.12)
        for t in (5.0, 9.0, 13.0, 17.0):
            flush(q, at(t, s * 2.45, 0), (s, 0, 0), 0.34)
    spun(q, "Accent", at(2.6), at(L - 2.0), [(0, 0.95), (1, 0.95)], 20)
    for t in (6.0, 11.5, 17.0):
        vband(q, at(t), d, 0.95)
    for t in (3.8, 9.0, 14.6, L - 3.2):
        q.slab("Hardware", face(at(t, 0, -0.2), X, n, -d), box(-2.3, -0.7, 2.3, 1.2, 0.4), 0.8, 0.12)
    f = face(at(10.6, 0, 1.5), X, -d, n)
    out = [(-3.3, 7.6), (0, 8.8), (3.3, 7.6), (2.5, 1.0), (3.8, -5.4), (1.7, -7.4), (-1.7, -7.4), (-3.8, -5.4), (-2.5, 1.0)]
    q.slab("Primary", f, out, 0.65, 0.18)
    for x0 in (-0.95, 0.25):
        q.slab("Secondary", f @ Matrix.Translation((0, 0, 0.65)), box(x0, -6.9, x0 + 0.7, 7.9, 0.12), 0.15, 0.04)
    for x, y in ((-1.8, 6.9), (1.8, 6.9), (-2.3, -5.0), (2.3, -5.0), (-1.55, 1.0), (1.55, 1.0)):
        flush(q, f @ Vector((x, y, 0.67)), n, 0.3)
    for y in (-3.4, -2.2):
        for x in (-1.6, 1.6):
            q.slab("Hardware", f @ Matrix.Translation((x, y, 0.62)), box(-0.6, -0.25, 0.6, 0.25, 0.2), 0.12, 0.03)
    for s in (1, -1):
        g = face(at(8.0, s * 2.45, 0.3), n, -d, (s, 0, 0))
        q.slab("Primary", g, [(-1.6, -5.4), (1.5, -5.4), (1.8, 3.2), (0.6, 6.2), (-1.6, 4.6)], 0.5, 0.14)
        for x0 in (-0.7, 0.15):
            q.slab("Secondary", g @ Matrix.Translation((0, 0, 0.5)), box(x0, -4.6, x0 + 0.5, 3.6, 0.1), 0.13, 0.04)
        for x, y in ((-1.0, -4.8), (1.0, -4.8), (1.1, 3.6), (-1.0, 3.8)):
            flush(q, g @ Vector((x, y, 0.52)), (s, 0, 0), 0.24)
        piston(q, at(2.4, s * 1.35, -2.4), at(L - 1.8, s * 1.35, -2.1), 0.72)
        for t in (2.4, L - 1.8):
            q.slab("Detail", face(at(t, s * 2.3, -0.4), n, d, (s, 0, 0)), box(-2.4, -0.55, 0.4, 0.55, 0.25), 0.3, 0.07)
        anline(q, [at(3.0, s * 2.6, 0.2), at(8, s * 3.2, -1.0), at(15, s * 2.9, 0.4), at(L - 1.4, s * 2.8, -0.2)], 0.28)
    chips(q, 8, 5, "Primary", 0.5)

    # ---------------- ankle and foot
    q = foot
    y, z = ankle
    drum(q, ankle, 1.75, 2.9, "Primary")
    q.slab("Hardware", face((-2.4, y, z), Y, Z, (1, 0, 0)), [(-1.7, -0.4), (1.7, -0.4), (2.8, -5.6), (-3.4, -5.6)], 4.8, 0.3)
    q.slab("Primary", frame((0, 3.4, -23.0), X, Y), box(-4.6, -2.8, 4.6, 2.8, 1.2), 1.1, 0.2)
    q.slab("Hardware", frame((0, 3.4, -24.4), X, Y), box(-4.2, -2.5, 4.2, 2.5, 1.0), 1.5, 0.15)
    for x in (-3.6, -1.6, 1.6, 3.6):
        flush(q, (x, 3.4, -21.88), (0, 0, 1), 0.34)
    for s in (1, -1):
        x = s * 3.0
        # toe: dark sole, chrome knuckle, cobalt cap with its stripe
        q.slab(
            "Hardware", frame((x, 0, -25.0), X, Y), [(-1.7, 4.4), (1.7, 4.4), (1.7, 8.6), (0.8, 10.0), (-0.8, 10.0), (-1.7, 8.6)], 0.7, 0.14
        )
        q.slab(
            "Detail",
            face((x - 1.2, 0, 0), Y, Z, (1, 0, 0)),
            [(4.0, -24.4), (9.4, -24.4), (8.6, -23.4), (5.0, -22.4), (4.0, -22.4)],
            2.4,
            0.2,
        )
        rings = []
        for yy, w, lo, hi in ((5.4, 2.0, -23.9, -20.9), (7.0, 2.0, -24.2, -21.5), (8.8, 1.7, -24.4, -22.6), (9.9, 0.9, -24.5, -23.6)):
            rings.append(
                [
                    (x + a, yy, c)
                    for a, c in (
                        (-w, lo),
                        (-w, hi - 0.7),
                        (-w * 0.6, hi),
                        (w * 0.6, hi),
                        (w, hi - 0.7),
                        (w, lo),
                        (w - 0.35, lo),
                        (w - 0.35, hi - 1.0),
                        (-w + 0.35, hi - 1.0),
                        (-w + 0.35, lo),
                    )
                ]
            )
        q.loft("Primary", F, rings)
        for off in (-0.55, 0.15):
            pts = [(5.5, -20.88), (7.0, -21.48), (8.8, -22.58), (9.8, -23.55)]
            q.loft(
                "Secondary",
                F,
                [
                    [(x + off, yy, c - 0.05), (x + off + 0.4, yy, c - 0.05), (x + off + 0.4, yy, c + 0.14), (x + off, yy, c + 0.14)]
                    for yy, c in pts
                ],
            )
        vband(q, (x, 5.0, -22.6), (0, 1, -0.25), 1.15)
        lug(q, P(x - 1.7, 4.4, -22.8), P(x + 1.7, 4.4, -22.8), 0.9)
        for yy, zz in ((6.2, -22.6), (8.0, -23.3)):
            flush(q, (x + s * 2.0, yy, zz), (s, 0, 0), 0.3)
        coilover(q, (s * 2.9, 3.2, -16.6), (s * 3.3, 7.0, -21.2), 0.7)
        anline(q, [(s * 2.6, 3.0, -18.0), (s * 4.6, 1.4, -20.0), (s * 3.8, 1.6, -22.4)], 0.26)
    # heel spur
    q.slab(
        "Primary",
        face((-1.1, 0, 0), Y, Z, (1, 0, 0)),
        [(2.0, -22.8), (2.0, -20.4), (-1.6, -22.4), (-4.2, -25.0), (-2.6, -25.0), (-0.4, -23.3)],
        2.2,
        0.25,
    )
    q.slab("Hardware", frame((0, -3.6, -25.0), X, Y), box(-1.5, -0.9, 1.5, 0.9, 0.4), 0.5, 0.1)
    piston(q, (0, 2.4, -18.8), (0, -1.9, -22.3), 0.55)
    chips(q, 6, 7, "Primary", 0.4)
    return b
