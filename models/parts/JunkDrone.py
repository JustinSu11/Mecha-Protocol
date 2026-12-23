"""Junk drone, "Toy Chopper". A wind-up tin helicopter as big as a car. y forward, z up"""

from kit.specials import *  # noqa: F403

GRADE = "Junk"
PAINTS = dict(
    Primary="#c9281f",
    Secondary="#dcc690",
    Accent="#f0ae14",
    Hardware="#1c1d20",
    Detail="#aeb4bb",
    Foam="#1f62b8",
    Gold="#cf9a36",
    Red="#a8190f",
    Ivory="#f4efe0",
    Copper="#c46f36",
)
MESHES = meshes({"Accent.Fan": [("rotor", None)]})
GLOW = "#ff8c5e"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():
    from kit.kit import _curve

    b = Remake("JunkDrone", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    V3 = lambda *a: Vector(a)
    # ---- the tin hull: a skin of its own, so that windows and the torn hole are real holes
    KEY = [
        (-2.2, 1.15, 1.25, -0.1),
        (-1.5, 2.05, 2.05, -0.1),
        (-0.3, 2.55, 2.55, -0.1),
        (1.2, 2.65, 2.65, -0.15),
        (2.6, 2.45, 2.4, -0.3),
        (3.9, 2.0, 1.95, -0.5),
        (4.8, 1.4, 1.35, -0.65),
        (5.35, 0.55, 0.55, -0.7),
    ]

    def dims(y):
        y = max(KEY[0][0], min(KEY[-1][0], y))
        for a, c in zip(KEY, KEY[1:]):
            if y <= c[0]:
                t = (y - a[0]) / (c[0] - a[0])
                return [a[i] + (c[i] - a[i]) * t for i in (1, 2, 3)]

    def P(y, a, off=0.0):
        W, H, zc = dims(y)
        c, s = math.cos(a), math.sin(a)
        return V3(math.copysign(abs(c) ** 0.72, c) * (W + off), y, zc + math.copysign(abs(s) ** 0.72, s) * (H + off))

    def skin(q, ch, y0, y1, a0, a1, off=0.0, th=0.16, ny=None, na=None, edge=None):
        ny = ny or max(2, int((y1 - y0) * 4))
        na = na or max(3, int((a1 - a0) * 12))
        bm = q.mesh[ch]

        def grid(d):
            return [[bm.verts.new(P(y0 + (y1 - y0) * i / ny, a0 + (a1 - a0) * j / na, d)) for j in range(na + 1)] for i in range(ny + 1)]

        o, n = grid(off), grid(off - th)
        for i in range(ny):
            for j in range(na):
                bm.faces.new((o[i][j], o[i + 1][j], o[i + 1][j + 1], o[i][j + 1]))
                bm.faces.new((n[i][j], n[i][j + 1], n[i + 1][j + 1], n[i + 1][j]))
        for i in range(ny):
            bm.faces.new((o[i][0], n[i][0], n[i + 1][0], o[i + 1][0]))
            bm.faces.new((o[i][na], o[i + 1][na], n[i + 1][na], n[i][na]))
        for j in range(na):
            bm.faces.new((o[0][j], o[0][j + 1], n[0][j + 1], n[0][j]))
            bm.faces.new((o[ny][j], n[ny][j], n[ny][j + 1], o[ny][j + 1]))

    def line(q, ch, pts, r, sm=1):
        pipe(q, ch, pts, r, 6, sm)

    def along_y(q, ch, a, y0, y1, off, r):
        line(q, ch, [P(y0 + (y1 - y0) * i / 24, a, off) for i in range(25)], r)

    def around(q, ch, y, a0, a1, off, r):
        line(q, ch, [P(y, a0 + (a1 - a0) * i / 28, off) for i in range(29)], r)

    def rivs(y, a, r=0.11, off=0.0):
        n = (P(y, a, 0.3) - P(y, a, 0)).normalized()
        u = V3(0, 1, 0)
        p.rivet(face(P(y, a, off), u, n.cross(u), n), 0, 0, 0, r)

    D = math.radians
    # upper half cream, lower half red; holes: cockpit (top front) and the torn hole on the right
    UP, LO = (D(6), D(174)), (D(174), D(366))
    WY0, WY1 = 2.45, 4.75
    skin(p, "Secondary", -2.2, WY0, D(52), D(174))
    skin(p, "Secondary", -2.2, -1.2, D(6), D(52))
    skin(p, "Secondary", 1.75, WY0, D(6), D(52))
    skin(p, "Secondary", WY0, WY1, D(6), D(12))
    skin(p, "Secondary", WY0, WY1, D(168), D(174))
    skin(p, "Secondary", WY1, 5.35, D(6), D(174))
    skin(p, "Primary", -2.2, -1.2, D(-40), D(6))
    skin(p, "Primary", 1.75, 5.35, D(-40), D(6))
    skin(p, "Primary", -2.2, 5.35, D(174), D(320))
    # the tin of the belly half ends in a cap at the back and the nose
    spun(p, "Hardware", (0, -2.35, -0.1), (0, -1.95, -0.1), [(0, 0.9), (0.5, 1.2), (1, 1.15)], 20)
    spun(p, "Accent", (0, 5.2, -0.7), (0, 5.75, -0.7), [(0, 0.75), (0.4, 0.7), (0.8, 0.4), (1, 0.12)], 24)
    spun(p, "Gold", (0, 5.7, -0.7), (0, 5.95, -0.7), [(0, 0.2), (1, 0.16)], 8)
    # seam flanges with bent tabs: top, belly and both sides where the halves meet
    for a, y0, y1 in ((D(90), -2.1, WY0), (D(90), WY1, 5.2), (D(270), -2.1, 5.1)):
        for s in (-1, 1):
            skin(p, "Detail", y0, y1, a + s * D(0.6) - D(1.8), a + s * D(0.6) + D(1.8), 0.2, 0.2, na=1)
        y = y0 + 0.35
        while y < y1 - 0.2:
            skin(p, "Gold", y, y + 0.28, a - D(11), a + D(11), 0.3, 0.12, ny=1, na=4)
            y += 0.95
    for a in (D(6), D(174)):
        skin(p, "Accent", -2.15, 5.2, a - D(5), a + D(5), 0.12, 0.16, na=2)
        for y in [-1.9 + 0.62 * i for i in range(12)]:
            if not (a == D(6) and -1.2 < y < 1.75):
                rivs(y, a, 0.1, 0.14)
        y = -1.6
        while y < 5:
            if not (a == D(6) and -1.3 < y < 1.8):
                skin(p, "Detail", y, y + 0.22, a - D(10), a + D(9), 0.2, 0.09, ny=1, na=3)
            y += 1.25

    # printed panels, pressed into raised shapes
    def star(q, ch, y, a, R, r, off):
        c = P(y, a, off)
        n = (P(y, a, off + 0.5) - c).normalized()
        u = V3(0, 1, 0)
        v = n.cross(u).normalized()
        f = face(c, u, v, n)
        q.slab(
            ch,
            f,
            [
                (
                    math.cos(TAU * i / 10 + math.pi / 2) * (R if i % 2 == 0 else r),
                    math.sin(TAU * i / 10 + math.pi / 2) * (R if i % 2 == 0 else r),
                )
                for i in range(10)
            ],
            0.14,
            0.03,
        )

    # a blue lightning band along the lower half, both sides
    for a, y0, y1 in ((D(-14), 1.9, 5.0), (D(194), -1.9, 5.0)):
        y = y0
        k = 0
        while y < y1 - 0.2:
            skin(p, "Foam", y, min(y1, y + 0.62), a - D(9) + D(5) * (k % 2), a + D(5) + D(5) * (k % 2), 0.09, 0.1)
            y += 0.6
            k += 1
        along_y(p, "Ivory", a - D(17), y0, y1, 0.03, 0.07)
        along_y(p, "Ivory", a + D(18), y0, y1, 0.03, 0.07)
    skin(p, "Foam", -1.7, 1.6, D(112), D(150), 0.1)
    skin(p, "Ivory", -1.45, 1.35, D(117), D(145), 0.16)
    for y in (-1.0, 0, 1.0):
        star(p, "Red", y, D(131), 0.42, 0.18, 0.15)
    skin(p, "Foam", -0.9, 1.7, D(58), D(78), 0.09)
    for k in range(5):
        skin(p, "Accent", -0.75 + k * 0.5, -0.5 + k * 0.5, D(60), D(76), 0.15, 0.1)

    # the back of the -x side: a round porthole with a brass ring, and stamped louvres
    def disc_at(y, a, R, ch, off, th, n=24, ch2=None):
        c = P(y, a, off)
        nn = (P(y, a, off + 0.5) - P(y, a, off)).normalized()
        spun(p, ch, c - nn * 0.15, c + nn * th, [(0, R), (0.75, R), (1, R * 0.86)], n)
        return c, nn

    c, nn = disc_at(3.0, D(178), 0.95, "Gold", 0.05, 0.28)
    spun(p, "Foam", c, c + nn * 0.34, [(0, 0.74), (1, 0.72)], 24)
    star(p, "Ivory", 3.0, D(178), 0.56, 0.25, 0.36)
    for i in range(8):
        u = V3(0, 1, 0)
        v = nn.cross(u)
        p.rivet(face(c + nn * 0.28 + (u * math.cos(TAU * i / 8) + v * math.sin(TAU * i / 8)) * 0.84, u, v, nn), 0, 0, 0, 0.08)
    for k in range(5):
        around(p, "Hardware", -1.55 + k * 0.34, D(188), D(214), 0.06, 0.09)
    for a in (D(222), D(318)):
        for y in [-1.8 + 0.75 * i for i in range(10)]:
            rivs(y, a, 0.09)
        along_y(p, "Gold", a, -1.9, 4.9, 0, 0.06)
    skin(p, "Accent", 0.2, 1.9, D(238), D(302), 0.1)
    skin(p, "Hardware", 0.5, 1.6, D(255), D(285), 0.16)
    for y in (-0.55, 2.2):
        around(p, "Detail", y, D(174), D(366), 0.05, 0.1)
    for i, (y, a) in enumerate(((2.15, D(40)), (2.15, D(140)), (-1.9, D(40)), (-1.9, D(140)))):
        disc_at(y, a, 0.24, "Gold", 0.02, 0.2, 10)
    # ---- the cockpit: a window frame of bent tin, a floor, dials, and a vacuum tube as the pilot
    for a in (D(12), D(168)):
        along_y(p, "Accent", a, WY0 - 0.05, WY1 + 0.05, 0.02, 0.17)
    for y in (WY0, WY1):
        around(p, "Accent", y, D(12), D(168), 0.02, 0.2)
    for y in (WY0, WY1):
        for a in (D(40), D(65), D(115), D(140)):
            rivs(y, a, 0.11, 0.15)
    p.slab("Hardware", frame((0, 0, -1.05), X, Y), [(-1.9, 2.4), (1.9, 2.4), (1.5, 4.7), (-1.5, 4.7)], 0.3, 0.08)
    p.slab("Hardware", frame((0, 2.5, 0), X, Z), box(-2.0, -1.2, 2.0, 0.9, 0.6), 0.18, 0.05)
    for x in (-1.3, 1.3):
        gauge(p, face((x, 2.7, -0.1), X, Z, Y), 0.46, "Gold")
    for x in (-1.35, 1.35):
        for k in range(3):
            spun(p, "Red" if k == 1 else "Ivory", (x, 3.1 + k * 0.42, -1.1), (x, 3.1 + k * 0.42, -0.82), [(0, 0.13), (1, 0.1)], 8)
    # socket, plates and grid of the tube (the glass is made by the effect)
    TY, TZ = 3.6, -0.75
    spun(p, "Gold", (0, TY, TZ - 0.05), (0, TY, TZ + 0.5), [(0, 1.0), (0.3, 1.0), (0.4, 0.78), (0.9, 0.78), (1, 0.68)], 24)
    spun(p, "Hardware", (0, TY, TZ + 0.5), (0, TY, TZ + 0.72), [(0, 0.66), (1, 0.62)], 20)
    for i in range(6):
        t = TAU * i / 6
        line(
            p,
            "Detail",
            [(math.cos(t) * 0.5, TY + math.sin(t) * 0.5, TZ + 0.65), (math.cos(t) * 0.5, TY + math.sin(t) * 0.5, TZ + 2.0)],
            0.045,
        )
    for s in (-1, 1):
        p.slab("Hardware", frame((s * 0.36, TY, 0), Y, Z), box(-0.26, TZ + 0.9, 0.26, TZ + 1.85, 0.06), 0.07, 0.015)
    for z in (TZ + 0.9, TZ + 1.95):
        tube(
            p,
            "Detail",
            [(-0.04, 0.44), (-0.04, 0.56), (0.04, 0.56), (0.04, 0.44)],
            20,
            Matrix.Translation((0, TY, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"),
        )
    fil = b.node("fil", (0, TY, TZ + 1.4), None, 0)
    pipe(fil, "Glow", [(math.cos(i * 1.25) * 0.22, math.sin(i * 1.25) * 0.22, -0.62 + i * 0.046) for i in range(28)], 0.075, 6, 1)
    spun(fil, "Glow", (0, 0, -0.55), (0, 0, 0.55), [(0, 0.03), (0.5, 0.11), (1, 0.03)], 8)
    b.spots["tube"] = [0, TY, TZ + 0.65]
    # ---- the torn hole on the right: ragged tin bent outwards, and the clockwork behind it
    rr = random.Random(5)
    edge = (
        [P(-1.2 + 2.95 * i / 9, D(-40)) for i in range(10)]
        + [P(1.75, D(-40 + 92 * i / 7)) for i in range(1, 8)]
        + [P(1.75 - 2.95 * i / 9, D(52)) for i in range(1, 10)]
        + [P(-1.2, D(52 - 92 * i / 7)) for i in range(1, 7)]
    )
    line(p, "Detail", edge + [edge[0]], 0.11)
    mid = sum(edge, V3(0, 0, 0)) / len(edge)
    for i in range(0, len(edge), 2):
        a, c = edge[i], edge[(i + 1) % len(edge)]
        m = (a + c) / 2
        inw = mid - m
        inw.x = 0
        inw.normalize()
        tip = m + inw * rr.uniform(0.25, 0.6) + V3(rr.uniform(0.25, 0.6), 0, 0)
        p.bent(
            "Primary" if m.z < 0.1 else "Secondary",
            [m, (m + tip) / 2 + V3(0.1, 0, 0), tip],
            [(c - a).length * 0.95, 0.4, 0.08],
            0.08,
            (c - a).normalized(),
            0.02,
        )
    p.slab("Hardware", frame((0.35, 0, 0), Y, Z), box(-1.6, -2.3, 2.1, 1.9, 0.6), 0.25, 0.08)
    p.slab(
        "Gold",
        frame((1.0, 0, 0), Y, Z),
        [(-1.25, -1.75), (-0.85, -1.75), (1.75, 1.0), (1.75, 1.4), (1.35, 1.4), (-1.25, -1.35)],
        0.12,
        0.03,
    )

    def gear(name, c, r, teeth, th=0.28, ch="Gold", phase=0):
        g = b.node(name, c, None, 0)
        n = teeth * 4
        X0 = lambda x, a, rad: (x, math.cos(a) * rad, math.sin(a) * rad)
        out = [(r if i % 4 in (0, 1) else r - max(0.14, r * 0.16)) for i in range(n)]
        ringp = lambda x, rads: [X0(x, TAU * i / n + phase, rads[i]) for i in range(n)]
        g.loft(
            ch,
            F,
            [ringp(-th / 2, out), ringp(th / 2, out), ringp(th / 2, [r * 0.66] * n), ringp(-th / 2, [r * 0.66] * n), ringp(-th / 2, out)],
            False,
        )
        for k in range(5):
            a = TAU * k / 5
            g.slab(
                ch,
                frame((-th * 0.35, 0, 0), (0, math.cos(a), math.sin(a)), (0, -math.sin(a), math.cos(a))),
                box(0.1, -r * 0.09, r * 0.7, r * 0.09),
                th * 0.7,
                0.02,
            )
        spun(g, "Detail", (-th, 0, 0), (th * 0.9, 0, 0), [(0, r * 0.28), (0.7, r * 0.28), (0.75, r * 0.2), (1, r * 0.18)], 14)
        spun(g, "Red", (th * 0.8, 0, 0), (th * 1.3, 0, 0), [(0, r * 0.12), (1, r * 0.08)], 6)
        spun(p, "Detail", (0.5, c[1], c[2]), (c[0], c[1], c[2]), [(0, 0.16), (1, 0.16)], 8)

    gear("gearA", (1.75, -0.2, -0.45), 1.12, 18)
    gear("gearB", (1.95, 1.08, 0.36), 0.62, 10, ch="Copper", phase=0.2)
    gear("gearC", (1.6, 0.95, -1.05), 0.74, 12)
    gear("gearD", (2.15, -0.2, -0.45), 0.5, 8, 0.24, "Detail")
    gear("gearE", (1.3, -0.55, 0.9), 0.66, 11, ch="Detail")
    # the mainspring in its drum: a flat steel ribbon wound up
    sp = b.node("spring", (1.7, 0.55, -0.0), None, 0)
    spring_pts = [(0, math.cos(a) * (0.1 + 0.033 * a), math.sin(a) * (0.1 + 0.033 * a)) for a in [i * 0.3 for i in range(64)]]
    sp.bent("Foam", [Vector(v) + V3(0, 0, 0) for v in spring_pts], [0.3] * 64, 0.07, V3(1, 0, 0), 0.02)
    spun(sp, "Gold", (-0.25, 0, 0), (0.3, 0, 0), [(0, 0.18), (1, 0.14)], 8)
    spring(p, (1.5, -1.0, 0.2), (1.6, -0.55, -1.65), 0.25, 5, 0.075, "Detail")
    # ---- the butterfly key in its back
    KD = V3(0, -0.8, 0.6)
    K0 = V3(0, -1.75, 0.95)
    spun(p, "Gold", K0 - KD * 0.25, K0 + KD * 0.5, [(0, 0.9), (0.3, 0.9), (0.4, 0.62), (0.85, 0.6), (1, 0.45)], 20)
    boltring(p, K0 + KD * 0.06, (1, 0, 0), KD.cross(V3(1, 0, 0)), 0.74, 6, 0.1)
    key = b.node("key", tuple(K0), (math.atan2(0.8, 0.6), 0, 0), 0.03)
    spun(key, "Detail", (0, 0, 0), (0, 0, 2.1), [(0, 0.28), (0.6, 0.28), (0.62, 0.4), (0.7, 0.4), (0.72, 0.25), (1, 0.25)], 14)
    spun(key, "Gold", (0, 0, 1.85), (0, 0, 2.45), [(0, 0.3), (0.3, 0.5), (0.8, 0.46), (1, 0.3)], 14)
    for s in (-1, 1):

        def ringpts(R1, R2, n=32):
            out = []
            for i in range(n):
                a = TAU * i / n
                c, sn = math.cos(a), math.sin(a)
                d = math.atan2(sn, s * c)
                nk = 1 - 0.3 * math.exp(-((d / 0.34) ** 2))
                fl = 1 + 0.38 * max(0, s * c)
                out.append(V3(s * 1.25 + c * R1 * nk, 0, 2.75 + sn * R2 * fl * nk))
            return out

        o, i_ = ringpts(1.1, 0.98), ringpts(0.42, 0.36)
        fy = lambda pts, y: [(v.x, y, v.z) for v in pts]
        key.loft("Accent", F, [fy(o, -0.14), fy(o, 0.14), fy(i_, 0.14), fy(i_, -0.14), fy(o, -0.14)], False)
        key.loop("Gold", o, 0.12)
        key.loop("Gold", i_, 0.09)
    b.spots["key"] = [0, -1.75 - 0.8 * 2.2, 0.95 + 0.6 * 2.2]

    # ---- tail boom, fin and tail rotor
    def boom_ring(y, w, h, z):
        return [(x, y, z + zz) for x, zz in box(-w, -h, w, h, min(w, h) * 0.55)]

    p.loft("Secondary", F, [boom_ring(-1.9, 0.85, 0.8, -0.95), boom_ring(-3.4, 0.62, 0.58, -0.85), boom_ring(-5.35, 0.34, 0.34, -0.55)])
    for k, y in enumerate((-2.55, -3.35, -4.15, -4.9)):
        w = 0.9 - (-y - 1.9) * 0.16
        z = -0.95 + (-y - 1.9) * 0.115
        p.loft(
            "Primary" if k % 2 == 0 else "Foam", F, [boom_ring(y - 0.2, w + 0.02, w + 0.0, z), boom_ring(y + 0.2, w + 0.07, w + 0.04, z)]
        )
        for s in (-1, 1):
            p.rivet(face((s * (w + 0.05), y + 0.35, z), Y, Z, (s, 0, 0)), 0, 0, 0, 0.09)
    line(p, "Hardware", [(0, -1.6, 0.25), (0, -3.4, -0.1), (0, -5.0, -0.1)], 0.1)
    for y, z in ((-2.6, 0.05), (-3.8, -0.12)):
        p.slab("Gold", frame((-0.25, y, z - 0.35), X, Y), box(0, -0.14, 0.5, 0.14), 0.45, 0.05)
    p.slab("Primary", frame((-0.14, 0, 0), Y, Z), [(-5.6, -0.7), (-4.3, -0.55), (-4.5, 0.5), (-5.3, 2.0), (-5.8, 1.9)], 0.28, 0.08)
    p.slab("Accent", frame((-0.2, 0, 0), Y, Z), [(-5.6, 0.65), (-4.75, 0.75), (-4.95, 1.15), (-5.68, 1.05)], 0.4, 0.05)
    line(p, "Detail", [(0, -5.6, -0.7), (0, -5.8, 1.9), (0, -5.3, 2.05), (0, -4.5, 0.5)], 0.09)
    p.slab(
        "Foam",
        frame((0, 0, -0.9), X, Y),
        [(-1.7, -4.55), (1.7, -4.55), (1.55, -3.95), (0.3, -3.7), (-0.3, -3.7), (-1.55, -3.95)],
        0.16,
        0.05,
    )
    for s in (-1, 1):
        p.slab("Accent", frame((s * 1.68 - 0.09, 0, 0), Y, Z), box(-4.65, -1.35, -3.95, -0.4, 0.2), 0.18, 0.05)
    spun(p, "Gold", (-0.3, -4.85, -0.5), (0.62, -4.85, -0.5), [(0, 0.34), (0.5, 0.34), (0.6, 0.22), (1, 0.2)], 14)
    tl = b.node("tail", (0.66, -4.85, -0.5), None, 0.02)
    spun(tl, "Hardware", (-0.1, 0, 0), (0.28, 0, 0), [(0, 0.3), (0.7, 0.28), (1, 0.12)], 12)
    for k in range(4):
        a = TAU * k / 4 + 0.35
        e = V3(0, math.cos(a), math.sin(a))
        t = V3(0, -math.sin(a), math.cos(a))
        f = frame((0, 0, 0), e, t + V3(0.25, 0, 0))
        tl.slab(
            "Detail",
            f,
            [(0.2, -0.1), (0.5, -0.22), (0.95, -0.28), (1.12, -0.1), (1.12, 0.14), (0.95, 0.28), (0.5, 0.18), (0.2, 0.1)],
            0.08,
            0.02,
        )
        tl.slab("Red", f @ Matrix.Translation((0, 0, 0.01)), box(0.84, -0.23, 1.06, 0.23, 0.07), 0.1, 0.02)
    # ---- mast, winding crown and the main rotor, cut from sheet metal
    MY = 0.35
    spun(p, "Gold", (0, MY, 2.3), (0, MY, 2.75), [(0, 1.05), (0.6, 1.05), (0.7, 0.8), (1, 0.7)], 24)
    boltring(p, (0, MY, 2.74), X, Y, 0.86, 8, 0.1)
    spun(p, "Detail", (0, MY, 2.7), (0, MY, 4.3), [(0, 0.32), (0.3, 0.32), (0.34, 0.45), (0.44, 0.45), (0.48, 0.26), (1, 0.26)], 14)
    for s in (-1, 1):
        line(p, "Hardware", [(s * 1.25, MY - 0.9, 2.0), (s * 0.9, MY - 0.5, 3.0), (s * 0.3, MY, 3.4)], 0.12)
    crown = b.node("crown", (0, MY, 3.0), None, 0)
    spun(crown, "Gold", (0, 0, -0.1), (0, 0, 0.12), [(0, 0.72), (1, 0.72)], 24)
    for k in range(16):
        a = TAU * k / 16
        crown.slab(
            "Gold",
            frame((0, 0, 0.08), (math.cos(a), math.sin(a), 0), (-math.sin(a), math.cos(a), 0)),
            box(0.5, -0.07, 0.72, 0.07),
            0.24,
            0.02,
        )
    ro = b.node("rotor", (0, MY, 4.35), None, 0.02)
    spun(ro, "Hardware", (0, 0, -0.28), (0, 0, 0.3), [(0, 0.5), (0.2, 0.75), (0.8, 0.75), (1, 0.55)], 20)
    spun(ro, "Red", (0, 0, 0.28), (0, 0, 0.75), [(0, 0.45), (0.5, 0.42), (0.8, 0.28), (1, 0.05)], 20)
    # four blades: the game spins the mesh about its middle, and an even count puts that middle on the axle
    for k in range(4):
        a = TAU * k / 4 + 0.52
        e = V3(math.cos(a), math.sin(a), 0)
        t = V3(-math.sin(a), math.cos(a), 0)
        f = frame((0, 0, 0), e, t + V3(0, 0, 0.14))
        ro.slab("Detail", f, box(0.4, -0.22, 1.55, 0.22, 0.05), 0.14, 0.03)
        ro.slab(
            "Accent",
            f @ Matrix.Translation((0, 0, -0.02)),
            [(1.2, -0.42), (4.75, -0.62), (5.2, -0.45), (5.42, 0), (5.2, 0.45), (4.75, 0.62), (1.2, 0.42)],
            0.11,
            0.025,
        )
        ro.slab(
            "Red",
            f @ Matrix.Translation((0, 0, -0.04)),
            [(3.95, -0.59), (4.75, -0.64), (5.22, -0.47), (5.45, 0), (5.22, 0.47), (4.75, 0.64), (3.95, 0.59)],
            0.15,
            0.025,
        )
        ro.slab("Ivory", f @ Matrix.Translation((0, 0, 0.02)), box(3.6, -0.56, 3.8, 0.56), 0.12, 0.02)
        line(ro, "Detail", [f @ V3(1.3, 0.0, 0.12), f @ V3(3.5, 0, 0.12)], 0.07)
        for x in (0.7, 1.35):
            for y in (-0.14, 0.14):
                ro.rivet(f, x, y * (1 if x < 1 else 2), 0.13, 0.09)
        # the flybar weights between the blades
        a2 = a + math.pi / 4
        e2 = V3(math.cos(a2), math.sin(a2), 0.06)
        line(ro, "Detail", [e2 * 0.5 + V3(0, 0, 0.2), e2 * 2.15 + V3(0, 0, 0.2)], 0.08)
        ro.ball("Gold", e2 * 2.3 + V3(0, 0, 0.2), 0.3, 12)
    # ---- an antenna with a bead, a filler cap and an exhaust stub
    line(p, "Detail", [(-1.3, -1.0, 1.9), (-1.9, -1.9, 3.1), (-2.2, -2.9, 3.6)], 0.07, 4)
    p.ball("Red", (-2.2, -2.9, 3.6), 0.28, 12)
    spun(p, "Gold", (1.05, -1.25, 1.6), (1.35, -1.45, 2.3), [(0, 0.4), (0.6, 0.4), (0.65, 0.52), (1, 0.5)], 10)
    for k in range(2):
        spun(
            p, "Hardware", (-1.6, -1.5 + k * 0.7, -1.6), (-2.6, -1.9 + k * 0.7, -1.85), [(0, 0.28), (0.8, 0.3), (0.85, 0.38), (1, 0.36)], 12
        )
    # headlamps on the chin
    for s in (-1, 1):
        c = V3(s * 1.15, 4.75, -1.75)
        spun(p, "Gold", c - V3(0, 0.6, 0), c + V3(0, 0.12, 0), [(0, 0.2), (0.4, 0.46), (0.9, 0.56), (1, 0.5)], 18)
        spun(
            b.node(f"eye{'R' if s > 0 else 'L'}", tuple(c + V3(0, 0.12, 0)), None, 0),
            "Glow",
            (0, 0, 0),
            (0, 0.2, 0),
            [(0, 0.4), (1, 0.2)],
            16,
        )
    # ---- skids of bent tin tube, with flat straps
    for s in (-1, 1):
        line(
            p,
            "Foam",
            [(s * 2.75, -2.6, -4.7), (s * 2.75, -1.8, -5.05), (s * 2.75, 3.2, -5.05), (s * 2.75, 4.4, -4.8), (s * 2.75, 5.0, -4.15)],
            0.27,
            5,
        )
        p.ball("Gold", (s * 2.75, 5.0, -4.15), 0.34, 12)
        p.ball("Gold", (s * 2.75, -2.6, -4.7), 0.34, 12)
        for y in (-0.9, 2.3):
            pts = [V3(s * 1.45, y, -2.25), V3(s * 2.2, y, -3.1), V3(s * 2.7, y, -4.9)]
            p.bent("Detail", pts, [0.6, 0.5, 0.5], 0.14, V3(0, 1, 0), 0.03)
            for y2 in (-0.36, 0.36):
                spun(p, "Gold", (s * 2.75, y + y2 - 0.08, -5.05), (s * 2.75, y + y2 + 0.08, -5.05), [(0, 0.36), (1, 0.36)], 12)
            for t in (0.25, 0.75):
                c = pts[0].lerp(pts[1], t)
                p.rivet(face(c + V3(s * 0.1, 0, 0.06), Y, (pts[1] - pts[0]), (s, 0, 0.6)), 0, 0, 0, 0.1)
        line(p, "Hardware", [(s * 2.3, -0.9, -3.5), (s * 2.3, 2.3, -3.5)], 0.1)
    # ---- the nail gun under the nose, with its strip of nails and an air hose
    GZ = -3.15
    p.slab("Hardware", frame((-0.45, 0, 0), Y, Z), [(1.9, -3.0), (3.6, -3.0), (3.2, -2.2), (2.3, -2.2)], 0.9, 0.12)
    spun(
        p,
        "Accent",
        (0, 1.55, GZ),
        (0, 4.0, GZ),
        [(0, 0.55), (0.06, 0.76), (0.16, 0.76), (0.2, 0.66), (0.85, 0.66), (0.9, 0.8), (1, 0.72)],
        20,
    )
    spun(p, "Hardware", (0, 1.3, GZ), (0, 1.6, GZ), [(0, 0.5), (0.5, 0.62), (1, 0.6)], 20)
    boltring(p, (0, 4.0, GZ), X, Z, 0.55, 6, 0.09)
    spun(p, "Detail", (0, 4.0, GZ), (0, 4.9, GZ), [(0, 0.5), (0.4, 0.5), (0.45, 0.34), (1, 0.34)], 14)
    spun(p, "Hardware", (0, 4.85, GZ), (0, 5.9, GZ), [(0, 0.42), (0.2, 0.42), (0.25, 0.26), (0.8, 0.26), (0.82, 0.38), (1, 0.36)], 14)
    for y in (5.05, 5.25, 5.45):
        tube(p, "Red", [(y, 0.25), (y, 0.38), (y + 0.08, 0.38), (y + 0.08, 0.25)], 14, Matrix.Translation((0, 0, GZ)))
    MA, MB = V3(0, 4.45, -3.75), V3(0, 2.0, -5.1)
    md = MB - MA
    for s in (-1, 1):
        line(p, "Hardware", [MA + V3(s * 0.34, 0, 0), MB + V3(s * 0.34, 0, 0)], 0.1)
        line(p, "Hardware", [MA + V3(s * 0.34, 0, -0.62), MB + V3(s * 0.34, 0, -0.62)], 0.1)
    for t in (0, 1):
        p.slab("Accent", frame(MA.lerp(MB, t) + V3(-0.48, -0.14, -0.75), X, Z), box(0, 0, 0.96, 0.9, 0.15), 0.26, 0.05)
    for i in range(11):
        c = MA.lerp(MB, (i + 0.7) / 12) + V3(0, 0, -0.2)
        spun(p, "Detail", c + V3(0, -0.7, 0), c + V3(0, 0.95, 0), [(0, 0.1), (0.85, 0.1), (1, 0.01)], 6)
        spun(p, "Detail", c + V3(0, -0.82, 0), c + V3(0, -0.68, 0), [(0, 0.24), (1, 0.24)], 8)
    line(p, "Gold", [MA + V3(0, -0.2, -0.45), MB + V3(0, -0.2, -0.45)], 0.07)
    braid(p, [(0, 1.35, GZ), (-0.6, 0.4, -3.6), (-1.3, 0.2, -3.0), (-1.4, 0.4, -2.2)], 0.2, "Gold")
    b.spots["muzzle"] = [0, 5.95, GZ]
    b.shine = dict(
        Primary=(0.45, 0.3),
        Secondary=(0.35, 0.42),
        Accent=(0.45, 0.3),
        Detail=(0.9, 0.28),
        Gold=(0.95, 0.28),
        Foam=(0.45, 0.32),
        Red=(0.4, 0.3),
        Ivory=(0.2, 0.4),
        Copper=(0.95, 0.3),
    )
    chips(p, 26, 3, "Primary", 0.7)
    chips(p, 16, 5, "Secondary", 0.6)
    chips(p, 8, 7, "Accent", 0.5)
    return b
