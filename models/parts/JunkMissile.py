"""Junk missile, "Roman Candle". A giant skyrocket on a rack of scaffold pipe and pallet wood. y is forward, the mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#c92f24",
    Secondary="#eadcb4",
    Accent="#2456b8",
    Hardware="#1d1a18",
    Detail="#c3cbd0",
    Copper="#d09030",
    Red="#d81f17",
    Gold="#ff7d12",
    Ivory="#e3c57e",
    Foam="#b9813f",
)
MESHES = meshes()
GLOW = "#ff8a4c"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("JunkMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(7)
    CX, CZ, R = 2.9, 1.5, 2.45
    V3 = Vector

    def P(a, r, y):
        return V3((CX + math.cos(a) * r, y, CZ + math.sin(a) * r))

    def E(a):
        return V3((math.cos(a), 0, math.sin(a)))

    def T(a):
        return V3((-math.sin(a), 0, math.cos(a)))

    def sector(q, ch, y0, y1, r0, r1, a0, a1, n=40, jag=0.0):
        """A thick piece of a tube around the rocket's axis, with torn ends if asked."""
        d = random.Random(int(y0 * 7 + a0 * 13) + 99)
        rings = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            j = d.uniform(-jag, jag)
            rings.append(
                [
                    tuple(P(a, r0, y0 + j)),
                    tuple(P(a, r1 - 0.08, y0 + j)),
                    tuple(P(a, r1, y0 + j + 0.08)),
                    tuple(P(a, r1, y1 + j - 0.08)),
                    tuple(P(a, r1 - 0.08, y1 + j)),
                    tuple(P(a, r0, y1 + j)),
                ]
            )
        q.loft(ch, F, rings)

    def cyl(q, ch, y0, y1, prof, sides=48):
        spun(q, ch, (CX, y0, CZ), (CX, y1, CZ), prof, sides)

    def around(q, ch, y0, y1, r0, r1, c=0.1, sides=48):
        hoop(q, ch, y0, y1, r0, r1, c, sides, Matrix.Translation((CX, 0, CZ)))

    # ---- the rocket: a wound cardboard tube in bands, with a torn window that shows the stars packed inside
    W0, W1 = math.radians(6), math.radians(54)  # the torn opening, on the outer side and up
    around(p, "Secondary", -6.2, -0.2, R - 0.45, R)
    sector(p, "Secondary", -0.2, 3.9, R - 0.4, R, W1, W0 + TAU, 44)
    around(p, "Secondary", 3.9, 6.0, R - 0.45, R)
    for y0, y1, ch in ((-5.8, -4.3, "Accent"), (-4.05, -3.7, "Primary"), (4.5, 5.7, "Accent")):
        around(p, ch, y0, y1, R - 0.1, R + 0.14, 0.07)
    sector(p, "Primary", -0.95, -0.25, R - 0.1, R + 0.14, W1 + 0.05, W0 + TAU - 0.05, 44)
    # torn edges of the cardboard: flaps bent out, and the layers that show
    for a, s in ((W0, -1), (W1, 1)):
        for i in range(6):
            y = 0.1 + i * 0.64 + rr.uniform(-0.1, 0.1)
            e, t = E(a), T(a)
            o = P(a, R - 0.2, y)
            lift = rr.uniform(0.2, 0.75)
            p.bent(
                "Secondary" if i % 3 else "Foam",
                [o + t * s * 0.05, o + t * s * -0.12 + e * (0.2 + lift * 0.4), o + t * s * (-0.05 - lift * 0.5) + e * (0.25 + lift * 0.7)],
                [0.62, 0.45, 0.08],
                0.14,
                (0, 1, 0),
                0.02,
            )
    for y, s in ((-0.15, 1), (3.85, -1)):
        for i in range(5):
            a = W0 + (W1 - W0) * (i + 0.5) / 5
            lift = rr.uniform(0.1, 0.55)
            o = P(a, R - 0.2, y)
            p.bent("Secondary", [o, o + E(a) * (0.25 + lift * 0.5) + V3((0, -s * lift * 0.5, 0))], [0.55, 0.08], 0.12, T(a), 0.02)
    cyl(p, "Hardware", -5.8, 5.8, [(0, 0.8), (0.04, 1.15), (0.96, 1.15), (1, 0.8)], 24)
    for y in (0.5, 1.9, 3.3):
        around(p, "Foam", y - 0.12, y + 0.12, 1.05, 1.3, 0.04, 24)
    # the stars: pressed pellets of powder, wrapped, stacked around the burst charge. Some of them smoulder
    g = b.node("stars", (0, 0, 0))
    d = random.Random(3)
    for k in range(6):
        for j in range(5):
            a = W0 - 0.1 + (W1 - W0 + 0.2) * (j + (k % 2) * 0.5) / 4.6
            y = 0.2 + k * 0.66
            c = P(a + d.uniform(-0.04, 0.04), 1.6 + d.uniform(-0.1, 0.2), y)
            if (k * 3 + j) % 4 == 0:
                g.ball("Glow", c, 0.3 + d.uniform(-0.04, 0.05), 10)
            else:
                p.ball(("Hardware", "Copper", "Hardware", "Foam")[(k + j * 3) % 4], c, 0.33 + d.uniform(-0.04, 0.05), 8)

    # raised stars, printed once and now faded
    def star(a, y, r, ch="Secondary", h=0.2, turn=0.0, rad=R):
        f = face(P(a, rad - 0.05, y), T(a), Y, E(a))
        pts = [
            (
                math.cos(TAU * i / 10 + math.pi / 2 + turn) * (r if i % 2 == 0 else r * 0.45),
                math.sin(TAU * i / 10 + math.pi / 2 + turn) * (r if i % 2 == 0 else r * 0.45),
            )
            for i in range(10)
        ]
        p.slab(ch, f, pts, h, 0.05)

    for i, a in enumerate((-0.9, 1.55, 2.5, 3.5, 4.4, -0.2)):
        star(a, -2.4 + (i % 2) * 0.6, 0.82 if i % 2 else 1.05, "Primary" if i % 3 else "Accent", 0.22, i * 0.4)
    for i, a in enumerate((1.6, 2.35, 3.2, 4.1, 4.9)):
        star(a, 1.3 + (i % 2) * 1.9, 1.15 if i % 2 == 0 else 0.75, "Primary", 0.2, i * 0.7)
        star(a + 0.35, 3.4 - (i % 2) * 2.4, 0.45, "Accent", 0.18, i)
    star(-0.85, 1.6, 1.15, "Primary", 0.22, 0.3)
    star(-0.75, 3.8, 0.6, "Accent", 0.18, 0.9)
    star(1.5, 3.3, 0.7, "Accent", 0.2)
    for y in (-4.05, 5.4):
        for i in range(14):
            star(TAU * i / 14 + 0.1, y, 0.34, "Secondary", 0.18, 0, R + 0.14)
    # ---- the head: a fatter shell case, a paper skirt, and the cone glued on
    cyl(p, "Primary", 5.9, 7.7, [(0, R + 0.05), (0.1, R + 0.35), (0.16, R + 0.42), (0.9, R + 0.42), (1, R + 0.25)])
    around(p, "Secondary", 6.3, 6.55, R + 0.3, R + 0.54, 0.06)
    around(p, "Secondary", 7.3, 7.55, R + 0.3, R + 0.54, 0.06)
    for i in range(16):
        a = TAU * i / 16
        star(a, 6.92, 0.36, "Secondary", 0.16, 0, R + 0.42)
        p.bent("Secondary" if i % 2 else "Accent", [P(a, R + 0.3, 6.05), P(a, R + 0.55, 5.35)], [1.05, 0.05], 0.1, T(a), 0.02)
    cyl(p, "Secondary", 7.6, 8.1, [(0, R + 0.35), (0.3, R + 0.7), (0.7, R + 0.7), (1, R + 0.4)])
    for y0, y1, r0, r1, ch in (
        (8.1, 9.2, 2.75, 2.15, "Primary"),
        (9.2, 9.65, 2.18, 1.9, "Secondary"),
        (9.65, 10.7, 1.87, 1.2, "Primary"),
        (10.7, 11.05, 1.23, 1.0, "Accent"),
        (11.05, 11.8, 0.97, 0.35, "Primary"),
    ):
        cyl(p, ch, y0, y1, [(0, r0 - 0.1), (0.12, r0), (1, r1)], 28)
    cyl(p, "Copper", 11.75, 12.0, [(0, 0.36), (0.6, 0.34), (1, 0.12)], 12)
    for i in range(3):  # tape that holds the cone, peeling
        a = 0.2 + i * 2.1
        p.bent(
            "Ivory",
            [P(a, R + 0.5, 7.9), P(a + 0.1, 2.55, 8.75), P(a + 0.2, 1.98, 9.7), P(a + 0.33, 1.45, 10.5)],
            [0.7, 0.75, 0.65, 0.5],
            0.09,
            [T(a)] * 4,
            0.02,
        )
    # ---- the base: a clay choke with the nozzle, and four plywood fins with tin edges
    cyl(p, "Foam", -6.75, -6.1, [(0, R - 0.5), (0.5, R + 0.12), (1, R + 0.1)])
    cyl(p, "Ivory", -7.15, -6.6, [(0, 1.9), (0.4, 2.35), (1, 2.45)], 32)
    tube(p, "Hardware", [(-7.65, 0.7), (-7.65, 1.35), (-7.4, 1.6), (-7.0, 1.6), (-7.0, 0.7)], 28, Matrix.Translation((CX, 0, CZ)))
    boltring(p, (CX, -7.15, CZ), X, Z, 1.9, 8, 0.2)
    nz = b.node("throat", (CX, -7.35, CZ))
    spun(nz, "Glow", (0, 0, 0), (0, 0.3, 0), [(0, 0.72), (1, 0.6)], 24)
    b.spots["throat"] = [CX, -7.7, CZ]
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        e, t = E(a), T(a)
        f = face(P(a, R - 0.1, -6.1), e, Y, t)
        o = [(0, 0), (3.2, -1.2), (3.45, 0.7), (1.9, 3.3), (0, 5.6)]
        p.slab("Primary", f @ Matrix.Translation((0, 0, -0.16)), o, 0.32, 0.06)
        for s in (1, -1):
            fs = face(P(a, R - 0.1, -6.1) + t * s * 0.14, e, Y, t * s)
            p.slab("Secondary", fs, [(0.4, 0.4), (2.6, -0.4), (2.8, 0.8), (1.6, 2.8), (0.4, 4.0)], 0.12, 0.03)
            p.slab("Accent", fs @ Matrix.Translation((0, 0, 0.08)), [(0.9, 0.9), (2.1, 0.4), (2.2, 1.0), (1.3, 2.4), (0.9, 2.8)], 0.1, 0.02)
            for k in range(4):
                p.rivet(fs, 0.35, 0.5 + k * 0.9, 0.1, 0.13)
        pipe(p, "Detail", [P(a, R + 0.0, -6.1), P(a, R + 3.1, -7.3), P(a, R + 3.35, -5.4), P(a, R + 1.8, -2.8), P(a, R, -0.5)], 0.17, 8, 1)
        p.slab("Detail", frame(P(a, R + 0.02, -5.8) - t * 0.45, t, Y), box(0, 0, 0.9, 4.4, 0.15), 0.14, 0.03)
    # ---- the guide stick: a long square lath lashed along the outer side with wire
    SA = math.radians(-13)
    e, t = E(SA), T(SA)
    sr = R + 0.72

    def lath(y0, y1, w0, w1, ch):
        p.loft(
            ch,
            F,
            [
                [
                    tuple(P(SA, sr, y) + e * sx * w + t * sz * w)
                    for sx, sz in ((-1, -0.72), (-0.72, -1), (0.72, -1), (1, -0.72), (1, 0.72), (0.72, 1), (-0.72, 1), (-1, 0.72))
                ]
                for y, w in ((y0, w0), (y1, w1))
            ],
        )

    lath(-11.9, -11.4, 0.28, 0.4, "Foam")
    lath(-11.4, 3.6, 0.4, 0.4, "Foam")
    lath(-11.0, -10.0, 0.46, 0.46, "Primary")
    lath(-9.7, -9.35, 0.46, 0.46, "Accent")
    lath(3.0, 4.0, 0.48, 0.36, "Detail")
    for y in (-4.9, 0.1, 2.6):
        for k in range(4):
            yy = y + k * 0.2
            pipe(
                p,
                "Detail",
                [
                    P(SA - 0.2, R + 0.05, yy),
                    P(SA - 0.17, sr + 0.5, yy),
                    P(SA, sr + 0.66, yy),
                    P(SA + 0.17, sr + 0.5, yy),
                    P(SA + 0.2, R + 0.05, yy),
                ],
                0.09,
                6,
                3,
            )
        p.bent("Detail", [P(SA, sr + 0.7, y + 0.65), P(SA - 0.09, sr + 0.75, y + 1.15)], [0.16, 0.1], 0.1, t, 0.02)
    for y in (-8.0, -7.4, -2.0):
        p.rivet(face(P(SA, sr, y) + e * 0.46, t, Y, e), 0, 0, 0, 0.14)

    # ---- the rack: galvanized scaffold pipe joined with couplers, a pallet-wood deck and saddles
    def tubing(a, b_, r=0.42):
        a, b_ = V3(a), V3(b_)
        d_ = (b_ - a).normalized()
        spun(p, "Detail", a, b_, [(0, r), (1, r)], 14)
        for q_, s in ((a, -1), (b_, 1)):
            spun(p, "Hardware", q_ - d_ * s * 0.1, q_ + d_ * s * 0.12, [(0, r * 1.12), (0.7, r * 1.12), (1, r * 0.8)], 14)

    def coupler(at, u, v):
        at, u, v = V3(at), V3(u).normalized(), V3(v).normalized()
        for d_ in (u, v):
            spun(p, "Hardware", at - d_ * 0.62, at + d_ * 0.62, [(0, 0.5), (0.08, 0.66), (0.92, 0.66), (1, 0.5)], 12)
        n = u.cross(v)
        for s in (1, -1):
            p.slab(
                "Hardware",
                frame(at + n * s * 0.5 - u * 0.42, u, n.cross(u) * s) if False else face(at + n * s * 0.45, u, v, n * s),
                box(-0.45, -0.45, 0.45, 0.45, 0.12),
                0.34,
                0.07,
            )
            p.bolt(face(at + n * s * 0.45, u, v, n * s), 0, 0, 0.34, 0.24, "Copper")

    XI, XO, ZB, ZT = -3.7, 4.7, -4.6, 4.9
    for x, z in ((XI, ZB), (XO, ZB), (XI, ZT)):
        tubing((x, -7.4, z), (x, 6.6, z))
    for y in (-4.8, 2.6):
        tubing((XI - 0.1, y, ZB - 0.85), (XI - 0.1, y, ZT + 0.9))  # upright at the mech side
        tubing((-5.2, y, ZB + 0.85), (6.4, y, ZB + 0.85))  # cross bar under the deck
        tubing((-5.0, y, ZT - 0.85), (0.3, y, ZT - 0.85))  # arm that reaches over
        coupler((XI, y, ZB), (0, 1, 0), (0, 0, 1))
        coupler((XI, y, ZT), (0, 1, 0), (0, 0, 1))
        coupler((XO, y, ZB), (0, 1, 0), (1, 0, 0))
    tubing((XI - 0.75, -4.6, ZB + 0.3), (XI - 0.75, 2.4, ZT - 0.3), 0.3)
    coupler((XI - 0.5, -2.5, 0.3), (0, 0.6, 0.8), (1, 0, 0)) if False else None
    # mounting: the bearing, a steel plate and two flange feet
    lug(p, (-8, -1.6, 0), (-5.6, -1.6, 0), 2.9)
    p.slab("Hardware", frame((-5.7, -1.6, 0), (0, 1, 0), (0, 0, 1)), box(-5.6, -3.6, 4.0, 3.6, 0.9), 0.9, 0.15)
    p.slab("Accent", frame((-4.85, -1.6, 0), (0, 1, 0), (0, 0, 1)), box(-5.0, -2.9, 3.4, 2.9, 0.7), 0.3, 0.08)
    for y in (-5.9, 1.6):
        for z in (-2.4, 2.4):
            p.bolt(frame((-4.55, y, z), (0, 1, 0), (0, 0, 1)), 0, 0, 0, 0.34)
    # deck planks of a pallet, with gaps and nails. They show from below
    for i, x in enumerate((-2.55, -0.5, 1.55, 3.6)):
        y0, y1 = -7.0 + (i % 2) * 0.5 - (i == 3) * 0.3, 3.0 + (i % 3) * 0.35
        p.slab(
            "Foam",
            frame((x, y0, ZB + 0.42), (1, 0, 0), (0, 1, 0)),
            [(-0.85, 0), (0.85, 0), (0.85, y1 - y0 - 0.5), (0.3, y1 - y0 - 0.2), (0.5, y1 - y0), (-0.85, y1 - y0)],
            0.42,
            0.08,
        )
        for y in (-4.8, 2.6):
            for s in (-0.45, 0.45):
                p.rivet(frame((x + s, y, ZB + 0.42), (1, 0, 0), (0, -1, 0)), 0, 0, 0, 0.12)
    for y in (-4.0, 3.6):  # saddles sawn from pallet blocks, the tube rests in them
        arcpts = [(math.cos(a) * (R + 0.12), math.sin(a) * (R + 0.12)) for a in [math.radians(318 - i * 12) for i in range(9)]]
        o = [(-2.3, -6.0), (2.3, -6.0), (2.2, -2.1)] + arcpts + [(-2.2, -1.7)]
        p.slab("Foam", frame((CX, y + 0.55, CZ), (1, 0, 0), (0, 0, 1)), o, 1.0, 0.12)
        for s in (-1, 1):
            p.slab("Hardware", frame((CX + s * 1.7, y + 0.68, CZ - 6.0), (1, 0, 0), (0, 0, 1)), box(-0.28, 0, 0.28, 2.6, 0.06), 1.26, 0.05)
            p.bolt(frame((CX + s * 1.7, y - 0.68, CZ - 4.7), (1, 0, 0), (0, 0, 1)), 0, 0, 0, 0.26)

    # ---- two orange ratchet straps around the tube and over the top pipe
    def strap(y, side):
        around(p, "Gold", y - 0.5, y + 0.5, R + 0.05, R + 0.27, 0.05)
        around(p, "Hardware", y - 0.06, y + 0.06, R + 0.2, R + 0.31, 0.02)
        a = math.radians(104)
        e, t = E(a), T(a)
        f = face(P(a, R + 0.2, y), t, Y, e)
        p.slab("Hardware", f, box(-1.0, -0.62, 1.0, 0.62, 0.2), 0.34, 0.08)
        for s in (-1, 1):
            p.slab("Detail", f @ Matrix.Translation((0, s * 0.5, 0.2)), box(-0.9, -0.1, 0.9, 0.1, 0.03), 0.55, 0.05)
        spun(p, "Detail", f @ V3((0.25, -0.75, 0.62)), f @ V3((0.25, 0.75, 0.62)), [(0, 0.2), (1, 0.2)], 10)
        p.bent("Gold", [f @ V3((0.3, 0, 0.72)), f @ V3((-0.6, 0, 1.05)), f @ V3((-1.45, 0, 1.0))], [0.95, 0.95, 0.8], 0.2, (0, 1, 0), 0.05)
        p.bent(
            "Gold",
            [
                P(a + 0.28, R + 0.3, y),
                V3((XI + 0.5, y, ZT + 0.45)),
                V3((XI - 0.55, y, ZT + 0.05)),
                V3((XI - 0.7, y + side * 0.3, ZT - 1.6)),
                V3((XI - 0.95, y + side * 0.9, ZT - 2.6)),
            ],
            [0.95] * 5,
            0.16,
            (0, 1, 0),
            0.04,
        )

    strap(-1.55, -1)
    strap(4.2, 1)
    # ---- the fire bucket full of sand, hung under the nose, and its little shovel
    BX, BY = 0.4, 7.4
    spun(p, "Detail", (BX, BY, -6.95), (BX, BY, -3.75), [(0, 1.3), (0.03, 1.55), (0.97, 1.95), (1, 1.9)], 28)
    for t_, r in ((0.1, 1.64), (0.55, 1.82), (0.97, 2.05)):
        spun(
            p,
            "Red" if t_ == 0.55 else "Hardware",
            (BX, BY, -6.95 + 3.2 * t_ - 0.2),
            (BX, BY, -6.95 + 3.2 * t_ + (0.45 if t_ == 0.55 else 0.05)),
            [(0, r - 0.14), (0.15, r + 0.03), (0.85, r + 0.05), (1, r - 0.14)],
            28,
        )
    spun(p, "Ivory", (BX, BY, -3.8), (BX, BY, -3.15), [(0, 1.8), (0.45, 1.35), (0.8, 0.8), (1, 0.15)], 20)
    p.loop(
        "Hardware",
        [V3((BX + math.cos(a) * 2.0, BY, -3.75 + math.sin(a) * 1.7)) for a in [math.pi * i / 10 for i in range(11)]]
        + [V3((BX - 1.9, BY, -3.9))],
        0.1,
        6,
    )
    p.horn("Foam", [(BX + 0.3, BY + 0.2, -3.6), (BX + 1.6, BY + 1.5, -2.7)], [0.18, 0.18], 8)
    spun(p, "Red", (BX + 1.55, BY + 1.45, -2.73), (BX + 2.0, BY + 1.9, -2.42), [(0, 0.24), (0.8, 0.34), (1, 0.2)], 8)
    tubing((BX - 3.6, BY, -3.0), (BX + 0.3, BY, -1.9), 0.3)
    p.loop("Detail", [(BX - 0.1, BY - 0.1, -2.1), (BX + 0.1, BY, -1.9), (BX, BY + 0.1, -1.75)], 0.08, 6)
    # ---- the blowtorch on its own arm at the tail, aimed at the end of the fuse
    tip = V3((CX - 0.3, -9.6, CZ - 3.3))
    b.spots["tip"] = list(tip)
    base = V3((0.9, -10.1, -6.9))
    up = V3((0, 0, 1))
    spun(p, "Accent", base, base + up * 2.7, [(0, 0.9), (0.05, 1.25), (0.12, 1.32), (0.8, 1.32), (0.9, 1.05), (1, 0.55)], 24)
    for z in (0.55, 1.9):
        spun(p, "Secondary", base + up * z, base + up * (z + 0.28), [(0, 1.32), (0.2, 1.42), (0.8, 1.42), (1, 1.32)], 24)
    spun(p, "Copper", base + up * 2.65, base + up * 3.35, [(0, 0.5), (0.3, 0.5), (0.35, 0.66), (0.7, 0.66), (1, 0.42)], 8)
    spun(
        p,
        "Red",
        base + V3((0, 0, 3.0)) + V3((0.5, 0, 0)),
        base + V3((1.3, 0, 3.0)),
        [(0, 0.16), (0.55, 0.16), (0.6, 0.55), (0.85, 0.6), (1, 0.5)],
        8,
    )
    nozz = tip + V3((-0.75, -0.7, -1.25))
    d_ = (tip - nozz).normalized()
    pipe(p, "Copper", [base + up * 3.2, base + up * 3.7 + V3((0, -0.2, 0)), nozz - d_ * 1.3], 0.2, 10, 4)
    spun(p, "Copper", nozz - d_ * 1.35, nozz, [(0, 0.28), (0.3, 0.3), (0.35, 0.46), (0.92, 0.44), (1, 0.36)], 12)
    spun(p, "Hardware", nozz - d_ * 0.1, nozz + d_ * 0.04, [(0, 0.3), (1, 0.26)], 12)
    b.spots["nozzle"] = list(nozz)
    p.slab("Hardware", frame(base + V3((-1.6, 0.3, 0.1)), (1, 0, 0), (0, 1, 0)), box(0, -0.7, 3.0, 0.7, 0.2), 0.3, 0.06)
    tubing((-4.0, -7.0, ZB), (0.2, -10.1, -6.3), 0.3)
    # ---- the fuse: two twisted strands of paper from the choke to the flame
    from kit.kit import _curve

    C = _curve(
        [
            V3((CX, -7.3, CZ)),
            V3((CX, -8.6, CZ - 0.1)),
            V3((CX + 0.7, -9.4, CZ + 0.3)),
            V3((CX + 1.4, -9.9, CZ - 0.7)),
            V3((CX + 0.7, -10.2, CZ - 2.1)),
            tip,
        ],
        10,
    )
    for k, ch in ((0, "Secondary"), (1, "Primary")):
        pts = []
        for i, c in enumerate(C):
            tv = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized()
            u = tv.orthogonal().normalized()
            v = tv.cross(u)
            a = i * 0.75 + k * math.pi
            pts.append(c + (u * math.cos(a) + v * math.sin(a)) * 0.12)
        pipe(p, ch, pts, 0.19, 6, 1)
    b.spots["fuse"] = [list(c) for c in C[::5]] + [list(tip)]
    # ---- a warning plate with a flame, and a hand painted number plate
    f = face((XO + 0.45, -3.6, ZB - 0.1), Y, Z, X)
    stripes(p, f, 4.6, 0.8, 8, "Gold", "Hardware")
    f = face((XO + 0.45, 2.6, ZB - 0.1), Y, Z, X)
    label(p, f, 2.6, 1.3, "Secondary", 3, 4)
    for y, z in ((-7.6, ZT), (6.8, ZT)):
        spun(p, "Gold", (XI, y - 0.1, z), (XI, y + 0.35, z), [(0, 0.52), (0.7, 0.55), (1, 0.3)], 12)
    b.shine = dict(
        Primary=(0.05, 0.6),
        Secondary=(0, 0.72),
        Accent=(0.05, 0.58),
        Hardware=(0.5, 0.5),
        Detail=(0.85, 0.36),
        Copper=(0.9, 0.3),
        Red=(0.2, 0.4),
        Gold=(0.05, 0.55),
        Ivory=(0, 0.9),
        Foam=(0, 0.8),
    )
    chips(p, 40, 3, "Primary", 0.8)
    chips(p, 24, 5, "Accent", 0.7)
    return b
