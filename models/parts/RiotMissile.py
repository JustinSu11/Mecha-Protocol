"""Riot missile, "Kettle". A police pressure kettle that pushes its missile out of a short slotted tube with steam. y is forward, the mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Riot"
PAINTS = dict(
    Primary="#1f55c4",
    Secondary="#eef0f2",
    Accent="#d9a03c",
    Hardware="#14161a",
    Detail="#aab3bb",
    Copper="#d8742f",
    Red="#d3271f",
    Gold="#f0bd2e",
    Ivory="#f2eee0",
    Foam="#dfe3e6",
)
MESHES = meshes()
GLOW = "#5a90ff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def _boil(co, _normal):
    """Deep water that gets brighter to the bottom, bubbles, a bright wavy surface and dim steam above it."""
    y, z = co.y + 7.0, co.z + 0.35
    level = 0.75 + 0.2 * math.sin(3.1 * y) + 0.12 * math.sin(6.7 * y + 1)
    if abs(z - level) < 0.22:
        return 1.0
    if z > level:
        return 0.12 + 0.1 * max(0.0, math.sin(2.6 * y + 3.0 * z))
    if math.sin(5.3 * y + 1.7 * z) * math.sin(5.9 * z - 1.3 * y) > 0.55:
        return 0.95
    return min(0.85, 0.16 + 0.3 * (level - z))


SHADES = {"Glow": _boil}


def build():
    from kit.kit import _curve

    b = Remake("RiotMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(11)
    V3 = Vector
    CX, CZ = 2.4, 0.0
    KR, TR, MR = 4.45, 3.0, 2.05

    def P(a, r, y):
        return V3((CX + math.cos(a) * r, y, CZ + math.sin(a) * r))

    def E(a):
        return V3((math.cos(a), 0, math.sin(a)))

    def T(a):
        return V3((-math.sin(a), 0, math.cos(a)))

    M = Matrix.Translation((CX, 0, CZ))
    D = math.radians

    def cyl(q, ch, y0, y1, prof, sides=48):
        spun(q, ch, (CX, y0, CZ), (CX, y1, CZ), prof, sides)

    def around(q, ch, y0, y1, r0, r1, c=0.1, sides=48):
        hoop(q, ch, y0, y1, r0, r1, c, sides, M)

    def sector(q, ch, y0, y1, r0, r1, a0, a1, c=0.1, n=10):
        rings = []
        for k in range(n + 1):
            a = a0 + (a1 - a0) * k / n
            rings.append([tuple(P(a, r, y)) for r, y in ((r0, y0), (r1 - c, y0), (r1, y0 + c), (r1, y1 - c), (r1 - c, y1), (r0, y1))])
        q.loft(ch, F, rings)

    def on(a, y, r, ch_r=0):
        return face(P(a, r, y), Y, T(a), E(a))

    # ---- the kettle: a fat riveted pressure vessel with domed ends
    cyl(p, "Hardware", -10.6, -3.8, [(0, KR - 0.35), (1, KR - 0.35)])
    cyl(p, "Primary", -11.55, -10.5, [(0, 1.8), (0.25, 3.0), (0.55, 3.75), (0.85, 4.15), (1, KR - 0.1)])
    cyl(p, "Primary", -3.9, -2.95, [(0, KR - 0.1), (0.2, 4.15), (0.55, 3.7), (0.85, 3.0), (1, 2.2)])
    for i in range(8):  # armor staves, a dark seam between them
        a = TAU * i / 8 + D(22.5)
        sector(p, "Primary", -10.4, -4.0, KR - 0.4, KR, a - D(21), a + D(21), 0.16, 8)
        for y in (-10.1, -4.3):
            for k in range(5):
                q_ = a - D(17) + D(8.5) * k
                p.rivet(on(q_, y, KR - 0.02), 0, 0, 0, 0.17)
    for y0, y1 in ((-10.95, -10.3), (-4.2, -3.55)):
        around(p, "Hardware", y0, y1, KR - 0.5, KR + 0.24, 0.12)
    for y in (-9.7, -5.2):  # hoops bolted around it
        around(p, "Detail", y, y + 0.5, KR - 0.2, KR + 0.17, 0.07)
        for i in range(20):
            a = TAU * i / 20
            p.bolt(on(a, y + 0.25, KR + 0.15), 0, 0, 0, 0.14)
    for i in range(16):  # white and black police stripes around the back hoop
        a = TAU * i / 16
        sector(p, "Secondary" if i % 2 else "Hardware", -9.15, -8.45, KR - 0.1, KR + 0.09, a, a + TAU / 16, 0.03, 3)
    boltring(p, (CX, -11.56, CZ), X, Z, 1.45, 8, 0.2)
    cyl(p, "Accent", -11.85, -11.5, [(0, 0.9), (0.3, 1.15), (1, 1.15)], 24)
    spun(p, "Hardware", (CX, -11.95, CZ), (CX, -11.8, CZ), [(0, 0.5), (1, 0.6)], 8)
    # ---- the sight port: a brass porthole on the outer side with boiling water behind it and the heating coil in it
    PY, PZ, PR = -7.0, -0.35, 2.2
    PX = CX + KR
    spun(p, "Primary", (PX - 0.9, PY, PZ), (PX + 0.25, PY, PZ), [(0, PR + 0.75), (0.8, PR + 0.75), (1, PR + 0.55)], 40)
    tube(
        p,
        "Accent",
        [(-0.05, PR - 0.05), (-0.05, PR + 0.55), (0.35, PR + 0.62), (0.75, PR + 0.4), (0.75, PR + 0.05), (0.45, PR - 0.08)],
        40,
        Matrix.Translation((PX + 0.2, PY, PZ)) @ Matrix.Rotation(-math.pi / 2, 4, "Z"),
    )
    for i in range(12):
        a = TAU * i / 12 + 0.26
        p.bolt(face((PX + 0.9, PY + math.cos(a) * (PR + 0.3), PZ + math.sin(a) * (PR + 0.3)), Y, Z, X), 0, 0, 0, 0.19)
    w = b.node("water", (PX + 0.3, PY, PZ))
    # a shallow lens of water, in rings so that the boil can be painted onto it
    w.loft(
        "Glow",
        F,
        [
            [(0.03 + 0.2 * (1 - k * k), math.cos(TAU * i / 48) * PR * k, math.sin(TAU * i / 48) * PR * k) for i in range(48)]
            for k in (1.0, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0.02)
        ],
        True,
    )
    coil(p, "Copper", (PX + 0.58, PY - 1.6, PZ - 1.15), (PX + 0.58, PY + 1.6, PZ - 1.15), 0.27, 7, 0.09, 6, 14)
    pipe(p, "Copper", [(PX + 0.3, PY - 1.95, PZ - 0.9), (PX + 0.6, PY - 1.8, PZ - 1.15), (PX + 0.58, PY - 1.55, PZ - 0.88)], 0.1, 6, 3)
    pipe(p, "Copper", [(PX + 0.58, PY + 1.6, PZ - 0.88), (PX + 0.6, PY + 1.8, PZ - 1.15), (PX + 0.3, PY + 1.95, PZ - 0.9)], 0.1, 6, 3)
    for s in (-1, 1):
        spun(p, "Accent", (PX + 0.2, PY + s * 1.93, PZ - 0.9), (PX + 0.65, PY + s * 1.93, PZ - 0.9), [(0, 0.26), (1, 0.22)], 6)
    b.spots["port"] = [PX + 0.7, PY, PZ]
    b.spots["pr"] = PR
    # ---- the gauge above the port, with a needle that moves
    ga = D(44)
    ge = E(ga)
    gc = P(ga, KR + 0.55, -5.3)
    spun(p, "Accent", P(ga, KR - 0.2, -5.3), gc, [(0, 0.7), (0.5, 0.75), (0.55, 1.25), (1, 1.38)], 28)
    spun(p, "Ivory", gc - ge * 0.04, gc + ge * 0.05, [(0, 1.14), (1, 1.14)], 28)
    tube(
        p,
        "Accent",
        [(-0.05, 1.12), (-0.05, 1.38), (0.2, 1.42), (0.3, 1.26), (0.14, 1.12)],
        28,
        along(gc, gc + ge) @ Matrix.Rotation(math.pi / 2, 4, "X"),
    )
    gu, gv = V3((0, 1, 0)), T(ga)
    for i in range(11):
        a = D(-135 + i * 27)
        d_ = gv * math.cos(a) + gu * math.sin(a)
        p.bent(
            "Red" if i > 7 else "Hardware", [gc + ge * 0.08 + d_ * 0.76, gc + ge * 0.08 + d_ * 1.0], [0.1, 0.1], 0.05, ge.cross(d_), 0.01
        )
    n = b.node("needle", tuple(gc + ge * 0.15))
    n.slab(
        "Red",
        frame((0, 0, 0), gu, gv) if gu.cross(gv).dot(ge) > 0 else frame((0, 0, 0), -gu, gv),
        [(-0.1, -0.25), (0.1, -0.25), (0.03, 0.95), (-0.03, 0.95)],
        0.06,
        0.01,
    )
    spun(n, "Hardware", (0, 0, 0), tuple(ge * 0.15), [(0, 0.2), (1, 0.13)], 10)
    b.spots["gauge"] = [list(gc + ge * 0.15), list(ge)]

    # ---- two safety valves, one on top and one underneath: flange, body, spring in a yoke, cap and lever
    def safety(s):
        y, x = -7.2, CX - 0.4
        z = lambda h: CZ + s * (KR - 0.3 + h)

        def sp(ch, h0, h1, prof, n_=20):
            spun(p, ch, (x, y, z(h0)), (x, y, z(h1)), prof, n_)

        sp("Hardware", 0, 0.55, [(0, 1.2), (1, 1.1)])
        boltring(p, (x, y, z(0.57)), X, Y, 0.86, 6, 0.15) if s > 0 else boltring(p, (x, y, z(0.57)), Y, X, 0.86, 6, 0.15)
        sp("Accent", 0.5, 1.25, [(0, 0.65), (0.3, 0.8), (0.8, 0.75), (1, 0.9)])
        sp("Detail", 1.2, 1.45, [(0, 0.9), (1, 0.9)])
        sp("Detail", 1.4, 2.2, [(0, 0.2), (1, 0.2)], 8)
        coil(p, "Red", (x, y, z(1.45)), (x, y, z(2.15)), 0.48, 4, 0.11, 6, 14)
        for k in (-1, 1):
            sp_ = (x + k * 0.72, y)
            spun(p, "Hardware", (sp_[0], sp_[1], z(1.3)), (sp_[0], sp_[1], z(2.3)), [(0, 0.13), (1, 0.13)], 8)
        p.slab("Accent", frame((x, y, min(z(2.15), z(2.4))), (1, 0, 0), (0, 1, 0)), box(-0.95, -0.3, 0.95, 0.3, 0.12), 0.25, 0.05)
        spun(p, "Accent", (x, y, z(2.35)), (x, y, z(2.6)), [(0, 0.28), (1, 0.14)], 8)
        pipe(p, "Hardware", [(x, y - 0.1, z(2.3)), (x + 0.9, y + 0.9, z(2.45)), (x + 1.55, y + 1.6, z(2.1))], 0.12, 6, 3)
        p.ball("Red", (x + 1.55, y + 1.6, z(2.1)), 0.3, 10)
        pipe(p, "Copper", [(x, y - 0.7, z(0.9)), (x, y - 1.7, z(0.95)), (x - 0.5, y - 2.6, z(0.3))], 0.27, 8, 5)
        fitting(p, (x, y - 0.65, z(0.9)), (0, -1, 0), 0.25, "Accent", "Detail")
        b.spots.setdefault("vents", []).append([x, y, z(2.7)])

    safety(1)
    safety(-1)
    # ---- the steam whistle, high at the back
    wa = D(52)
    wb = P(wa, KR - 0.2, -10.0)
    wt = V3((wb.x + 0.55, -10.0, wb.z))

    def wz(h):
        return V3((wt.x, wt.y, wt.z + h))

    pipe(p, "Copper", [wb, wb + E(wa) * 0.7, wz(0.35)], 0.3, 10, 4)
    spun(p, "Accent", wz(0.2), wz(0.75), [(0, 0.34), (0.3, 0.46), (0.7, 0.46), (1, 0.3)], 8)
    spun(p, "Accent", wz(0.7), wz(1.0), [(0, 0.2), (0.5, 0.2), (1, 0.5)], 16)
    spun(p, "Accent", wz(1.0), wz(1.12), [(0, 0.55), (1, 0.55)], 20)
    spun(p, "Accent", wz(1.3), wz(2.5), [(0, 0.46), (0.05, 0.55), (0.82, 0.55), (0.9, 0.62), (1, 0.4)], 24)
    for i in range(3):
        a = TAU * i / 3
        spun(
            p,
            "Hardware",
            wz(1.05) + V3((math.cos(a) * 0.4, math.sin(a) * 0.4, 0)),
            wz(1.35) + V3((math.cos(a) * 0.4, math.sin(a) * 0.4, 0)),
            [(0, 0.07), (1, 0.07)],
            6,
        )
    spun(p, "Accent", wz(2.5), wz(2.85), [(0, 0.16), (0.4, 0.28), (0.75, 0.26), (1, 0.08)], 10)
    pipe(p, "Hardware", [wz(0.55), wz(0.45) + V3((0.9, 0.3, 0)), wz(0.0) + V3((1.3, 0.5, 0))], 0.1, 6, 3)
    b.spots["whistle"] = list(wz(1.18))
    # ---- a wheel valve low on the outer side
    va = D(-44)
    ve = E(va)
    vy = -9.6
    hub = P(va, KR + 1.0, vy)
    spun(p, "Accent", P(va, KR - 0.2, vy), P(va, KR + 0.55, vy), [(0, 0.75), (0.3, 0.6), (0.7, 0.6), (0.75, 0.72), (1, 0.72)], 10)
    spun(p, "Detail", P(va, KR + 0.5, vy), hub, [(0, 0.2), (1, 0.2)], 8)
    u_, v_ = V3((0, 1, 0)), T(va)
    p.loop("Red", [hub + (u_ * math.cos(a) + v_ * math.sin(a)) * 1.25 for a in [TAU * i / 24 for i in range(24)]], 0.2, 8)
    for i in range(5):
        a = TAU * i / 5 + 0.3
        pipe(p, "Red", [hub, hub + (u_ * math.cos(a) + v_ * math.sin(a)) * 1.2], 0.13, 6, 1)
    spun(p, "Accent", hub - ve * 0.15, hub + ve * 0.3, [(0, 0.34), (0.6, 0.34), (1, 0.18)], 8)
    # ---- the breech: a bolted flange where the steam goes into the tube
    around(p, "Hardware", -3.1, -2.5, 1.8, 3.65, 0.14)
    around(p, "Detail", -2.55, -2.1, 2.6, 3.55, 0.1)
    for i in range(16):
        a = TAU * i / 16 + 0.1
        p.bolt(face(P(a, 3.35, -2.1), T(a), E(a), (0, 1, 0)), 0, 0, 0, 0.2)
    cyl(p, "Hardware", -2.6, -2.2, [(0, 2.3), (1, 2.3)])
    # ---- the launch tube: a wide slot on the outer side and four slits for the tail fins
    T0, T1 = -2.1, 4.1
    secs = [(D(31), D(40.5)), (D(49.5), D(130.5)), (D(139.5), D(220.5)), (D(229.5), D(310.5)), (D(319.5), D(329))]
    for a0, a1 in secs:
        sector(p, "Hardware", T0, T1, TR - 0.42, TR - 0.12, a0, a1, 0.06, 12)
        n_ = max(2, int((a1 - a0) / 0.2))
        sector(p, "Primary", T0 + 0.7, T1 - 0.9, TR - 0.15, TR + 0.1, a0 + 0.015, a1 - 0.015, 0.1, n_)
    for y0, y1, r in ((T0 - 0.05, T0 + 0.7, TR + 0.32), (T1 - 0.9, T1, TR + 0.38)):
        around(p, "Detail" if y0 < 0 else "Hardware", y0, y1, TR - 0.45, r, 0.12) if False else None
        for a0, a1 in secs:
            sector(p, "Hardware", y0, y1, TR - 0.42, r, a0, a1, 0.12, 10)
    # the mouth: a heavy ring with a white and black collar, closed all around
    around(p, "Hardware", T1 - 0.35, T1 + 0.25, MR + 0.42, TR + 0.45, 0.12)
    for i in range(18):
        a = TAU * i / 18
        sector(p, "Secondary" if i % 2 else "Hardware", T1 - 0.85, T1 - 0.3, TR, TR + 0.5, a, a + TAU / 18, 0.04, 3) if not (
            D(-31) < math.atan2(math.sin(a + TAU / 36), math.cos(a + TAU / 36)) < D(31)
        ) else None
    for i in range(12):
        a = TAU * i / 12 + 0.26
        p.bolt(face(P(a, TR + 0.08, T1 + 0.25), T(a), E(a), (0, 1, 0)), 0, 0, 0, 0.18)
    for s in (1, -1):  # slot lips, brass edged, with rivets
        a = D(30) * s
        p.slab("Accent", face(P(a, TR - 0.1, (T0 + T1) / 2), Y, T(a), E(a)), box(-2.85, -0.24, 2.75, 0.24, 0.1), 0.34, 0.08)
        for k in range(7):
            p.rivet(on(a, -1.3 + k * 0.75, TR + 0.22), 0, 0, 0, 0.14)
    for a in (D(90), D(180), D(270)):
        for y in (0.0, 1.3):
            for k in range(4):
                p.slab("Hardware", on(a, y + k * 0.27, TR + 0.08), box(-0.08, -0.65, 0.08, 0.65, 0.03), 0.1, 0.02)
        f = on(a, 3.0, TR + 0.06)
        label(p, f, 1.5, 1.3, "Gold", 3, int(a * 3))
    # police chevrons on the upper and lower cheeks of the tube
    for a in (D(62), D(-62), D(108), D(-108)):
        f = on(a, 0.9, TR + 0.08)
        p.slab("Secondary", f, box(-2.1, -0.65, 2.1, 0.65, 0.15), 0.12, 0.03)
        for k in range(5):
            p.slab(
                "Hardware",
                f @ Matrix.Translation((-1.75 + k * 0.8, 0, 0.1)),
                [(-0.25, -0.62), (0.2, -0.62), (0.6, 0), (0.2, 0.62), (-0.25, 0.62), (0.15, 0)],
                0.07,
                0.01,
            )
    # ---- the missile inside: white, riot bands, a blunt rubber nose with a brass tip
    cyl(p, "Secondary", -1.9, 8.6, [(0, 1.4), (0.03, MR), (1, MR)], 36)
    for y0, y1, ch in (
        (-0.8, -0.25, "Primary"),
        (0.0, 0.2, "Hardware"),
        (3.4, 4.0, "Primary"),
        (4.3, 4.5, "Hardware"),
        (7.75, 8.25, "Primary"),
    ):
        around(p, ch, y0, y1, MR - 0.08, MR + 0.08, 0.04, 36)
    for y in (1.3, 6.1):
        around(p, "Detail", y, y + 0.28, MR - 0.1, MR + 0.13, 0.06, 36)
        for i in range(12):
            a = TAU * i / 12
            p.rivet(on(a, y + 0.14, MR + 0.11), 0, 0, 0, 0.1)
    for a, y, w_, h_ in ((D(8), 2.2, 1.7, 1.0), (D(-12), 0.9, 1.2, 0.8), (D(2), 5.9, 1.4, 1.1)):
        f = on(a, y, MR + 0.02)
        p.slab("Gold", f, box(-w_ / 2, -h_ / 2, w_ / 2, h_ / 2, 0.12), 0.08, 0.02)
        for i in range(3):
            p.slab(
                "Hardware",
                f @ Matrix.Translation((-w_ * 0.38, h_ * (0.25 - i * 0.25), 0.07)),
                box(0, -0.05, w_ * (0.75 - i * 0.15), 0.05),
                0.04,
                0.01,
            )
    for k in range(6):
        p.slab("Hardware", on(D(-8), 2.6 + k * 0.24, MR + 0.02), box(-0.07, -0.55, 0.07, 0.55, 0.02), 0.08, 0.01)
    cyl(p, "Detail", 8.5, 8.95, [(0, MR), (0.5, MR + 0.14), (1, MR - 0.05)], 36)
    cyl(p, "Secondary", 8.9, 10.9, [(0, MR - 0.08), (0.3, 1.82), (0.6, 1.45), (0.85, 1.08), (1, 0.82)], 36)
    around(p, "Hardware", 9.6, 9.95, 1.3, 1.86, 0.06, 36)
    cyl(p, "Hardware", 10.85, 11.45, [(0, 0.86), (0.4, 0.76), (1, 0.42)], 28)
    cyl(p, "Accent", 11.4, 12.0, [(0, 0.46), (0.4, 0.34), (1, 0.08)], 16)
    # fins: four swept ones at the back that stick out through the slits, four canards in front of the mouth
    for i in range(4):
        a = D(45 + 90 * i)
        e, t = E(a), T(a)

        def plate(ch, pts, th, rad):
            p.slab(ch, frame(P(a, rad, 0) + t * th / 2, Y, e), pts, th, 0.05)  # x along the missile, y out from it

        plate("Primary", [(-1.5, 0), (3.2, 0), (1.0, 3.3), (-1.8, 3.3)], 0.3, MR - 0.1)
        plate("Secondary", [(-1.95, 3.15), (1.2, 3.15), (0.65, 4.0), (-2.0, 4.0)], 0.36, MR - 0.1)
        plate("Accent", [(-1.4, 1.7), (2.2, 1.7), (1.95, 2.1), (-1.45, 2.1)], 0.38, MR - 0.1)
        plate("Primary", [(4.75, 0), (8.5, 0), (5.9, 3.2), (4.55, 3.2)], 0.28, MR - 0.1)
        plate("Secondary", [(4.55, 3.0), (6.05, 3.0), (5.5, 3.75), (4.45, 3.75)], 0.34, MR - 0.1)
        plate("Hardware", [(4.95, 1.0), (7.55, 1.0), (7.2, 1.45), (4.9, 1.45)], 0.36, MR - 0.1)
        for y in (5.2, 6.6):
            p.bolt(face(P(a, MR + 0.45, y) + t * 0.15, Y, e, t), 0, 0, 0, 0.15)
            p.bolt(face(P(a, MR + 0.45, y) - t * 0.15, Y, e, -t), 0, 0, 0, 0.15)

    # ---- insulated steam pipes from the kettle to the breech and along the tube, with lagging bands
    def lagged(pts, r=0.55):
        C = _curve([V3(x) for x in pts], 8)
        pipe(p, "Foam", pts, r, 12, 8)
        for i in range(3, len(C) - 2, 5):
            t_ = (C[i + 1] - C[i - 1]).normalized()
            spun(p, "Detail", C[i] - t_ * 0.14, C[i] + t_ * 0.14, [(0, r * 1.07), (0.2, r * 1.15), (0.8, r * 1.15), (1, r * 1.07)], 12)
        for q_, q2 in ((C[0], C[1]), (C[-1], C[-2])):
            d_ = (q2 - q_).normalized()
            spun(p, "Accent", q_, q_ + d_ * 0.55, [(0, r * 1.4), (0.6, r * 1.4), (1, r * 1.15)], 8)

    for s in (1, -1):
        lagged(
            [
                P(D(112) * s, KR - 0.3, -4.6),
                P(D(112) * s, KR + 0.75, -3.6),
                P(D(110) * s, KR + 0.55, -1.8),
                P(D(106) * s, TR + 1.1, -0.2),
                P(D(104) * s, TR - 0.05, 0.8),
            ],
            0.52,
        )
    lagged([P(D(-66), KR - 0.3, -4.5), P(D(-64), KR + 0.6, -2.8), P(D(-48), TR + 1.2, -1.2), P(D(-52), TR - 0.05, 0.0)], 0.34)
    pipe(
        p,
        "Copper",
        [P(D(44), KR - 0.1, -4.3), P(D(56), KR + 0.6, -3.0), P(D(66), TR + 1.2, -1.0), P(D(74), TR + 0.7, 1.6), P(D(72), TR, 2.6)],
        0.22,
        8,
        6,
    )
    fitting(p, P(D(72), TR + 0.35, 2.45), (0, 1, -0.3), 0.2, "Accent", "Detail")
    # ---- the frame: the bearing, a riot-blue backbone, two clamp saddles around the kettle and struts under the tube
    lug(p, (-8, -3.0, 0), (-5.4, -3.0, 0), 2.9)
    p.slab("Hardware", frame((-5.5, -3.0, 0), (0, 1, 0), (0, 0, 1)), box(-4.8, -3.4, 4.6, 3.4, 0.9), 0.9, 0.15)
    p.slab("Primary", frame((-4.65, -3.0, 0), (0, 1, 0), (0, 0, 1)), box(-7.4, -2.5, 7.6, 2.5, 0.9), 1.7, 0.25)
    for y in (-9.4, -6.4, -0.4, 2.6):
        for z in (-1.7, 1.7):
            p.bolt(frame((-2.95, y, z), (0, 1, 0), (0, 0, 1)), 0, 0, 0, 0.3)
    for z in (-1.0, 0, 1.0):
        p.slab("Hardware", frame((-2.95, 1.0, z), (0, 1, 0), (0, 0, 1)), box(-1.4, -0.16, 1.6, 0.16, 0.1), 0.12, 0.03)
    stripes(p, face((-4.0, -3.0, 2.52), Y, X, Z), 11.0, 1.2, 12, "Secondary", "Hardware")
    stripes(p, face((-4.0, -3.0, -2.52), Y, X, (0, 0, -1)), 11.0, 1.2, 12, "Secondary", "Hardware")
    for y in (-7.9, -5.9):
        sector(p, "Hardware", y - 0.3, y + 0.3, KR - 0.1, KR + 0.42, D(118), D(242), 0.1, 18)
        for s in (1, -1):
            a = D(118) * s
            p.slab("Hardware", face(P(a, KR - 0.05, y), Y, T(a), E(a)), box(-0.55, -0.6, 0.55, 0.6, 0.12), 0.7, 0.08)
            p.bolt(on(a, y, KR + 0.65), 0, 0, 0, 0.28)
    for y in (-0.2, 2.9):
        sector(p, "Detail", y - 0.3, y + 0.3, TR - 0.1, TR + 0.45, D(135), D(225), 0.1, 12)
        for z in (-1.3, 1.3):
            p.horn("Detail", [(-3.0, y, z), (CX - TR - 0.1, y, z * 1.2)], [0.34, 0.34], 8)
    b.shine = dict(
        Primary=(0.35, 0.34),
        Secondary=(0.15, 0.4),
        Accent=(0.9, 0.3),
        Hardware=(0.5, 0.45),
        Detail=(0.85, 0.34),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.38),
        Gold=(0.25, 0.45),
        Ivory=(0, 0.5),
        Foam=(0, 0.8),
    )
    chips(p, 30, 3, "Primary", 0.7)
    chips(p, 14, 5, "Secondary", 0.6)
    return b
