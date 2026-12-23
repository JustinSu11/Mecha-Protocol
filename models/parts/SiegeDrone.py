"""Siege drone, "Kestrel". An armored hot air balloon with a gun tub. y forward, z up"""

from kit.specials import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#d65c14",
    Secondary="#e9d8ac",
    Accent="#c08a2a",
    Hardware="#1b1a1b",
    Detail="#a7a8a6",
    Gold="#d9a63a",
    Red="#b3251a",
    Ivory="#c9ad76",
    Foam="#a8905f",
    Copper="#c8763a",
)
MESHES = meshes()


def fire(co, _no):
    """The seams of the envelope are lit by the flame below: bright at the bottom, deep orange at the top."""
    k = min(1, max(0, (5.2 - co.z) / 4.8))
    flicker = 0.5 + 0.5 * noise.noise(co * 1.1)
    return (1.0, 0.45 + 0.5 * k * k + 0.1 * flicker, 0.3 + 0.55 * k * k)


SHADES = {"Glow": fire}
GLOW = "#ff704a"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("SiegeDrone", (12, 12, 12), PAINTS, MESHES)
    p = b.main
    V_ = Vector
    rr = random.Random(7)
    PROF = [(-1.25, 2.15), (-0.55, 3.25), (0.45, 4.55), (1.55, 5.22), (2.7, 5.4), (3.85, 4.95), (4.75, 3.9), (5.35, 2.55), (5.62, 1.15)]

    def rad(z):
        if z <= PROF[0][0]:
            return PROF[0][1]
        for (z0, r0), (z1, r1) in zip(PROF, PROF[1:]):
            if z <= z1:
                u = (z - z0) / (z1 - z0)
                return r0 + (r1 - r0) * u
        return PROF[-1][1]

    def P(a, z, o=0.0):
        r = rad(z) + o
        return V_((math.cos(a) * r, math.sin(a) * r, z))

    N = 14
    GAP = 0.062

    def panel(q, ch, a0, a1, z0, z1, lo=0.3, hi=0.06, th=0.2, na=4, nz=3):
        """One lapped plate of a gore: its lower edge stands off further than its upper edge, and its middle bulges."""
        rings = []
        for k in range(nz + 1):
            u = k / nz
            z = z0 + (z1 - z0) * u
            o = lo + (hi - lo) * u
            out = [P(a0 + (a1 - a0) * i / na, z, o + 0.16 * math.sin(math.pi * i / na)) for i in range(na + 1)]
            inn = [P(a0 + (a1 - a0) * i / na, z, o + 0.16 * math.sin(math.pi * i / na) - th) for i in range(na + 1)]
            rings.append([tuple(v) for v in out] + [tuple(v) for v in reversed(inn)])
        q.loft(ch, F, rings)

    def rivet_at(q, a, z, o, r=0.085, ch="Gold"):
        e = V_((math.cos(a), math.sin(a), 0))
        s = P(a, z, o - 0.02)
        spun(q, ch, s, s + e * 0.11, [(0, r), (0.6, r * 0.9), (1, r * 0.45)], 6)

    BANDS = [(-0.6, 0.55), (0.45, 1.65), (2.85, 3.95), (3.85, 4.85), (4.75, 5.5)]
    for i in range(N):
        a0 = TAU * i / N + GAP
        a1 = TAU * (i + 1) / N - GAP
        ch = "Primary" if i % 2 == 0 else "Secondary"
        for n, (z0, z1) in enumerate(BANDS):
            panel(p, ch, a0, a1, z0, z1, 0.26, 0.04)
            for k in range(4):
                rivet_at(p, a0 + (a1 - a0) * (k + 0.5) / 4, z0 + 0.17, 0.38)
        # the iron belt: a thick plate on every gore, with a brass rim above and below and big rivets
        panel(p, "Hardware", a0 - 0.012, a1 + 0.012, 1.55, 3.0, 0.48, 0.42, 0.34, 4, 3)
        for z, o in ((1.62, 0.56), (2.93, 0.52)):
            pipe(p, "Gold", [P(a0 + (a1 - a0) * k / 4, z, o + 0.14 * math.sin(math.pi * k / 4)) for k in range(5)], 0.12, 6, 1)
        for k in range(3):
            for z in (1.95, 2.62):
                rivet_at(p, a0 + (a1 - a0) * (0.2 + 0.3 * k), z, 0.62, 0.11, "Detail")
        am = (a0 + a1) / 2
        e = V_((math.cos(am), math.sin(am), 0))
        t = V_((-e.y, e.x, 0))
        f = face(e * (rad(2.28) + 0.58) + V_((0, 0, 2.28)), t, (0, 0, 1), e)
        if i % 2 == 0:
            p.slab("Detail", f, box(-0.62, -0.2, 0.62, 0.2, 0.14), 0.14, 0.05)
            p.slab("Hardware", f, box(-0.45, -0.07, 0.45, 0.07, 0.05), 0.18, 0.02)
        else:
            p.slab("Accent", f, box(-0.45, -0.34, 0.45, 0.34, 0.24), 0.14, 0.05)
            boltring(p, e * (rad(2.28) + 0.72) + V_((0, 0, 2.28)), t, Z, 0.24, 4, 0.075, 0.78, "Hardware")
        # brass seam strips on both sides of every glowing gap
        for a in (a0 + 0.022, a1 - 0.022):
            pipe(p, "Accent", [P(a, z, 0.2) for z, r in PROF], 0.055, 4, 2)
    # iron straps that bridge the gaps
    for i in range(N):
        a = TAU * i / N
        for z in (-0.15, 1.05, 3.4, 4.45):
            pipe(p, "Hardware", [P(a - GAP * 1.5, z, 0.3), P(a, z, 0.36), P(a + GAP * 1.5, z, 0.3)], 0.11, 6, 1)
    # a few old patches
    for i, z, ch in ((1, 0.9, "Copper"), (4, 3.4, "Detail"), (6, -0.1, "Primary"), (9, 4.2, "Copper"), (11, 1.0, "Detail")):
        a = TAU * (i + 0.5) / N
        panel(p, ch, a - 0.11, a + 0.11, z, z + 0.55, 0.5, 0.36, 0.1, 2, 2)
        for k in (-0.08, 0.08):
            for dz in (0.1, 0.45):
                rivet_at(p, a + k, z + dz, 0.6, 0.07, "Hardware")
    # the glow inside: seen in the gaps and up the mouth
    gl = b.node("seam", (0, 0, 0), None, 0)
    gl.loft("Glow", F, [[tuple(P(TAU * i / 56, z, -0.14)) for i in range(56)] for z, r in PROF], False)

    # mouth: a heat skirt of black iron with a brass lip
    def zring(q, ch, prof, n=48):
        q.loft(ch, F, [[(math.cos(TAU * i / n) * r, math.sin(TAU * i / n) * r, z) for i in range(n)] for z, r in prof + prof[:1]], False)

    zring(p, "Hardware", [(-0.5, 3.05), (-0.5, 3.5), (-1.0, 2.75), (-1.3, 2.6), (-1.3, 2.25), (-0.95, 2.1)])
    zring(p, "Gold", [(-1.2, 2.5), (-1.2, 2.74), (-1.3, 2.8), (-1.44, 2.7), (-1.44, 2.45), (-1.3, 2.4)])
    boltring(p, (0, 0, -0.6), X, Y, 3.28, 28, 0.1, 0, "Gold")
    for i in range(N):
        a = TAU * (i + 0.5) / N
        e = V_((math.cos(a), math.sin(a), 0))
        p.bent(
            "Primary" if i % 2 == 0 else "Accent",
            [e * 3.5 + V_((0, 0, -0.55)), e * 3.25 + V_((0, 0, -0.85)), e * 2.86 + V_((0, 0, -1.15))],
            [1.15, 0.8, 0.2],
            0.1,
            (-e.y, e.x, 0),
            0.03,
        )
    # crown: the valve cap, its bolts, vent slots, a pennant post
    zring(p, "Hardware", [(5.35, 1.2), (5.45, 2.0), (5.75, 1.9), (5.95, 1.3), (5.95, 1.1)])
    spun(p, "Gold", (0, 0, 5.4), (0, 0, 6.0), [(0, 1.15), (0.6, 1.12), (0.62, 0.9), (1, 0.7)], 24)
    boltring(p, (0, 0, 5.77), X, Y, 1.62, 14, 0.12, 0, "Detail")
    for i in range(8):
        a = TAU * i / 8
        e = V_((math.cos(a), math.sin(a), 0))
        p.slab("Hardware", face(e * 1.13 + V_((0, 0, 5.62)), (-e.y, e.x, 0), (0, 0, 1), e), box(-0.22, -0.13, 0.22, 0.13, 0.05), 0.08, 0.02)
    # the netting: ropes both ways over the crown, knots where they cross
    for s in (1, -1):
        for i in range(14):
            a = TAU * i / 14
            pts = [P(a + s * u * 1.25, 5.45 - u * 4.9, 0.52 if 1.5 < 5.45 - u * 4.9 < 3.1 else 0.42) for u in [k / 16 for k in range(17)]]
            if s > 0:
                pipe(p, "Ivory", pts, 0.07, 4, 1)
            else:
                pipe(p, "Ivory", pts[:9], 0.07, 4, 1)
                pipe(p, "Ivory", pts[11:], 0.07, 4, 1)
    ropeload = [P(TAU * i / 40, -0.05, 0.45) for i in range(40)]
    p.loop("Ivory", ropeload, 0.14, 6)
    # ---------- the car hangs on ropes: basket, burner, gun, sandbags, anchor, propeller
    car = b.node("car", (0, 0, -0.2), None, 0.04)
    O = V_((0, 0, -0.2))
    c = car

    def W(x, y, z):
        return V_((x, y, z)) - O

    def cyl(ch, z0, z1, prof, n=32):
        spun(c, ch, W(0, 0, z0), W(0, 0, z1), prof, n)

    def cring(ch, z0, z1, r0, r1, n=36, ch_=0.08):
        spun(c, ch, W(0, 0, z0), W(0, 0, z1), ring(r0, r1, z1 - z0, ch_), n)

    RB = 2.55
    for i in range(8):  # suspension ropes with a thimble and a turnbuckle
        a = TAU * i / 8 + TAU / 16
        e = V_((math.cos(a), math.sin(a), 0))
        top = P(a, -0.05, 0.45) - O
        bot = W(e.x * (RB + 0.12), e.y * (RB + 0.12), -3.35)
        pipe(c, "Ivory", [top, bot], 0.085, 5, 1)
        d = (top - bot).normalized()
        spun(c, "Gold", bot + d * 0.15, bot + d * 0.75, [(0, 0.1), (0.2, 0.19), (0.8, 0.19), (1, 0.1)], 8)
        spun(c, "Hardware", top - d * 0.5, top - d * 0.2, [(0, 0.17), (1, 0.17)], 8)
    # the tub: black iron with armor plates, brass hoops, a floor
    cyl("Hardware", -5.45, -3.45, [(0, 1.9), (0.1, 2.2), (0.9, RB - 0.05), (1, RB)], 24)
    cring("Hardware", -3.55, -3.25, RB - 0.3, RB + 0.2, 36, 0.1)
    cring("Gold", -3.3, -3.19, RB - 0.16, RB + 0.06, 36, 0.03)
    cring("Detail", -5.2, -4.95, 2.0, 2.42)
    cring("Gold", -5.55, -5.35, 1.6, 2.15)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        e = V_((math.cos(a), math.sin(a), 0))
        t = V_((-e.y, e.x, 0))
        up = (V_((0, 0, 1)) + e * 0.19).normalized()
        n = t.cross(up)
        f = face(W(*(e * 2.36 + V_((0, 0, -4.25)))), t, up, e)
        ch = "Hardware" if i % 2 == 0 else "Detail"
        c.slab(ch, f, [(-0.5, -0.72), (0.5, -0.72), (0.57, 0.72), (-0.57, 0.72)], 0.22, 0.06)
        for x in (-0.37, 0.37):
            for y in (-0.55, 0.55):
                c.bolt(f, x, y, 0.22, 0.08, "Hardware" if i % 2 else "Gold")
        if i % 2 == 0:
            c.slab("Primary", f, box(-0.3, 0.05, 0.3, 0.26, 0.08), 0.3, 0.03)
            c.slab("Accent", f, box(-0.36, -0.42, 0.36, -0.2, 0.05), 0.28, 0.03)
        else:
            c.slab("Hardware", f, box(-0.06, -0.4, 0.06, 0.4), 0.28, 0.02)
        c.slab("Hardware", face(W(*(e * 2.52 + V_((0, 0, -3.28)))), t, Z, e), box(-0.14, -0.3, 0.14, 0.24, 0.05), 0.14, 0.04)
    boltring(c, W(0, 0, -3.25), X, Y, RB - 0.05, 24, 0.09, 0, "Hardware")
    for i in range(6):
        a = TAU * i / 6
        e = V_((math.cos(a), math.sin(a), 0))
        c.bent("Detail", [W(0, 0, -5.55), W(*(e * 1.95 + V_((0, 0, -5.5))))], [0.34, 0.34], 0.14, (-e.y, e.x, 0), 0.03)
    cyl("Accent", -5.75, -5.45, [(0, 0.45), (0.3, 0.7), (1, 0.75)], 12)

    # sandbags on the rim
    def bag(a, r, z, sc=1.0):
        e = V_((math.cos(a), math.sin(a), 0))
        t = V_((-e.y, e.x, 0))
        mid = e * r + V_((0, 0, z))
        rings = []
        for k, (h, w, d) in enumerate(
            (
                (-0.62, 0.18, 0.12),
                (-0.52, 0.42, 0.28),
                (-0.25, 0.5, 0.36),
                (0.12, 0.4, 0.3),
                (0.36, 0.17, 0.14),
                (0.42, 0.1, 0.09),
                (0.56, 0.2, 0.11),
            )
        ):
            rings.append(
                [
                    tuple(
                        W(
                            *(
                                mid
                                + t * (math.copysign(abs(math.cos(TAU * j / 10)) ** 0.7, math.cos(TAU * j / 10)) * w * sc)
                                + e * (math.sin(TAU * j / 10) * d * sc)
                                + V_((0, 0, h * sc))
                            )
                        )
                    )
                    for j in range(10)
                ]
            )
        c.loft("Foam", F, rings)
        c.loop(
            "Hardware",
            [
                W(*(mid + t * math.cos(TAU * j / 8) * 0.13 * sc + e * math.sin(TAU * j / 8) * 0.12 * sc + V_((0, 0, 0.4 * sc))))
                for j in range(8)
            ],
            0.045,
            4,
        )
        pipe(c, "Ivory", [W(*(mid + V_((0, 0, 0.5 * sc)))), W(*(e * (RB - 0.02) + V_((0, 0, -3.3))))], 0.05, 4, 1)

    for a in (-0.5, 0.55, 0.92, 2.4, 2.85, 3.3, 3.72, 5.45, 5.9):
        bag(a + rr.uniform(-0.04, 0.04), RB + 0.38, -4.0 - rr.uniform(0, 0.18), rr.uniform(0.92, 1.05))
    # burner: a ring of pipe with jets, a coil and two gas bottles, held on four struts
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        e = V_((math.cos(a), math.sin(a), 0))
        pipe(c, "Detail", [W(*(e * 2.3 + V_((0, 0, -3.35)))), W(*(e * 1.5 + V_((0, 0, -3.05))))], 0.13, 8, 1)
        pipe(c, "Hardware", [W(*(e * 1.5 + V_((0, 0, -3.05)))), W(*(e * 0.5 + V_((0, 0, -3.1))))], 0.12, 6, 1)
    cring("Hardware", -3.2, -2.85, 1.15, 1.62, 32, 0.12)
    cring("Gold", -2.92, -2.8, 1.22, 1.5, 32, 0.04)
    coil_pts = [
        W(math.cos(TAU * i / 16) * (0.82 - 0.0012 * i), math.sin(TAU * i / 16) * (0.82 - 0.0012 * i), -3.052 + i * 0.0105)
        for i in range(50)
    ]
    pipe(c, "Copper", coil_pts, 0.11, 6, 1)
    for i in range(10):
        a = TAU * i / 10
        spun(
            c,
            "Detail",
            W(math.cos(a) * 1.36, math.sin(a) * 1.36, -2.88),
            W(math.cos(a) * 1.3, math.sin(a) * 1.3, -2.56),
            [(0, 0.16), (0.5, 0.15), (0.55, 0.11), (1, 0.09)],
            8,
        )
    cyl("Accent", -3.35, -2.85, [(0, 0.5), (0.3, 0.62), (0.8, 0.55), (1, 0.35)], 16)
    j = c
    pipe(c, "Copper", [W(0, 0, -3.3), W(0.3, -0.2, -3.3), W(1.0, -0.9, -3.5), W(1.25, -1.2, -3.9)], 0.1, 6, 4)
    pipe(c, "Copper", [W(0, 0, -3.3), W(-0.3, -0.2, -3.3), W(-1.0, -0.9, -3.5), W(-1.25, -1.2, -3.9)], 0.1, 6, 4)
    for s in (1, -1):  # gas bottles standing in the tub, showing over the rim
        spun(
            c, "Red", W(s * 1.25, -1.2, -4.6), W(s * 1.25, -1.2, -2.95), [(0, 0.4), (0.1, 0.52), (0.85, 0.52), (0.95, 0.38), (1, 0.18)], 14
        )
        spun(c, "Gold", W(s * 1.25, -1.2, -2.98), W(s * 1.25, -1.2, -2.65), [(0, 0.14), (0.5, 0.14), (0.55, 0.26), (1, 0.22)], 8)
        spun(c, "Hardware", W(s * 1.25, -1.2, -3.55), W(s * 1.25, -1.2, -3.4), ring(0.44, 0.58, 0.15, 0.03), 14)
    # the swivel gun at the front: pintle, yoke, barrel with rings and a flared mouth, shield, tiller
    GZ = -3.5
    spun(c, "Hardware", W(0, 2.75, -4.3), W(0, 2.75, -3.75), [(0, 0.28), (0.6, 0.28), (0.7, 0.45), (1, 0.42)], 12)
    c.slab("Hardware", face(W(0, 2.45, -4.15), X, Z, Y), box(-0.5, -0.3, 0.5, 0.3, 0.1), 0.5, 0.08)
    for s in (1, -1):
        c.slab("Accent", face(W(s * 0.5, 2.9, -3.62), Y, Z, X_(s)), [(-0.3, -0.25), (0.3, -0.25), (0.22, 0.3), (-0.22, 0.3)], 0.18, 0.04)
        spun(c, "Detail", W(s * 0.66, 2.9, GZ), W(s * 0.82, 2.9, GZ), [(0, 0.2), (1, 0.17)], 8)
    spun(
        c,
        "Hardware",
        W(0, 1.35, GZ),
        W(0, 5.55, GZ),
        [(0, 0.18), (0.03, 0.34), (0.06, 0.2), (0.1, 0.54), (0.14, 0.56), (0.45, 0.5), (0.5, 0.42), (0.93, 0.33), (1, 0.33)],
        20,
    )
    for y, r in ((2.0, 0.66), (3.55, 0.56), (4.4, 0.48)):
        spun(c, "Gold", W(0, y, GZ), W(0, y + 0.26, GZ), ring(0.3, r, 0.26, 0.06), 18)
    spun(c, "Detail", W(0, 5.35, GZ), W(0, 6.0, GZ), [(0, 0.34), (0.3, 0.42), (0.8, 0.55), (1, 0.53), (1, 0.26), (0.3, 0.2)], 20)
    c.slab("Hardware", face(W(0, 4.0, GZ + 0.55), X, Y, Z), box(-0.08, -0.3, 0.08, 0.3), 0.3, 0.03)
    for s in (1, -1):  # the gun shield, two riveted leaves
        f = face(W(s * 1.05, 3.05, -3.4), (1, -0.34 * s, 0), Z, (s * 0.34, 1, 0))
        c.slab(
            "Primary",
            f,
            [(-0.5, -0.75), (0.55, -0.62), (0.55, 0.5), (0.25, 0.82), (-0.5, 0.82)]
            if s > 0
            else [(-0.55, -0.62), (0.5, -0.75), (0.5, 0.82), (-0.25, 0.82), (-0.55, 0.5)],
            0.2,
            0.06,
        )
        for x in (-0.32, 0.32):
            for y in (-0.45, 0.55):
                c.bolt(f, x, y, 0.2, 0.09, "Gold")
        stripes(
            c,
            face(W(s * 1.05, 3.05, -3.4) + V_((s * 0.34, 1, 0)).normalized() * 0.18, (1, -0.34 * s, 0), Z, (s * 0.34, 1, 0)),
            0.75,
            0.3,
            3,
        )
    pipe(c, "Detail", [W(0, 1.45, GZ), W(0, 1.0, GZ + 0.15), W(0, 0.7, GZ + 0.45)], 0.09, 6, 3)
    c.ball("Red", W(0, 0.68, GZ + 0.48), 0.17, 10)

    # the anchor, hooked over the rim on the outer side, on its chain
    def link(at, along_, side, r=0.24):
        at = V_(at)
        u = V_(along_).normalized()
        v = V_(side).normalized()
        c.loop("Detail", [at + u * math.cos(TAU * i / 10) * r + v * math.sin(TAU * i / 10) * r * 0.6 for i in range(10)], 0.065, 5)

    AX = RB + 0.72
    for k in range(3):
        link(W(AX - 0.3 + k * 0.1, 0, -3.3 - k * 0.3), (0.3, 0, -1), (0, 1, 0) if k % 2 else (1, 0, 0.3), 0.23)
    c.loop("Gold", [W(AX, math.cos(TAU * i / 12) * 0.28, -4.15 + math.sin(TAU * i / 12) * 0.28) for i in range(12)], 0.085, 6)
    pipe(c, "Detail", [W(AX, 0, -4.4), W(AX, 0, -5.65)], 0.17, 8, 1)
    spun(c, "Hardware", W(AX, -0.75, -4.62), W(AX, 0.75, -4.62), [(0, 0.17), (0.1, 0.1), (0.9, 0.1), (1, 0.17)], 8)
    for s_ in (1, -1):
        pts = [W(AX, 0, -5.65), W(AX, s_ * 0.55, -5.72), W(AX, s_ * 0.95, -5.4), W(AX, s_ * 1.02, -4.95)]
        pipe(c, "Detail", pts, 0.15, 8, 4)
        spun(c, "Detail", pts[-1], pts[-1] + V_((0, s_ * 0.03, 0.5)), [(0, 0.28), (1, 0.02)], 6)
    # the steering propeller: a boom, a small finned engine, a guard hoop and a rudder
    for s in (1, -1):
        pipe(c, "Detail", [W(s * 1.7, -1.8, -3.9), W(s * 0.35, -4.2, -4.05)], 0.14, 8, 1)
        pipe(c, "Hardware", [W(s * 1.5, -1.75, -5.1), W(s * 0.35, -4.2, -4.35)], 0.11, 6, 1)
    spun(c, "Hardware", W(0, -3.6, -4.15), W(0, -5.05, -4.15), [(0, 0.45), (0.1, 0.62), (0.85, 0.62), (1, 0.4)], 14)
    for k in range(5):
        spun(c, "Detail", W(0, -3.85 - k * 0.2, -4.15), W(0, -3.94 - k * 0.2, -4.15), ring(0.55, 0.8, 0.09, 0.02), 16)
    for s in (1, -1):
        spun(c, "Accent", W(s * 0.4, -4.3, -3.7), W(s * 0.8, -4.3, -3.35), [(0, 0.24), (0.7, 0.24), (0.75, 0.3), (1, 0.26)], 10)
        pipe(c, "Copper", [W(s * 0.75, -4.3, -3.4), W(s * 1.0, -3.6, -3.2), W(s * 1.25, -1.5, -3.0)], 0.08, 6, 4)
    c.slab("Secondary", frame(W(0.07, -3.4, -5.0), (0, -1, 0), (0, 0, -1)), [(0, -0.1), (1.5, -0.1), (2.1, 0.9), (0.4, 0.9)], 0.14, 0.04)
    c.slab("Primary", frame(W(0.1, -4.0, -5.25), (0, -1, 0), (0, 0, -1)), box(0, 0, 1.1, 0.3), 0.2, 0.03)
    prop = b.node("prop", (0, -5.45, -4.15), None, 0.02)
    spun(prop, "Gold", (0, 0.35, 0), (0, -0.45, 0), [(0, 0.24), (0.4, 0.34), (0.7, 0.28), (1, 0.05)], 14)
    for i in range(3):
        a = TAU * i / 3
        u = V_((math.cos(a), 0, math.sin(a)))
        t = V_((-u.z, 0, u.x))
        prop.bent(
            "Ivory",
            [u * 0.28, u * 0.8, u * 1.35],
            [0.34, 0.56, 0.46],
            0.08,
            [t * 0.75 + V_((0, 0.66, 0)), t * 0.88 + V_((0, 0.48, 0)), t * 0.95 + V_((0, 0.3, 0))],
            0.02,
        )
        prop.bent("Red", [u * 1.35, u * 1.56], [0.46, 0.24], 0.1, t * 0.96 + V_((0, 0.28, 0)), 0.02)
    # pennants of the siege on two ropes
    for s in (1, -1):
        pipe(p, "Hardware", [(s * 5.55, 0, 2.3), (s * 5.9, 0, 2.3)], 0.09, 6, 1)
    b.shine = dict(
        Primary=(0.3, 0.5),
        Secondary=(0.1, 0.62),
        Accent=(0.85, 0.36),
        Gold=(0.85, 0.32),
        Detail=(0.85, 0.38),
        Hardware=(0.65, 0.46),
        Red=(0.3, 0.4),
        Ivory=(0, 0.8),
        Foam=(0, 0.9),
        Copper=(0.85, 0.34),
    )
    chips(p, 30, 3, "Primary", 0.7)
    return b
