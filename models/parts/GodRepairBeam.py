"""God repairbeam, "Aqua Vitae". (Pilgrim set): a marble spring. A shell basin holds a sphere of living water; two broad ribbons of it wind round the part and join in a gold lotus. y forward, mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#dedbd4", Secondary="#2f7466", Accent="#e0a838", Hardware="#17232a", Detail="#ffdf8a", Ivory="#ffeccc", Red="#c8382c"
)
# The two ribbons of water turn slowly round the part and flow into the lotus.
MESHES = {
    "Glow.HaloA": [("rib*", None)],
    "Primary.HaloB": [("ride*", None)],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Ivory", "Gold", "Red", "Copper"))],
    "Hardware": [("*", ("Hardware", "Rock", "Void", "Secondary", "Detail", "Foam"))],
    "Glow": [("*", ("Glow",))],
}
# Living water in solid pieces: deep in the middle, a bright skin, nets of light. The ribbons have bright edges.
GLOW = "#999990"
WATER = ((0, 0.14, 0.18), (0, 0.45, 0.4), (0.08, 0.76, 0.6), (0.42, 0.98, 0.8), (0.9, 1, 0.92))


def water(at):
    p = Vector(at)
    x, y, z = at
    d = math.dist(at, (0, -0.7, 0))
    net = max(0, 1 - abs(noise.noise(p * 1.25 + noise.noise_vector(p * 0.9) * 0.7)) * 7)
    if d < 2.46:  # the sphere
        r = max(d, 0.01)
        facing = max(abs(x) / r, 0.9 * abs(z) / r)
        warm = max(0, facing - 0.86) * 7
        if warm * (0.6 + noise.noise(p * 2)) > 0.55:
            return (((0.7, 0.9, 0.6), (1, 0.96, 0.7)), warm - 0.4)
        return (WATER, 0.16 + 0.55 * (1 - facing) + 0.42 * net + 0.16 * noise.noise(p * 0.8))
    if y > 9:  # the bud
        return (WATER, 0.9)
    streak = noise.noise(Vector((x * 2.2, y * 0.55, z * 2.2)))
    return (WATER, 0.4 + 0.75 * streak + 0.25 * net)


SHADES = {"Glow": lit(GLOW, water)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("GodRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    _nd = b.node

    def _flat(*a, **k):
        q_ = _nd(*a, **k)
        q_.bevel = 0
        return q_

    b.node = _flat
    from kit.kit import _curve

    V_ = Vector
    rr = random.Random(11)

    def ys(q, ch, y0, y1, prof, n=28, x=0, z=0):
        spun(q, ch, (x, y0, z), (x, y1, z), prof, n)

    def yr(q, ch, y0, y1, r0, r1, c=0.07, n=36):
        spun(q, ch, (0, y0, 0), (0, y1, 0), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    def circ(c, u, v, r, n=28):
        return [V_(c) + V_(u) * math.cos(TAU * i / n) * r + V_(v) * math.sin(TAU * i / n) * r for i in range(n)]

    # ---- the pump behind the shell: the spring's engine, dark bronze and gold
    lug(p, (-3.6, -5.4, 0), (-2.4, -5.4, 0), 1.6)
    ys(p, "Hardware", -9.5, -6.7, [(0, 0.6), (0.08, 1.25), (0.2, 1.45), (0.26, 1.25), (0.75, 1.3), (0.85, 1.55), (1, 1.1)], 20)
    for y in (-9.0, -7.55):
        yr(p, "Accent", y, y + 0.26, 1.05, 1.62, 0.06, 28)
        boltring(p, V_((0, y + 0.27, 0)), X, Z, 1.46, 8, 0.1)
    ys(p, "Accent", -9.98, -9.4, [(0, 0.1), (0.4, 0.5), (0.6, 0.35), (1, 0.8)], 16)
    for s in (1, -1):
        ys(p, "Primary", -9.2, -7.3, [(0, 0.2), (0.08, 0.46), (0.92, 0.46), (1, 0.2)], 14, z=s * 1.95)
        for y in (-8.95, -8.3, -7.65):
            spun(p, "Accent", (0, y, s * 1.95), (0, y + 0.18, s * 1.95), ring(0.3, 0.58, 0.18, 0.04), 14)
        pipe(p, "Accent", [(0, -9.2, s * 1.95), (0, -9.7, s * 1.6), (0, -9.7, s * 0.8), (0, -9.3, s * 0.4)], 0.17, 8, 5)
        pipe(p, "Accent", [(0, -7.3, s * 1.95), (-0.6, -6.7, s * 2.4), (-1.6, -5.9, s * 2.2), (-2.5, -5.4, s * 1.4)], 0.2, 8, 5)
    gauge(p, face((1.34, -8.15, 0), Y, Z, X), 0.66, "Accent", "Ivory", 1.0)

    # ---- the shell basin: a great scallop on the mech's side that cups the water. Fluted marble, a gold rib in every valley, a waved gold lip
    def shell_pt(u, th, off=0.0):
        fl = abs(math.sin((th + 1) * math.pi * 4.5)) ** 0.7 * 2 - 1
        z = 3.68 * math.sin(th * math.pi / 2) * math.sin(u * math.pi / 2) ** 0.55
        y = -6.7 + u**0.95 * (7.2 + 2.0 * math.cos(th * math.pi / 2) ** 1.3) + 0.5 * u**6 * fl
        x = -2.75 + 1.55 * u**2.2 * (0.45 + 0.55 * abs(th)) - 0.75 * u**0.6 * fl + off
        return V_((x, y, z))

    NU = 14
    NF = 9
    for k in range(NF):
        TH = [-1 + 2 * (k + i / 6) / NF for i in range(7)]
        rings = []
        for j in range(NU + 1):
            u = 0.06 + 0.94 * j / NU
            rings.append(([tuple(shell_pt(u, t_, 0.2)) for t_ in TH] + [tuple(shell_pt(u, t_, -0.18)) for t_ in reversed(TH)])[::-1])
        p.loft("Primary", F, rings)
        a, m = -1 + 2 * k / NF, -1 + 2 * (k + 0.5) / NF
        pipe(p, "Accent", [shell_pt(u, a, 0.24) for u in (0.07 + 0.93 * i / 9 for i in range(10))], lambda u: 0.05 + 0.07 * u, 6, 1)
        p.ball("Detail", tuple(shell_pt(1, a, 0.1)), 0.3, 8)
        pipe(
            p,
            "Detail",
            [shell_pt(u, m + 0.04 * math.sin(u * 9 + k * 2), 0.24) for u in (0.3, 0.42, 0.54, 0.66, 0.78, 0.9)],
            lambda u: 0.035 * (1 - u * 0.5),
            4,
            3,
        )
        pipe(p, "Accent", [shell_pt(u, a, -0.22) for u in (0.1, 0.35, 0.6, 0.85, 1)], 0.08, 5, 3)
    p.ball("Detail", tuple(shell_pt(1, 1, 0.1)), 0.3, 8)
    pipe(p, "Accent", [shell_pt(1, -1 + i / 42, 0.04) for i in range(85)], 0.24, 8, 1)
    pipe(p, "Accent", [shell_pt(0.34, -1 + i / 20, 0.3) for i in range(41)], 0.12, 6, 1)
    pipe(p, "Secondary", [shell_pt(0.66, -1 + i / 36, 0.3) for i in range(73)], 0.22, 6, 1)
    for s in (1, -1):
        pipe(p, "Accent", [shell_pt(u, s, 0) for u in (0.06 + 0.94 * i / 10 for i in range(11))], 0.18, 8, 1)
        p.slab(
            "Accent",
            frame((-2.7, -6.9, s * 0.5), Y, Z),
            [(-0.3, -0.3), (1.2, -0.1), (1.0, 0.9 if s > 0 else 0.5), (0, 0.6 if s > 0 else 0.3)],
            0.7,
            0.12,
        )
    spun(p, "Hardware", (-3.3, -6.6, 0), (-1.7, -6.6, 0), [(0, 0.6), (0.15, 0.9), (0.85, 0.9), (1, 0.5)], 20)
    spun(p, "Detail", (-1.75, -6.6, 0), (-1.45, -6.6, 0), [(0, 0.5), (0.6, 0.45), (1, 0.2)], 14)
    pipe(p, "Hardware", [(0, -6.9, 0), (-1.0, -6.4, 0), (-2.4, -6.3, 0)], 0.5, 10, 4)
    # ---- the water: a sphere in the middle, held by two gold bands with mint stones
    ORB = V_((0, -0.7, 0))
    R_ = 2.4
    orb = b.node("orb", tuple(ORB), None, 0)
    bmesh.ops.create_icosphere(orb.mesh["Glow"], subdivisions=4, radius=R_)
    for k, (u, v) in enumerate(
        (
            (V_((0, 1, 0)), V_((0, 0, 1))),
            (V_((0, 1, 0)), V_((0.87, 0, -0.5))),
        )
    ):
        pts = [
            ORB + u * math.cos(a) * (R_ + 0.22) + v * math.sin(a) * (R_ + 0.22)
            for a in (math.pi * 0.62 + math.pi * 0.76 * i / 20 for i in range(21))
        ]
    for s in (1, -1):
        pipe(
            p,
            "Accent",
            [ORB + V_((0, math.cos(a) * 2.5, s * math.sin(a) * 2.5)) for a in (0.5 + 2.2 * i / 16 for i in range(17))],
            0.13,
            8,
            1,
        )
        for a in (0.5, 1.57):
            c = ORB + V_((0, math.cos(a) * 2.5, s * math.sin(a) * 2.5))
            p.ball("Detail", tuple(c), 0.3, 10)
    # ---- the struts that carry the nozzle
    for a in (math.radians(90), math.radians(-90), math.radians(180)):
        e, t = E2(a)
        pts = [e * 3.3 + yv(-0.9), e * 2.95 + yv(1.6), e * 1.75 + yv(4.2), e * 1.2 + yv(6.7)]
        pipe(p, "Hardware", pts, lambda u: 0.32 - 0.1 * u, 10, 6)
        pipe(p, "Accent", [q + e * 0.34 for q in pts], lambda u: 0.1 - 0.03 * u, 6, 6)
        for q in (pts[1], pts[2]):
            p.ball("Accent", tuple(q), 0.42, 10)
        spun(p, "Detail", pts[1] + e * 0.3, pts[1] + e * 0.66, [(0, 0.2), (0.5, 0.16), (1, 0.02)], 8)
    pipe(p, "Accent", circ((0, 4.3, 0), X, Z, 1.72, 36) + [V_((1.72, 4.3, 0))], 0.1, 6, 1)
    for i in range(12):
        a = TAU * i / 12
        e, t = E2(a)
        p.bent(
            "Primary" if i % 2 else "Accent",
            [e * 1.72 + yv(4.3), e * 2.05 + yv(4.75), e * 1.95 + yv(5.3)],
            [0.34, 0.24, 0.03],
            0.1,
            t,
            0.02,
        )
    # ---- the gold lotus: the nozzle
    yr(p, "Accent", 6.4, 6.9, 0.7, 1.45, 0.12, 32)
    ys(p, "Hardware", 6.6, 7.5, [(0, 1.2), (0.5, 1.0), (1, 0.85)], 20)
    yr(p, "Detail", 7.3, 7.55, 0.6, 1.02, 0.06, 28)
    ys(p, "Accent", 7.4, 9.2, [(0, 0.75), (0.2, 0.55), (0.35, 0.66), (0.45, 0.42), (0.85, 0.34), (0.92, 0.46), (1, 0.38)], 16)
    for y in (7.0,):
        boltring(p, V_((0, 6.95, 0)), X, Z, 1.2, 10, 0.11)
    core = b.node("bud", (0, 9.25, 0), None, 0)
    core.ball("Glow", (0, 0, 0), 0.38, 12)

    def petal(q, ch, pts, W, th, t, rim="Detail"):
        n_ = len(pts) - 1
        C_ = _curve([V_(x) for x in pts], 4)
        m_ = len(C_) - 1
        W2 = []
        for i in range(m_ + 1):
            u = i / m_ * n_
            j = min(int(u), n_ - 1)
            f = u - j
            W2.append(W[j] + (W[j + 1] - W[j]) * f)
        pts, W = C_, W2
        q.bent(ch, pts, W, th, t, 0.04)
        for sd in (1, -1):
            pipe(q, rim, [V_(pt) + t * (sd * w * 0.5) for pt, w in zip(pts, W)], lambda u: 0.07 - 0.03 * u, 4, 1)

    for i in range(6):
        a = TAU * i / 6 + math.pi / 6
        e, t = E2(a)
        base = e * 0.85 + yv(7.3)
        q = b.node(f"petal{i}", tuple(base), None, 0)
        P_ = lambda r, y: e * r + yv(y) - base
        petal(q, "Accent", [P_(0.85, 7.3), P_(1.9, 7.8), P_(2.4, 8.7), P_(2.15, 9.8)], [0.4, 1.1, 0.85, 0.04], 0.2, t)
        petal(q, "Ivory", [P_(0.82, 7.55), P_(1.65, 7.98), P_(2.06, 8.75), P_(1.92, 9.55)], [0.24, 0.7, 0.5, 0.03], 0.1, t)
    for i in range(6):
        a = TAU * i / 6
        e, t = E2(a)
        petal(
            p, "Ivory", [e * 0.55 + yv(7.8), e * 1.1 + yv(8.4), e * 0.98 + yv(9.15), e * 0.6 + yv(9.55)], [0.35, 0.75, 0.55, 0.03], 0.12, t
        )
    b.spots["tip"] = [0, 9.6, 0]
    b.spots["orb"] = list(ORB)
    b.spots["R"] = R_
    # ---- the two ribbons of water: broad, from the top and the foot of the sphere round the whole part into the lotus
    ribs = []
    for k in range(2):
        a0 = k * math.pi + math.pi / 2
        path = []
        n = 44
        for i in range(n + 1):
            u = i / n
            a = a0 - u * math.pi * 2.0
            r = 2.0 * (1 - u) ** 1.5 + 0.75 * u + 2.15 * math.sin(math.pi * u) ** 0.8
            y = -1.4 + 10.6 * u
            path.append(V_((math.cos(a) * min(r, 3.95), y, math.sin(a) * min(r, 3.95))))
        rings = []
        data = []
        for i, c in enumerate(path):
            u = i / n
            tg = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
            rad = V_((c.x, 0, c.z)).normalized()
            w = tg.cross(rad).normalized()
            nn_ = w.cross(tg).normalized()
            W_ = 0.2 + 0.95 * math.sin(math.pi * (0.12 + 0.82 * u)) ** 1.1
            rings.append(
                [
                    tuple(c + w * sx * W_ / 2 + nn_ * sn)
                    for sx, sn in ((-1, 0), (-0.5, 0.07), (0.5, 0.07), (1, 0), (0.5, -0.07), (-0.5, -0.07))
                ]
            )
            data.append([list(c), list(w), W_])
        q = b.node("rib" + "AB"[k], (0, 0, 0), None, 0)
        q.loft("Glow", F, rings)
        ribs.append(data)
    b.spots["ribs"] = ribs

    # ---- lotus flowers that float: few big petals, a warm heart
    def lotus(name, at, up, size, n=6):
        q = b.node(name, at, None, 0)
        up = V_(up).normalized()
        u_ = up.orthogonal().normalized()
        v_ = up.cross(u_)
        S = size
        for i in range(n):
            a = TAU * i / n
            e = u_ * math.cos(a) + v_ * math.sin(a)
            t = up.cross(e)
            petal(
                q,
                "Ivory",
                [e * 0.15 * S, e * 0.62 * S + up * 0.12 * S, e * 0.95 * S + up * 0.48 * S],
                [0.2 * S, 0.66 * S, 0.03],
                0.09,
                t,
                "Ivory",
            )
            a += TAU / n / 2
            e = u_ * math.cos(a) + v_ * math.sin(a)
            t = up.cross(e)
            petal(
                q,
                "Primary",
                [e * 0.08 * S + up * 0.1 * S, e * 0.34 * S + up * 0.34 * S, e * 0.46 * S + up * 0.72 * S],
                [0.16 * S, 0.44 * S, 0.03],
                0.07,
                t,
                "Detail",
            )
        spun(q, "Accent", up * -0.1, up * 0.3 * S, [(0, 0.34 * S), (1, 0.2 * S)], 12)
        q.ball("Glow", tuple(up * 0.36 * S), 0.17 * S, 8)
        for i in range(7):
            a = TAU * i / 7
            q.ball("Detail", tuple(up * 0.38 * S + (u_ * math.cos(a) + v_ * math.sin(a)) * 0.26 * S), 0.06 * S, 6)
        return q

    # two ride on the ribbons and turn with them
    lotus("ride0", (3.1, 1.25, 0), (1, 0, 0), 1.2)
    lotus("ride1", (2.3, 5.5, 1.67), (0.81, 0, 0.59), 1.2)
    # ---- floating marble: pieces of the fountain's cornice that hang around the spring, each with a gold seam and a lotus or a drop
    b.spots["stones"] = []

    def cornice(name, a, y, r, span, L, flower):
        e, t = E2(a)
        at = e * r + yv(y)
        q = b.node(name, tuple(at), None, 0)
        b.spots["stones"].append(list(at))

        def ringp(an, yy, rr_):
            d, _ = E2(an)
            return d * rr_ + yv(yy) - at

        sec = [
            (-L / 2, -0.22),
            (-L / 2 + 0.2, 0.12),
            (-L * 0.2, 0.2),
            (-L * 0.15, 0.42),
            (L * 0.28, 0.42),
            (L * 0.33, 0.2),
            (L / 2 - 0.15, 0.16),
            (L / 2, -0.12),
            (L * 0.2, -0.34),
            (-L * 0.3, -0.36),
        ]
        rings = []
        for j in range(9):
            an = a - span / 2 + span * j / 8
            k = 1 - 0.45 * abs(j / 4 - 1) ** 3
            rings.append(
                [
                    tuple(ringp(an, y + sy * k + (0.3 * math.sin(j * 2.3 + i) if j in (0, 8) else 0), r + sr * k))
                    for i, (sy, sr) in enumerate(sec)
                ]
            )
        q.loft("Primary", F, rings)
        pipe(q, "Accent", [ringp(a - span / 2 + span * j / 8, y - L * 0.18, r + 0.44) for j in range(9)], 0.11, 6, 2)
        pipe(q, "Accent", [ringp(a - span / 2 + span * j / 8, y + L * 0.31, r + 0.44) for j in range(9)], 0.11, 6, 2)
        pipe(
            q,
            "Detail",
            [ringp(a + span * (u - 0.5) * 0.9, y + L * 0.1 * math.sin(u * 11), r + 0.45) for u in (i / 10 for i in range(11))],
            0.05,
            5,
            3,
        )
        for j in range(5):
            an = a - span * 0.36 + span * 0.18 * j
            q.ball("Detail", tuple(ringp(an, y + L * 0.06, r + 0.46)), 0.14, 8)
        for an in (a - span / 2, a + span / 2):
            spun(q, "Accent", ringp(an, y, r), ringp(an + (0.09 if an > a else -0.09), y, r), [(0, 0.34), (0.5, 0.42), (1, 0.08)], 8)
        if flower:
            lotus(name + "F", tuple(e * (r - 0.2) + yv(y) + V_((1.0, 0, 0))), e * 0.3 + V_((1, 0, 0)), 1.25)

    cornice("stone0", math.radians(64), 4.4, 3.45, 0.5, 2.2, True)
    cornice("stone1", math.radians(-64), 4.4, 3.45, 0.5, 2.2, True)
    cornice("stone2", math.radians(44), -5.8, 3.3, 0.6, 2.0, False)
    cornice("stone3", math.radians(-44), -5.8, 3.3, 0.6, 2.0, False)
    cornice("stone4", math.radians(130), 2.6, 3.6, 0.55, 2.4, False)
    cornice("stone5", math.radians(-130), 2.6, 3.6, 0.55, 2.4, False)
    b.shine = dict(
        Primary=(0.08, 0.2), Secondary=(0.1, 0.3), Accent=(0.95, 0.24), Detail=(0.96, 0.2), Hardware=(0.8, 0.36), Ivory=(0.05, 0.34)
    )
    return b
