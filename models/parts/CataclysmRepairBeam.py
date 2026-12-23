"""Cataclysm repairbeam, "Phoenix Thread". (Firestorm set): a great wheel that spins fire into one bright thread. y forward, mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(Primary="#b80c46", Secondary="#1b0f1d", Accent="#c98a2c", Hardware="#121013", Detail="#f0c662", Red="#d22a20")
# The great wheel turns, and the four loose bobbins rock round the thread together.
MESHES = meshes(
    {
        "Primary.HaloA": [("wheel", ("Primary", "Secondary", "Accent", "Detail"))],
        "Secondary.HaloB": [("bob*", ("Secondary", "Accent", "Detail"))],
    }
)
# The fire on the distaffs: gold in the middle, orange, and pink only at its edges.
GLOW = "#999170"
FIRE = ((0.55, 0, 0.12), (1, 0.06, 0.2), (1, 0.34, 0), (1, 0.66, 0.02), (1, 0.92, 0.3))


def fire(at):
    p = Vector(at)
    x, y, z = at
    d = math.dist(at, (0.4, 1.6, math.copysign(2.72, z)))
    if d < 1.45:
        curl = noise.noise(p * 2.4) + 0.5 * noise.noise(p * 5)
        return (FIRE, 1.3 - d * 0.9 + 0.75 * curl)
    wound = math.sin(y * 16 + math.atan2(z, x - 0.5) * 2)
    return (FIRE, 0.62 + 0.28 * wound + 0.2 * noise.noise(p * 1.6))


SHADES = {"Glow": lit(GLOW, fire)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("CataclysmRepairBeam", (8, 20, 8), PAINTS, MESHES)
    b.round = (1, 2)
    p = b.main
    p.bevel = 0
    _nd = b.node

    def _flat(*a, **k):
        q_ = _nd(*a, **k)
        q_.bevel = 0
        return q_

    b.node = _flat
    V_ = Vector
    AX = 0.5
    WC = V_((AX, -5.3, 0))

    def yr(q, ch, y0, y1, r0, r1, c=0.07, n=36, x=AX, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    def ys(q, ch, y0, y1, prof, n=28, x=AX, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), prof, n)

    def xs(q, ch, x0, x1, y, z, prof, n=28):
        spun(q, ch, (x0, y, z), (x1, y, z), prof, n)

    def circ(c, u, v, r, n=28):
        return [V_(c) + V_(u) * math.cos(TAU * i / n) * r + V_(v) * math.sin(TAU * i / n) * r for i in range(n)]

    # ---- the mount and the backbone: lacquered side frame on the inner side, the same above and below
    lug(p, (-3.6, -1.4, 0), (-2.0, -1.4, 0), 1.55)
    prof = [
        (-9.3, -0.7),
        (-8.4, -1.35),
        (-4.0, -1.0),
        (-2.6, -1.55),
        (-0.2, -1.55),
        (1.0, -0.8),
        (6.0, -0.6),
        (7.2, -0.3),
        (7.2, 0.3),
        (6.0, 0.6),
        (1.0, 0.8),
        (-0.2, 1.55),
        (-2.6, 1.55),
        (-4.0, 1.0),
        (-8.4, 1.35),
        (-9.3, 0.7),
    ]
    p.slab("Secondary", frame((-2.05, 0, 0), Y, Z), prof, 0.65, 0.16)
    p.slab("Primary", frame((-1.45, 0, 0), Y, Z), [(y * 0.94, z * 0.72) for y, z in prof], 0.26, 0.09)
    for s in (1, -1):
        pipe(
            p,
            "Detail",
            [
                (-1.25, -8.5, s * 1.18),
                (-1.25, -4.0, s * 0.86),
                (-1.25, -2.5, s * 1.36),
                (-1.25, -0.3, s * 1.36),
                (-1.25, 1.0, s * 0.68),
                (-1.25, 6.4, s * 0.48),
            ],
            0.11,
            8,
            3,
        )
        for y in (-8.2, -6.2, -4.2, -1.9, -0.5, 2.2, 4.2, 6.2):
            p.bolt(frame((-1.17, y, s * (0.55 if y > 0 else 0.9 if y < -2.5 else 1.0)), Y, Z), 0, 0, 0, 0.17)
        # vents and a brass shield over the joint
        p.vent(frame((-1.19, 3.2, s * 0.02 - 0.0), Y, Z), 1.6, 0.55, 5) if s > 0 else None
    for k in range(5):
        y = -8.6 + k * 0.42
        p.slab("Accent", frame((-1.2, y, -0.55), Y, Z), box(0, 0, 0.2, 1.1, 0.05), 0.16, 0.04)
    xs(p, "Accent", -1.3, -0.72, -5.3, 0, [(0, 1.35), (0.4, 1.35), (0.55, 1.0), (1, 0.85)], 32)
    boltring(p, (-1.0, -5.3, 0), Y, Z, 1.12, 8, 0.13)
    xs(p, "Hardware", -0.8, 1.3, -5.3, 0, [(0, 0.42), (1, 0.42)], 16)
    # ---- the great wheel: a lacquered rim with a brass felloe, twelve turned spokes, a fat hub. Turns on the axis across
    w = b.node("wheel", tuple(WC), None, 0.03)

    def wr(ch, x0, x1, r0, r1, c=0.1, n=72):
        spun(w, ch, (x0, 0, 0), (x1, 0, 0), ring(r0, r1, x1 - x0, min(c, (x1 - x0) * 0.35, (r1 - r0) * 0.35)), n)

    wr("Primary", -0.48, 0.48, 3.34, 3.93, 0.16)
    wr("Accent", -0.6, -0.4, 3.83, 3.99, 0.04)
    wr("Accent", 0.4, 0.6, 3.83, 3.99, 0.04)
    wr("Accent", -0.56, -0.4, 3.5, 3.6, 0.03)
    wr("Accent", 0.4, 0.56, 3.5, 3.6, 0.03)
    wr("Secondary", -0.3, 0.3, 3.05, 3.38, 0.07)
    wr("Detail", 0.28, 0.52, 3.08, 3.3, 0.05)
    spun(w, "Glow", (0.46, 0, 0), (0.6, 0, 0), ring(3.38, 3.5, 0.14, 0.03), 72)
    for i in range(12):
        a = TAU * i / 12
        e = V_((0, math.cos(a), math.sin(a)))
        t = V_((0, -e.z, e.y))
        w.turned(
            "Primary" if i % 2 else "Secondary",
            e * 0.8,
            e * 3.12,
            [(0, 0.28), (0.07, 0.34), (0.12, 0.16), (0.22, 0.2), (0.48, 0.34), (0.72, 0.15), (0.78, 0.28), (0.82, 0.14), (1, 0.23)],
            12,
        )
        for u, r in ((0.17, 0.27), (0.84, 0.25)):
            w.turned(
                "Detail", e * (0.8 + 2.32 * u - 0.09), e * (0.8 + 2.32 * u + 0.09), [(0, r * 0.8), (0.3, r), (0.7, r), (1, r * 0.8)], 12
            )
        m = a + TAU / 24
        f = V_((0, math.cos(m), math.sin(m)))
        g = V_((0, -f.z, f.y))
        pipe(
            w,
            "Accent",
            [f * 3.1 - g * 0.66 + V_((0.05, 0, 0)), f * 2.62 - g * 0.3, f * 2.3, f * 2.62 + g * 0.3, f * 3.1 + g * 0.66],
            lambda u: 0.07 + 0.05 * math.sin(u * math.pi),
            8,
            5,
        )
        w.ball("Detail", tuple(f * 2.28), 0.16, 10)
        q_ = f * 3.63
        spun(w, "Detail", q_ + V_((0.44, 0, 0)), q_ + V_((0.68, 0, 0)), [(0, 0.2), (0.5, 0.2), (0.8, 0.13), (1, 0.03)], 10)
    spun(
        w,
        "Secondary",
        (-0.6, 0, 0),
        (0.7, 0, 0),
        [(0, 0.6), (0.1, 1.0), (0.3, 1.1), (0.4, 0.85), (0.6, 0.85), (0.7, 1.1), (0.9, 1.0), (1, 0.7)],
        32,
    )
    spun(w, "Accent", (0.68, 0, 0), (0.98, 0, 0), ring(0.5, 0.98, 0.3, 0.09), 32)
    boltring(w, (0.99, 0, 0), Y, Z, 0.74, 10, 0.09)
    spun(w, "Glow", (0.9, 0, 0), (1.12, 0, 0), [(0, 0.48), (0.6, 0.42), (1, 0.2)], 20)
    for i in range(6):
        a = TAU * i / 6
        e = V_((0, math.cos(a), math.sin(a)))
        w.bent(
            "Detail",
            [V_((1.0, 0, 0)) + e * 0.5, V_((1.3, 0, 0)) + e * 0.42, V_((1.36, 0, 0)) + e * 0.08],
            [0.2, 0.13, 0.04],
            0.08,
            V_((0, -e.z, e.y)),
            0.02,
        )
    spun(w, "Accent", (1.3, 0, 0), (1.55, 0, 0), [(0, 0.2), (0.4, 0.24), (1, 0.05)], 12)
    # ---- the drive band from the rim to the whorl of the flyer, and the whorl
    PY = -0.55
    PR = 0.92
    for s in (1, -1):
        pipe(p, "Detail", [(AX, -5.3 + 0.05, s * 3.72), (AX, PY, s * (PR + 0.02))], 0.085, 8, 1)
        for k in (0.28, 0.62):
            c = V_((AX, -5.25, s * 3.72)).lerp(V_((AX, PY, s * (PR + 0.02))), k)
            spun(
                p, "Accent", c - V_((0, 0.18, -s * 0.11)), c + V_((0, 0.18, -s * 0.11)), [(0, 0.1), (0.3, 0.17), (0.7, 0.17), (1, 0.1)], 10
            )
    for y in (PY - 0.34, PY + 0.2):
        yr(p, "Accent", y, y + 0.14, 0.2, PR + 0.14, 0.04, 32)
    yr(p, "Secondary", PY - 0.2, PY + 0.2, 0.2, PR - 0.06, 0.05, 32)
    ys(p, "Hardware", -1.3, 6.0, [(0, 0.36), (0.95, 0.26), (1, 0.1)], 14)
    for i in range(2):
        pipe(
            p,
            "Hardware",
            [(-1.5, PY - 0.62, (1 if i else -1) * 1.0), (AX - 0.5, PY - 0.62, (1 if i else -1) * 0.5), (AX, PY - 0.62, 0)],
            0.24,
            8,
            3,
        )
    yr(p, "Accent", PY - 0.75, PY - 0.45, 0.2, 0.62, 0.07)
    # ---- the flyer: two brass arms with hooks around the bobbin, turning about the thread's axis
    fl = b.node("flyer", (AX, 2.6, 0), None, 0.02)
    spun(fl, "Accent", (0, -2.55 + 0.35, 0), (0, -1.55, 0), [(0, 0.55), (0.2, 0.8), (0.7, 0.72), (1, 0.45)], 20)
    for s in (1, -1):
        pts = [(0, -1.9, s * 0.45), (0, -1.4, s * 1.28), (0, 0.2, s * 1.42), (0, 1.9, s * 1.28), (0, 2.8, s * 0.66), (0, 3.15, s * 0.2)]
        pipe(fl, "Accent", pts, lambda u: 0.2 - 0.07 * u, 10, 6)
        pipe(
            fl,
            "Primary",
            [(0.0, -1.35, s * 1.5), (0, 0.2, s * 1.66), (0, 1.8, s * 1.52)],
            lambda u: 0.09 + 0.08 * math.sin(u * math.pi),
            8,
            6,
        )
        for y, z in ((-1.0, 1.42), (-0.2, 1.46), (0.6, 1.45), (1.4, 1.39)):
            fl.loop("Detail", circ((0, y, s * (z - 0.25)), X, Z, 0.17, 12), 0.05, 6)
        fl.ball("Detail", (0, -1.4, s * 1.42), 0.24, 10)
    spun(fl, "Detail", (0, 3.0, 0), (0, 3.6, 0), [(0, 0.34), (0.3, 0.42), (0.6, 0.25), (1, 0.2)], 16)
    # the bobbin inside: two brass cheeks and the glowing thread wound on it
    bb = b.node("spool", (AX, 2.6, 0), None, 0.02)
    for y0 in (-1.05, 0.95):
        spun(bb, "Secondary", (0, y0, 0), (0, y0 + 0.26, 0), ring(0.2, 0.98, 0.26, 0.08), 28)
        spun(bb, "Detail", (0, y0 + 0.07, 0), (0, y0 + 0.19, 0), ring(0.85, 1.04, 0.12, 0.03), 28)
    spun(bb, "Glow", (0, -0.8, 0), (0, 0.95, 0), [(0, 0.48), (0.3, 0.7), (0.7, 0.74), (1, 0.46)], 24)
    for k in range(11):
        bb.loop("Glow", circ((0, -0.66 + k * 0.15, 0), X, Z, 0.64 + 0.13 * math.sin((k + 1) / 12 * math.pi), 24), 0.055, 5)
    # ---- the two distaffs, above and below: a brass cup, six ribs and a crown that hold a knot of fire like raw wool
    b.spots["wool"] = []
    for s, tag in ((1, "A"), (-1, "B")):
        C = V_((AX - 0.1, 1.6, s * 2.72))
        Zs = lambda d: (C.x, C.y, s * d)
        spun(p, "Accent", Zs(1.5), Zs(1.92), [(0, 0.35), (0.3, 0.5), (0.7, 0.95), (1, 1.05)], 24)
        spun(p, "Detail", Zs(1.9), Zs(2.02), ring(0.7, 1.12, 0.12, 0.03), 24)
        for i in range(4):
            a = TAU * i / 4 + 0.42
            e = V_((math.cos(a), math.sin(a), 0))
            pts = [
                V_(Zs(1.92)) + e * 0.95,
                V_(Zs(2.45)) + e * 1.36,
                V_(Zs(3.1)) + e * 1.26,
                V_(Zs(3.55)) + e * 0.76,
                V_(Zs(3.72)) + e * 0.22,
            ]
            pipe(p, "Accent" if i % 2 else "Primary", pts, lambda u: 0.13 - 0.05 * u, 8, 6)
            p.ball("Detail", tuple(V_(Zs(2.45)) + e * 1.45), 0.12, 8)
            pipe(p, "Detail", [V_(Zs(3.55)) + e * 0.76, V_(Zs(3.86)) + e * 0.9, V_(Zs(3.93)) + e * 0.62], lambda u: 0.08 - 0.05 * u, 6, 6)
        spun(p, "Secondary", Zs(3.66), Zs(3.85), [(0, 0.45), (0.5, 0.52), (1, 0.25)], 16)
        spun(p, "Detail", Zs(3.82), Zs(4.0), [(0, 0.16), (0.5, 0.2), (1, 0.03)], 10)
        # the arm from the backbone
        pipe(p, "Secondary", [(-1.7, -0.2, s * 1.1), (-1.45, 0.9, s * 1.6), (-0.5, 1.5, s * 1.55), (C.x, C.y, s * 1.62)], 0.26, 10, 5)
        pipe(p, "Detail", [(-1.75, 0.5, s * 0.8), (-1.6, 1.8, s * 1.5), (-0.6, 2.2, s * 1.55)], 0.09, 6, 5)
        spun(p, "Primary", Zs(1.22), Zs(1.55), [(0, 0.2), (0.4, 0.42), (1, 0.3)], 14)
        q = b.node("wool" + tag, tuple(C), None, 0)
        b.spots["wool"].append(list(C))
        r = random.Random(3 if s > 0 else 8)
        q.ball("Glow", (0, 0, 0), 0.72, 14)
        for k in range(34):  # loose locks of wool: thin curls that wrap the knot
            a = r.uniform(0, TAU)
            h = r.uniform(-0.8, 0.8)
            R = r.uniform(0.8, 1.2)
            pts = []
            for j in range(5):
                u = a + j * 0.55
                hh = max(-0.95, min(0.95, h + (j - 2) * 0.16 * (1 if k % 2 else -1)))
                cr = math.sqrt(1 - hh * hh)
                pts.append((math.cos(u) * cr * R, math.sin(u) * cr * R, hh * R * 0.95))
            pipe(q, "Glow", pts, lambda u: 0.02 + 0.075 * math.sin(u * math.pi), 5, 4)
    # ---- the guides: a long lacquer cowl under the thread, two eyelets on swan necks, and the needle head
    for y, R in ((6.45, 0.66), (7.55, 0.5)):
        p.loop("Detail", circ((AX, y, 0), X, Z, R, 20), 0.12, 8)
        yr(p, "Accent", y - 0.09, y + 0.09, R + 0.08, R + 0.27, 0.03, 20)
    for s in (1, -1):
        p.bent(
            "Primary",
            [V_((-1.45, 3.9, s * 1.0)), V_((-1.0, 5.6, s * 2.05)), V_((AX - 0.55, 6.35, s * 1.65)), V_((AX, 6.45, s * 0.9))],
            [1.0, 0.8, 0.5, 0.24],
            0.3,
            V_((0, 1, 0)),
            0.07,
        )
        pipe(p, "Detail", [(-1.45, 3.9, s * 1.2), (-1.0, 5.6, s * 2.28), (AX - 0.55, 6.45, s * 1.88), (AX, 6.6, s * 1.0)], 0.09, 6, 5)
        p.ball("Accent", (-1.0, 5.6, s * 2.12), 0.3, 10)
        p.bent(
            "Secondary",
            [V_((-1.45, 5.6, s * 0.45)), V_((-0.9, 7.0, s * 1.3)), V_((AX - 0.1, 7.5, s * 1.05)), V_((AX, 7.55, s * 0.68))],
            [0.8, 0.6, 0.36, 0.2],
            0.26,
            V_((0, 1, 0)),
            0.06,
        )
    p.slab("Secondary", frame((-1.85, 6.4, 0), Y, Z), [(-1.2, -0.8), (1.1, -0.42), (2.3, 0), (1.1, 0.42), (-1.2, 0.8)], 0.9, 0.18)
    p.slab("Primary", frame((-1.0, 6.4, 0), Y, Z), [(-1.0, -0.5), (0.9, -0.24), (1.8, 0), (0.9, 0.24), (-1.0, 0.5)], 0.22, 0.08)
    pipe(p, "Secondary", [(-1.3, 7.6, 0), (-0.7, 8.3, 0), (AX - 0.3, 8.7, 0)], 0.24, 8, 5)
    ys(p, "Accent", 8.35, 8.75, [(0, 0.26), (0.3, 0.55), (0.7, 0.5), (1, 0.3)], 24)
    yr(p, "Primary", 8.45, 8.65, 0.3, 0.66, 0.05, 24)
    ys(p, "Secondary", 8.7, 9.0, [(0, 0.42), (1, 0.3)], 18)
    for i in range(3):
        a = TAU * i / 3
        e = V_((math.cos(a), 0, math.sin(a)))
        o = V_((AX, 0, 0))
        p.bent(
            "Detail",
            [o + e * 0.4 + yv(8.55), o + e * 0.95 + yv(8.95), o + e * 0.7 + yv(9.55), o + e * 0.34 + yv(9.85)],
            [0.3, 0.26, 0.17, 0.05],
            0.14,
            V_((-e.z, 0, e.x)),
            0.03,
        )
    ys(p, "Detail", 9.0, 9.98, [(0, 0.3), (0.12, 0.18), (0.25, 0.24), (0.38, 0.13), (1, 0.025)], 14)
    b.spots["tip"] = [AX, 9.95, 0]
    b.spots["eyes"] = [[AX, 5.8, 0], [AX, 6.45, 0], [AX, 7.55, 0], [AX, 8.7, 0], [AX, 9.95, 0]]
    # ---- the rear: the bellows cylinder that feeds the fire, with a gauge and two pipes to the distaffs
    ys(p, "Secondary", -9.95, -9.2, [(0, 0.5), (0.2, 0.8), (0.8, 0.95), (1, 0.7)], 20, x=-1.5)
    for y in (-9.75, -9.45):
        yr(p, "Accent", y, y + 0.12, 0.6, 1.02, 0.03, 24, x=-1.5)
    for s in (1, -1):
        pipe(
            p,
            "Accent",
            [
                (-1.6, -9.2, s * 0.7),
                (-2.3, -7.6, s * 2.5),
                (-2.3, -3.0, s * 3.1),
                (-1.7, -0.5, s * 2.9),
                (-0.9, 0.5, s * 2.3),
                (AX - 0.8, 1.2, s * 2.0),
            ],
            0.16,
            8,
            6,
        )
        for y, z in ((-7.0, 2.65), (-4.4, 3.02), (-1.9, 3.05)):
            spun(p, "Primary", (-2.3, y, s * z), (-2.28, y + 0.42, s * (z + 0.02)), [(0, 0.22), (0.2, 0.27), (0.8, 0.27), (1, 0.22)], 10)
        p.piston((-1.6, -8.0, s * 1.15), (-1.6, -4.6, s * 2.3), 0.3, 0.14) if hasattr(p, "piston") else None
        pipe(p, "Hardware", [(-1.7, -4.6, s * 2.3), (-1.8, -3.0, s * 1.3)], 0.18, 8, 1)
    gauge(p, face((-1.1, -0.9, 0), Y, Z, X), 0.52, "Accent", "Detail", 1.1)
    # ---- four loose bobbins that circle the part
    for i in range(4):
        q = b.node(f"bob{i}", (AX + 2.5, (-1.7, -1.7, 4.3, 4.3)[i], (2.5, -2.5, 2.5, -2.5)[i]), None, 0.02)
        for z0 in (-0.72, 0.54):
            spun(q, "Secondary", (0, 0, z0), (0, 0, z0 + 0.18), [(0, 0.42), (0.3, 0.52), (0.7, 0.52), (1, 0.42)], 16)
            spun(q, "Detail", (0, 0, z0 + 0.05), (0, 0, z0 + 0.13), ring(0.44, 0.57, 0.08, 0.02), 16)
        spun(q, "Accent", (0, 0, -1.02), (0, 0, -0.7), [(0, 0.04), (0.4, 0.14), (0.7, 0.09), (1, 0.2)], 10)
        spun(q, "Accent", (0, 0, 0.7), (0, 0, 1.02), [(0, 0.2), (0.3, 0.09), (0.6, 0.14), (1, 0.04)], 10)
        spun(q, "Glow", (0, 0, -0.55), (0, 0, 0.55), [(0, 0.26), (0.3, 0.39), (0.7, 0.4), (1, 0.26)], 16)
        for k in range(7):
            q.loop("Glow", circ((0, 0, -0.42 + k * 0.14), X, Y, 0.4, 14), 0.045, 4)
    b.spots["wheel"] = list(WC)
    b.shine = dict(Primary=(0.6, 0.18), Secondary=(0.75, 0.24), Accent=(0.95, 0.24), Detail=(0.96, 0.2), Hardware=(0.7, 0.42))
    return b
