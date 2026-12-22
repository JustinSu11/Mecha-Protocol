"""Street hover pad, "Turbo Fan". A truck turbocharger laid flat: the snail sucks air in at its snout, the wheel throws it down. The mech is at +z"""

from kit.remake import *  # noqa: F403

GRADE = "Street"
PAINTS = dict(
    Primary="#1d5fd0",
    Secondary="#a3a8ab",
    Accent="#e08a16",
    Hardware="#17191c",
    Detail="#cfd3d6",
    Copper="#d0743a",
    Red="#d32a24",
    Gold="#f2bb22",
    Ivory="#e9ecee",
)
MESHES = {
    "Detail.Fan": [("wheel", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Secondary", "Ivory"))],
    "Glow": [("*", ("Glow",))],
}
# Roblox draws Neon with much more contrast by day, so a glow starts out paler than it should look.
GLOW = "#4fc4f0"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    b = Remake("StreetHoverPad", (20, 20, 8), PAINTS, MESHES)
    p = b.main
    P2 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))
    zt = lambda q, ch, prof, n=56: q.loft(
        ch, FLAT, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False
    )
    # the snail: a cast pipe that winds once around the wheel and gets wider, then leaves as a straight snout
    A0 = -0.35
    IN = 4.75
    rows = []
    ZC = 0.15

    def section(c, e, up, r, m=20):
        return [tuple(c + e * (math.cos(TAU * i / m) * r) + up * (math.sin(TAU * i / m) * r * 0.98)) for i in range(m)]

    for k in range(57):
        q = k / 56
        r = 0.62 + 1.98 * q**0.85
        a = A0 + TAU * q * 0.985
        e = P2(a, 1)
        rows.append(section(e * (IN + r) + Vector((0, 0, ZC)), e, Vector(Z), r))
    aE = A0 + TAU * 0.985
    e = P2(aE, 1)
    t = P2(aE + math.pi / 2, 1)
    r = 2.6
    c = e * (IN + r) + Vector((0, 0, ZC))
    for d, s in ((1.4, 1.0), (3.2, 1.0), (4.6, 1.0)):
        rows.append(section(c + t * d, e, Vector(Z), r * s))
    p.loft("Hardware", FLAT, rows)

    # cast steel sleeves over the pipe with black joints between them, one of them painted
    def sleeve(ch, q0_, q1_, t_=0.17, m=28, n=14):
        out = []
        for i in range(n + 1):
            q = q0_ + (q1_ - q0_) * i / n
            r = 0.62 + 1.98 * q**0.85
            a = A0 + TAU * q * 0.985
            e = P2(a, 1)
            k = t_ if 0 < i < n else t_ * 0.35
            out.append(section(e * (IN + r) + Vector((0, 0, ZC)), e, Vector(Z), r + k, m))
        p.loft(ch, FLAT, out)

    for ch, u, v in (("Secondary", 0.06, 0.30), ("Secondary", 0.325, 0.52), ("Primary", 0.545, 0.72), ("Secondary", 0.745, 0.985)):
        sleeve(ch, u, v)
    for q in (0.3125, 0.5325, 0.7325):  # a clamp ring with bolt lugs sits in each joint
        r = 0.62 + 1.98 * q**0.85
        a = A0 + TAU * q * 0.985
        e = P2(a, 1)
        c0 = e * (IN + r) + Vector((0, 0, ZC))
        t0 = P2(a + math.pi / 2, 1)
        hoop(
            p,
            "Hardware",
            -0.16,
            0.16,
            r + 0.1,
            r + 0.34,
            0.07,
            28,
            frame(c0, e, Z) @ Matrix.Rotation(math.pi, 4, "Z")
            if False
            else Matrix(((e.x, t0.x, 0, c0.x), (e.y, t0.y, 0, c0.y), (0, 0, 1, c0.z), (0, 0, 0, 1))),
        )
        for w_ in (0.5, -0.5, 2.4):
            d = e * math.cos(w_) + Vector(Z) * math.sin(w_)
            p.bolt(face(c0 + d * (r + 0.30), t0, d.cross(t0), d), 0, 0, 0, 0.24)
    spun(p, "Secondary", c + t * 0.25, c + t * 3.7, [(0, 2.62), (0.03, 2.77), (0.97, 2.77), (1, 2.62)], 36)
    # casting rib along the back of the snail, and cast lugs with bolts
    p.horn(
        "Hardware",
        [P2(A0 + TAU * q, IN + 2 * (0.62 + 1.98 * q**0.85) - 0.05, ZC) for q in [i / 24 for i in range(1, 24)]],
        [0.16, 0.2, 0.26],
        8,
    )
    b.spots["snout"] = [list(c + t * 6.0), list(t)]
    # the snout: a painted clamp collar, a bellmouth and a cone filter cut open to a grille
    CS, TS = c.copy(), t.copy()
    S = lambda d: CS + TS * d
    spun(
        p,
        "Accent",
        S(3.9),
        S(4.7),
        [(0, 2.5), (0, 2.75), (0.12, 2.95), (0.4, 3.0), (0.5, 2.8), (0.6, 3.0), (0.88, 2.95), (1, 2.75), (1, 2.5), (0, 2.5)],
        36,
    )
    f = along(S(4.0), S(5), Z)
    [
        p.slab("Hardware", f @ Matrix.Rotation(q, 4, "Z") @ Matrix.Translation((2.9, 0, 0)), box(0, -0.45, 0.55, 0.45, 0.1), 0.9, 0.06)
        for q in (2.6,)
    ]
    q0 = b.node("mouth")
    s = along(S(4.6), S(6), Z)
    n = 36
    q0.loft(
        "Primary",
        s,
        [
            [(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)]
            for z, r in ((0, 2.3), (0, 2.65), (0.5, 2.75), (1.1, 3.05), (1.45, 3.15), (1.6, 3.0), (1.5, 2.8), (1.0, 2.45), (0, 2.3))
        ],
        False,
    )
    for k in ():
        h = math.sqrt(max(0, 2.55**2 - (k * 0.72) ** 2))
        q0.slab("Hardware", s @ Matrix.Translation((k * 0.72, 0, 0.55)), box(-0.09, -h, 0.09, h), 0.5, 0.03)
    0 and q0.slab("Hardware", s @ Matrix.Translation((0, 0, 0.5)), box(-2.55, -0.1, 2.55, 0.1), 0.4, 0.03)
    # the round mouth underneath: shroud, blue ring and lip. The wheel sits right behind it
    zt(p, "Secondary", [(-0.9, 4.72), (-0.9, 5.5), (-1.9, 5.75), (-2.3, 5.5), (-2.3, 4.72)])
    zt(p, "Primary", [(-2.1, 4.75), (-2.1, 6.05), (-2.35, 6.35), (-3.2, 6.45), (-3.55, 6.25), (-3.6, 5.9), (-3.2, 5.2), (-2.6, 4.78)])
    zt(p, "Accent", [(-3.5, 5.5), (-3.56, 6.0), (-3.75, 5.95), (-3.8, 5.6), (-3.7, 5.45)])
    for i in range(12):
        a = TAU * i / 12 + 0.1
        p.bolt(frame(P2(a, 6.05, -2.05), (1, 0, 0), (0, 1, 0)), 0, 0, 0, 0.27)
    zt(p, "Hardware", [(1.9, 4.2), (1.9, 5.2), (2.3, 5.3), (2.6, 5.1), (2.6, 4.2)])
    zt(p, "Hardware", [(1.2, 0.4), (1.2, 4.9), (1.6, 4.9), (1.6, 0.4)])
    # the wheel, milled from one block: seven long blades, seven short ones between them, balance cuts in the back disc
    w = b.node("wheel", (0, 0, 0), None, 0.03)
    prof = [(1.0, 4.35), (0.7, 4.4), (0.35, 3.6), (-0.3, 2.3), (-1.2, 1.45), (-2.2, 1.1), (-2.75, 1.0)]
    w.loft("Secondary", FLAT, [[(math.cos(TAU * i / 40) * r, math.sin(TAU * i / 40) * r, z) for i in range(40)] for z, r in prof])
    spun(w, "Accent", (0, 0, -2.7), (0, 0, -3.35), [(0, 0.85), (0.25, 0.85), (0.3, 0.7), (0.8, 0.7), (1, 0.5)], 6)

    def blade(a0, long):  # from the edge of the disc in to the nose, leaning more and more into the turn
        low, high = [], []
        N = 13
        for k in range(N):
            u = k / (N - 1) * (1 if long else 0.62)
            z = 0.62 - 3.1 * u**1.15
            rh = 1.05 + 3.3 * (1 - u) ** 2.1
            rt = 4.42 if u > 0.28 else 4.42
            a = a0 + 1.15 * u**1.25
            top = max(z - (1.0 + 0.3 * u), -2.95)
            th = 0.075
            low.append((rh, a, z))
            high.append((4.42 if u > 0.18 else 4.42, a + 0.30 * u + 0.10, z - 0.12 if u > 0.3 else z - 0.9 * (1 - u) * 0.6))
        rings = []
        for (r0, a, z0), (r1, a1, z1) in zip(low, high):
            h = 0.10
            rings.append(
                [
                    tuple(P2(a - h / r0, r0 - 0.15, z0)),
                    tuple(P2(a1 - h * 0.6 / r1, r1, z1)),
                    tuple(P2(a1 + h * 0.6 / r1, r1, z1)),
                    tuple(P2(a + h / r0, r0 - 0.15, z0)),
                ]
            )
        w.loft("Detail", FLAT, rings)

    for i in range(7):
        blade(TAU * i / 7, True)
        blade(TAU * (i + 0.5) / 7, False)
    # on top: the mount is an open spider, so that the snail and the housing with its cooling fins show from above too
    for k in range(5):
        spun(
            p,
            "Secondary" if k % 2 == 0 else "Hardware",
            (0, 0, 1.55 + k * 0.26),
            (0, 0, 1.55 + k * 0.26 + (0.13 if k % 2 == 0 else 0.26)),
            [(0, 4.05 - k * 0.16), (1, 4.05 - k * 0.16)] if k % 2 == 0 else [(0, 3.2), (1, 3.2)],
            36,
        )
    spun(p, "Hardware", (0, 0, 2.6), (0, 0, 4.0), [(0, 2.5), (0.3, 3.0), (0.6, 3.1), (0.62, 3.5), (0.95, 3.5), (1, 3.3)], 8)
    for i in range(4):
        e = P2(TAU * (i + 0.5) / 4, 1)
        t = e.cross(Vector(Z))
        p.bent(
            "Hardware",
            [e * 2.6 + Vector((0, 0, 3.4)), e * 5.2 + Vector((0, 0, 3.55)), e * 7.6 + Vector((0, 0, 3.55))],
            [2.2, 1.5, 1.9],
            0.75,
            t,
            0.15,
        )
        spun(
            p, "Hardware", e * 7.6 + Vector((0, 0, 2.7)), e * 7.6 + Vector((0, 0, 4.0)), [(0, 0.7), (0.3, 0.9), (0.6, 1.25), (1, 1.25)], 12
        )
        p.bolt(frame(e * 5.3 + Vector((0, 0, 3.9)), X, Y), 0, 0, 0, 0.3)
        spun(p, "Accent", e * 7.6 + Vector((0, 0, 3.05)), e * 7.6 + Vector((0, 0, 3.3)), ring(0.8, 1.32, 0.25, 0.06), 12)
    # braided oil and water lines with screwed ends, the way a tuner builds it
    braid(p, [P2(1.6, 2.8, 2.2), P2(1.75, 4.6, 2.9), P2(2.0, 6.6, 3.1), P2(2.3, 8.4, 2.4), P2(2.5, 9.2, 0.8)], 0.27, "Red")
    braid(p, [P2(1.9, 2.8, 2.1), P2(2.15, 4.4, 3.2), P2(2.45, 6.4, 3.3), P2(2.8, 8.2, 2.6), P2(3.0, 9.0, 1.0)], 0.27, "Primary")
    braid(p, [P2(4.9, 3.0, 2.0), P2(5.0, 5.2, 2.9), P2(4.7, 7.4, 3.0), P2(4.35, 8.6, 2.2)], 0.2, "Red")

    # cast ribs across the snail, weld beads at the joints, and a row of louvers on its flank
    def at_(q):
        r = 0.62 + 1.98 * q**0.85
        a = A0 + TAU * q * 0.985
        e = P2(a, 1)
        return r, e, P2(a + math.pi / 2, 1), e * (IN + r) + Vector((0, 0, ZC))

    def ringpts(q, k, a0=0, a1=TAU, n=26):
        r, e, t0, c0 = at_(q)
        return [c0 + (e * math.cos(a0 + (a1 - a0) * i / n) + Vector(Z) * math.sin(a0 + (a1 - a0) * i / n)) * (r + k) for i in range(n + 1)]

    for q in [0.10 + 0.033 * i for i in range(6)] + [0.345 + 0.036 * i for i in range(5)] + [0.77 + 0.036 * i for i in range(6)]:
        pipe(p, "Secondary", ringpts(q, 0.17, -1.9, 1.9, 20), 0.10, 6, 1)
    for q in (0.303, 0.322, 0.523, 0.542, 0.723, 0.742):
        bead(p, ringpts(q, 0.15), 0.09, "Accent", 1)
    r, e, t0, c0 = at_(0.63)  # the painted sleeve carries a badge, stripes and two hood pins
    for w_, ch in ((-0.55, "Ivory"), (0.55, "Ivory")):
        p.bent(
            ch,
            [
                at_(q)[3] + (at_(q)[1] * math.cos(w_) + Vector(Z) * math.sin(w_)) * (at_(q)[0] + 0.19)
                for q in (0.555, 0.59, 0.63, 0.67, 0.712)
            ],
            [0.42] * 5,
            0.08,
            t0.cross(e * math.cos(w_) + Vector(Z) * math.sin(w_)),
            0.02,
        )
    label(p, face(c0 + e * (r + 0.15), t0, Vector(Z), e), 2.6, 1.0, "Gold", 2, 3)
    gauge(
        p,
        face(
            at_(0.88)[3] + (at_(0.88)[1] * 0.5 + Vector(Z) * 0.86) * (at_(0.88)[0] + 0.3),
            at_(0.88)[2],
            at_(0.88)[1],
            (at_(0.88)[1] * 0.5 + Vector(Z) * 0.86),
        ),
        0.85,
        "Accent",
    )
    # a slotted heat shield stands off the widest bend, on bolts, and the straight snout carries clamps, a plate and stripes
    for w0 in (-0.95, -0.35, 0.25):
        d_ = lambda q, w_, k: at_(q)[3] + (at_(q)[1] * math.cos(w_) + Vector(Z) * math.sin(w_)) * (at_(q)[0] + k)
        qs = [0.775 + 0.165 * i / 8 for i in range(9)]
        p.bent(
            "Primary" if w0 != -0.35 else "Hardware",
            [d_(q, w0 + 0.27, 0.42) for q in qs],
            [1.32] * 9,
            0.14,
            [at_(q)[1] * -math.sin(w0 + 0.27) + Vector(Z) * math.cos(w0 + 0.27) for q in qs],
            0.03,
        )
        for i in range(6):
            q = 0.79 + 0.028 * i
            n1_ = at_(q)[1] * math.cos(w0 + 0.27) + Vector(Z) * math.sin(w0 + 0.27)
            p.slab(
                "Accent" if w0 == -0.35 else "Hardware",
                face(d_(q, w0 + 0.27, 0.47), at_(q)[2], at_(q)[1] * -math.sin(w0 + 0.27) + Vector(Z) * math.cos(w0 + 0.27), n1_),
                box(-0.17, -0.42, 0.17, 0.42, 0.1),
                0.08,
                0.02,
            )
        for q in (0.782, 0.933):
            p.bolt(
                face(d_(q, w0 + 0.27, 0.46), at_(q)[2], Vector(Z), at_(q)[1] * math.cos(w0 + 0.27) + Vector(Z) * math.sin(w0 + 0.27)),
                0,
                0,
                0,
                0.19,
            )
    e_, E3 = P2(aE, 1), lambda w_: P2(aE, 1) * math.cos(w_) + Vector(Z) * math.sin(w_)
    up_ = lambda w_: P2(aE, 1) * -math.sin(w_) + Vector(Z) * math.cos(w_)
    for d in (0.55, 3.35):
        spun(p, "Hardware", S(d - 0.17), S(d + 0.17), ring(2.6, 2.98, 0.34, 0.07), 36)
        [p.bolt(face(S(d) + E3(TAU * i / 10) * 2.96, TS, up_(TAU * i / 10), E3(TAU * i / 10)), 0, 0, 0, 0.15) for i in range(10)]
    for w_, k in ((-0.25, 0), (2.9, 1)):
        label(p, face(S(1.95) + E3(w_) * 2.74, TS, up_(w_), E3(w_)), 2.0, 1.5, "Gold" if k == 0 else "Red", 4, 12 + k)
    for w_ in (0.75, -1.25, 1.9):
        stripes(p, face(S(1.95) + E3(w_) * 2.72, TS, up_(w_), E3(w_)), 2.1, 0.55, 5)
    for i in range(4):
        a_ = -0.25 + 0.0
        spun(p, "Hardware", S(1.0 + i * 0.62) + E3(0.30) * 2.7, S(1.0 + i * 0.62) + E3(0.30) * 2.9, [(0, 0.2), (1, 0.16)], 10)
    # the blow-off valve: a red cap on a spring, between two flanges
    r, e, t0, c0 = at_(0.955)
    d = (e * 0.75 + Vector(Z) * 0.66).normalized()
    o = c0 + d * (r + 0.1)
    spun(p, "Hardware", o, o + d * 0.7, [(0, 0.75), (0.3, 0.75), (0.35, 1.0), (1, 1.0)], 20)
    spring(p, o + d * 0.6, o + d * 1.5, 0.62, 4, 0.11, "Detail")
    spun(p, "Red", o + d * 1.4, o + d * 1.95, [(0, 1.0), (0.2, 1.1), (0.8, 1.05), (1, 0.7)], 20)
    # a second, smaller wheel in the snout, in front of the grille, so the way in is alive as well
    n_ = b.node("fan", tuple(S(5.55)), None, 0.02)
    t = TS
    spun(n_, "Accent", -t * 0.3, t * 0.75, [(0, 0.75), (0.4, 0.7), (0.8, 0.4), (1, 0.1)], 20)
    for i in range(9):
        a = TAU * i / 9
        u = (e_ := P2(aE, 1)) * math.cos(a) + Vector(Z) * math.sin(a)
        v = t.cross(u)
        n_.bent(
            "Detail",
            [u * 0.6 - t * 0.1, u * 1.5, u * 2.3 + t * 0.12],
            [0.85, 1.05, 1.25],
            0.09,
            [t * 0.75 + v * 0.65, t * 0.6 + v * 0.8, t * 0.45 + v * 0.9],
            0.03,
        )
    # the pipe stays open at the snout: a dark throat behind the fan
    spun(n0 := b.node("throat"), "Hardware", S(3.0), S(3.3), [(0, 2.6), (1, 2.6)], 28)
    # in the free corner: a finned cooler with two lines to the housing
    a = math.pi * 0.75
    e = P2(a, 1)
    t = P2(a + math.pi / 2, 1)
    f = face(e * 8.3 + Vector((0, 0, 0.3)), t, Vector(Z), e)
    p.slab("Hardware", f, box(-3.6, -2.1, 3.6, 2.1, 0.3), 1.9, 0.15)
    for k in range(17):
        x = -3.0 + k * 0.375
        p.slab("Detail", f @ Matrix.Translation((x, 0, 1.75)), box(-0.07, -1.65, 0.07, 1.65), 0.45, 0.02)
    for s_ in (1, -1):
        p.slab("Primary", f @ Matrix.Translation((s_ * 3.6, 0, 0.15)), box(-0.55, -2.0, 0.55, 2.0, 0.25), 2.05, 0.12)
        p.slab("Accent", f @ Matrix.Translation((0, s_ * 1.85, 0.3)), box(-3.0, -0.16, 3.0, 0.16), 1.95, 0.05)
        p.bolt(f @ Matrix.Translation((s_ * 3.6, 1.2, 2.2)), 0, 0, 0, 0.22)
        p.bolt(f @ Matrix.Translation((s_ * 3.6, -1.2, 2.2)), 0, 0, 0, 0.22)
    for s_ in (1, -1):
        p.slab(
            "Hardware",
            frame(e * 5.4 + t * (s_ * 2.0) + Vector((0, 0, -0.5)), t, Vector(Z))
            if False
            else face(e * 6.0 + t * s_ * 2.0 + Vector((0, 0, 0.3)), t, Vector(Z), e),
            box(-0.35, -1.2, 0.35, 1.2, 0.1),
            2.6,
            0.08,
        )
        braid(
            p,
            [f @ Vector((s_ * 3.6, 1.9, 1.0)), f @ Vector((s_ * 3.4, 2.9, 0.4)), P2(a + s_ * 0.30, 6.6, 3.0), P2(a + s_ * 0.32, 3.9, 2.6)],
            0.24,
            "Red" if s_ > 0 else "Primary",
        )
    # neon under the lip, as under a street racer
    g_ = b.node("neon", (0, 0, 0), None, 0)
    g_.loft(
        "Glow",
        FLAT,
        [
            [(math.cos(TAU * i / 64) * r, math.sin(TAU * i / 64) * r, z) for i in range(64)]
            for z, r in ((-3.62, 6.0), (-3.82, 6.12), (-3.95, 6.0), (-3.82, 5.86), (-3.62, 6.0))
        ],
        False,
    )
    for i in range(8):
        e = P2(TAU * i / 8 + 0.2, 1)
        p.slab(
            "Hardware",
            frame(e * 5.72 - e.cross(Vector(Z)) * -0.25 + Vector((0, 0, -4.02)), e, e.cross(Vector(Z)) * -1),
            box(0, 0, 0.62, 0.5, 0.05),
            0.36,
            0.05,
        )
    b.shine = dict(
        Primary=(0.35, 0.28),
        Secondary=(0.8, 0.34),
        Accent=(0.55, 0.32),
        Detail=(0.9, 0.22),
        Red=(0.4, 0.3),
        Gold=(0.3, 0.4),
        Ivory=(0.1, 0.4),
        Copper=(0.95, 0.3),
    )
    # the actuator: a round can on a bracket, with a rod to the wastegate lever. Heat has tinted this side
    e = P2(4.0, 1)
    t2 = P2(4.0 + math.pi / 2, 1)
    k0 = e * 7.6 + Vector((0, 0, 2.6))
    spun(
        p,
        "Accent",
        k0 - t2 * 2.4,
        k0 - t2 * 0.9,
        [(0, 0.9), (0.1, 1.25), (0.42, 1.3), (0.46, 1.5), (0.56, 1.5), (0.6, 1.3), (0.9, 1.2), (1, 0.8)],
        24,
    )
    spun(p, "Detail", k0 - t2 * 0.9, k0 + t2 * 2.3, [(0, 0.16), (0.7, 0.16), (0.71, 0.3), (0.8, 0.3), (0.81, 0.16), (1, 0.16)], 10)
    p.slab("Hardware", frame(k0 - t2 * 1.6 - Vector((0, 0, 1.6)) - e * 0.4, t2, Z), box(-0.7, 0, 0.7, 1.2, 0.1), 0.4, 0.08)
    p.slab(
        "Hardware",
        frame(k0 + t2 * 2.2 - Vector((0, 0, 1.5)) - e * 0.2, t2, Z),
        [(-0.45, 0), (0.45, 0), (0.3, 1.75), (-0.3, 1.75)],
        0.35,
        0.08,
    )
    chips(p, 20, 3, "Primary")
    chips(p, 14, 6, "Accent", 0.7)
    # The snail is longer on one side, so it moves over as far as the block needs. Its wheel spins, so it stays round.
    b.round = (0, 1)
    for _, _, at, _ in b.nodes:
        at.x -= 0.88
    return b
