"""Extinction repairbeam, "Last Rites". (Ice Age set): candles for the dead whose flames froze solid. y forward, mech at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(Primary="#242c3c", Secondary="#10131b", Accent="#a9e2ff", Hardware="#0e1014", Detail="#dbe6f2", Ivory="#e9dfc6")
# Its four plates of armor breathe, the upper pair and the lower pair.
MESHES = meshes(
    {
        "Primary.LampA": [("plate0", None), ("plate2", None)],
        "Primary.LampB": [("plate1", None), ("plate3", None)],
    }
)
# Clear ice in solid pieces: deep blue inside, bright ridges and cracks.
GLOW = "#999999"
ICE = ((0.08, 0.26, 0.46), (0.28, 0.52, 0.74), (0.52, 0.76, 0.93), (0.78, 0.92, 1), (0.97, 1, 1))


def frost(at):
    p = Vector(at)
    x, y, z = at
    crack = max(0, 1 - abs(noise.noise(Vector((x * 1.5, y * 0.75, z * 1.5)))) * 11)
    around = math.atan2(z, x)
    if -4.6 < y < 6.1 and math.hypot(x, z) < 2.7:  # the great flame
        ridge = max(0, math.cos(3 * around + y * 0.55 + 1.3 * noise.noise(p * 0.7))) ** 4
        return (ICE, 0.18 + 0.25 * noise.noise(p * 0.9) + 0.42 * ridge + 0.4 * crack + 0.04 * max(0, y))
    if y > 6.9:  # the blade
        return (ICE, 0.45 + 0.5 * crack + 0.25 * noise.noise(p * 2) + 0.05 * (y - 7))
    return (ICE, 0.55 + 0.35 * crack + 0.3 * noise.noise(p * 3))


SHADES = {"Glow": lit(GLOW, frost)}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("ExtinctionRepairBeam", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    _nd = b.node

    def _flat(*a, **k):
        q_ = _nd(*a, **k)
        q_.bevel = 0
        return q_

    b.node = _flat
    V_ = Vector
    rr = random.Random(10)

    def ys(q, ch, y0, y1, prof, n=28):
        spun(q, ch, (0, y0, 0), (0, y1, 0), prof, n)

    def yr(q, ch, y0, y1, r0, r1, c=0.07, n=36):
        spun(q, ch, (0, y0, 0), (0, y1, 0), ring(r0, r1, y1 - y0, min(c, (y1 - y0) * 0.35, (r1 - r0) * 0.35)), n)

    def circ(c, u, v, r, n=28):
        return [V_(c) + V_(u) * math.cos(TAU * i / n) * r + V_(v) * math.sin(TAU * i / n) * r for i in range(n)]

    def flame(q, ch, base, d, L, R, lobes=3, twist=4.5, n=18, m=14, sway=0.0, ph=0.0):
        """A flame as one solid: swollen near its foot, drawn out to a curled point, with twisted ridges."""
        base, d = V_(base), V_(d).normalized()
        u_ = d.orthogonal().normalized()
        v_ = d.cross(u_)
        rings = []
        for j in range(m + 1):
            u = j / m
            r = R * (math.sin(math.pi * min(1, (u * 0.86 + 0.09))) ** 1.15) * (1 - u) ** 0.55 * 1.3 + 0.012
            c = base + d * (L * u) + u_ * (math.sin(u * 4.6 + ph) * sway * u) + v_ * (math.sin(u * 6.0 + ph * 2) * sway * 0.5 * u)
            rings.append(
                [
                    tuple(c + (u_ * math.cos(a) + v_ * math.sin(a)) * r * (1 + 0.2 * math.cos(lobes * a + u * twist) ** 3))
                    for a in (TAU * i / n for i in range(n))
                ]
            )
        q.loft(ch, F, rings)

    def icicle(q, ch, at, d, L, r, n=6):
        at, d = V_(at), V_(d).normalized()
        spun(q, ch, at, at + d * L, [(0, r), (0.25, r * 0.72), (0.4, r * 0.8), (1, 0.005)], n)

    # ---- the mount and the rear: the great candle's holder, black silver, with gothic windows
    lug(p, (-3.6, -6.6, 0), (-1.5, -6.6, 0), 1.7)
    ys(
        p,
        "Primary",
        -9.6,
        -5.2,
        [(0, 0.6), (0.04, 1.35), (0.12, 1.55), (0.16, 1.3), (0.6, 1.45), (0.72, 2.05), (0.84, 2.2), (0.92, 1.9), (1, 1.75)],
        16,
    )
    for y, r in ((-9.25, 1.72), (-8.2, 1.66), (-6.0, 2.24)):
        yr(p, "Detail", y, y + 0.2, r - 0.45, r, 0.05, 32)
    ys(p, "Detail", -9.98, -9.55, [(0, 0.06), (0.5, 0.42), (0.7, 0.25), (1, 0.65)], 12)
    for i in range(8):  # pointed windows around the holder
        a = TAU * (i + 0.5) / 8
        e, t = E2(a)
        at = lambda dx, y, r=1.6: e * r + t * dx + yv(y)
        pipe(
            p,
            "Detail",
            [at(-0.4, -7.9), at(-0.4, -7.1), at(-0.24, -6.65), at(0, -6.35, 1.7), at(0.24, -6.65), at(0.4, -7.1), at(0.4, -7.9)],
            0.065,
            6,
            3,
        )
        spun(p, "Glow", at(0, -7.9, 1.36), at(0, -7.9, 1.5), [(0, 0.001), (1, 0.001)], 4) if False else None
        b_ = p.slab(
            "Secondary", face(at(0, -7.4, 1.38), t, Y, e), [(-0.34, -0.5), (0.34, -0.5), (0.34, 0.3), (0, 0.85), (-0.34, 0.3)], 0.1, 0.03
        )
    # the crown of the holder: pointed silver leaves that cup the foot of the flame
    for i in range(10):
        a = TAU * i / 10
        e, t = E2(a)
        p.bent(
            "Detail" if i % 2 else "Primary",
            [
                e * 1.75 + yv(-5.5),
                e * 2.2 + yv(-4.5),
                e * 1.98 + yv(-3.6),
                e * (2.28 if i % 2 == 0 else 2.0) + yv(-2.8 if i % 2 == 0 else -3.2),
            ],
            [0.82, 0.66, 0.34, 0.04],
            0.2,
            t,
            0.05,
        )
        p.ball("Detail", tuple(e * 2.0 + yv(-5.3)), 0.2, 8)
    # wax of the great candle, run over and frozen
    ys(p, "Ivory", -5.3, -3.9, [(0, 1.66), (0.3, 1.74), (0.6, 1.5), (0.85, 1.3), (1, 0.9)], 24)
    for i in range(14):
        a = TAU * i / 14 + 0.2
        e, t = E2(a)
        L = rr.uniform(0.5, 1.7)
        pipe(
            p,
            "Ivory",
            [e * 1.55 + yv(-4.8), e * 1.66 + yv(-4.8 + L * 0.5), e * (1.6 - 0.2 * L) + yv(-4.6 + L)],
            lambda u: 0.17 - 0.06 * u,
            7,
            4,
        )
        p.ball("Ivory", tuple(e * (1.6 - 0.2 * L) + yv(-4.6 + L)), 0.15, 8)
    # ---- the core: one tall flame of clear ice along the axis, with a light inside
    ice = b.node("ice", (0, -4.3, 0), None, 0)
    flame(ice, "Glow", (0, 0, 0), (0, 1, 0), 10.3, 1.9, 3, 5.5, 30, 26, 0.4, 0.6)
    for k, (a0, y0, L) in enumerate(((0.7, 2.0, 3.6), (3.6, 1.2, 3.0), (5.2, 3.4, 2.9))):
        e, t = E2(a0)
        flame(ice, "Glow", e * 1.05 + yv(y0), e * 0.46 + yv(1), L, 0.55, 2, 4, 10, 10, 0.3, k)
    b.spots["core"] = [0, -0.9, 0]
    # ---- the candle rails: a gothic arcade above and below, and black candles with frozen flames and frozen drips
    b.spots["wicks"] = []
    for s in (1, -1):
        spine = [(-0.25, -8.6, s * 1.45), (-0.25, -6.5, s * 1.98), (-0.25, -1.0, s * 2.02), (-0.25, 1.0, s * 1.92)]
        pipe(p, "Primary", spine, 0.24, 8, 4)
        ys_ = [-7.3, -5.45, -3.6, -1.8, -0.15, 1.2]
        for y0, y1 in zip(ys_, ys_[1:]):  # pointed arches hang from the rail, towards the flame
            m_ = (y0 + y1) / 2
            for x in (0.55, -1.05):
                pipe(p, "Detail", [(x, y0, s * 2.02), (x, y0 + 0.08, s * 1.95), (x, y0 + 0.4, s * 1.76), (x, m_, s * 1.64)], 0.07, 6, 4)
                pipe(p, "Detail", [(x, y1, s * 2.02), (x, y1 - 0.08, s * 1.95), (x, y1 - 0.4, s * 1.76), (x, m_, s * 1.64)], 0.07, 6, 4)
                icicle(p, "Accent", (x, m_, s * 1.66), (0, 0, -s), 0.3, 0.08)
        for x in (0.55, -1.05):
            pipe(p, "Primary", [(x, -7.3, s * 2.02), (x, 1.2, s * 2.02)], 0.14, 8, 1)
        for y in ys_:
            pipe(p, "Primary", [(-1.05, y, s * 2.02), (0.55, y, s * 2.02)], 0.12, 6, 1)
            p.ball("Detail", (0.68, y, s * 2.02), 0.17, 8)
        # the candles: fat black pillars, ivory wax run over their lips
        for k, (y, x, h, r) in enumerate(
            (
                (-6.35, -0.15, 0.9, 0.48),
                (-4.55, 0.2, 1.35, 0.56),
                (-2.7, -0.2, 1.15, 0.5),
                (-0.95, 0.15, 0.8, 0.44),
                (0.55, -0.1, 0.5, 0.36),
            )
        ):
            z0 = 2.14
            zt = z0 + h
            Z_ = lambda z: (x, y, s * z)
            spun(
                p,
                "Detail",
                Z_(z0 - 0.12),
                Z_(z0 + 0.2),
                [(0, r * 0.5), (0.3, r * 0.8), (0.65, r * 1.45), (0.85, r * 1.55), (1, r * 1.1)],
                16,
            )
            spun(p, "Secondary", Z_(z0 + 0.15), Z_(zt), [(0, r), (0.8, r * 0.94), (0.9, r), (1, r * 0.9)], 14)
            p.loop("Ivory", circ(Z_(zt), X, Y, r * 0.84, 16), r * 0.17, 6)
            spun(p, "Ivory", Z_(zt - 0.08), Z_(zt + 0.03), [(0, r * 0.8), (1, r * 0.6)], 14)
            for j in range(5):  # drips frozen on their way down
                a = TAU * j / 5 + k * 1.3
                L = rr.uniform(0.25, h * 0.8)
                px, py = x + math.cos(a) * r, y + math.sin(a) * r
                ch = "Ivory" if j % 2 == 0 else "Accent"
                pipe(p, ch, [(px, py, s * zt), (px, py, s * (zt - L))], lambda u: 0.11 - 0.03 * u, 6, 1)
                p.ball(ch, (px, py, s * (zt - L)), 0.13, 6)
            q_h = min(1.35, 4.02 - zt)
            flame(p, "Glow", Z_(zt - 0.04), (0, -0.1, s), q_h, r * 0.7, 2, 3.5, 10, 9, 0.1, k)
            b.spots["wicks"].append([x, y, s * (zt + q_h * 0.4)])
    # ---- the front: a silver mouth that grips the frozen flame blade
    for y, r0, r1 in ((5.85, 0.55, 1.02), (6.6, 0.4, 0.86)):
        yr(p, "Primary", y, y + 0.45, r0, r1, 0.1, 24)
        yr(p, "Detail", y + 0.17, y + 0.3, r1 - 0.1, r1 + 0.12, 0.03, 24)
    ys(p, "Secondary", 6.9, 7.45, [(0, 0.75), (0.5, 0.55), (1, 0.36)], 16)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        e, t = E2(a)
        p.bent(
            "Detail", [e * 0.9 + yv(6.2), e * 1.5 + yv(7.0), e * 1.15 + yv(7.8), e * 0.55 + yv(8.3)], [0.42, 0.34, 0.2, 0.03], 0.16, t, 0.04
        )
        pipe(p, "Primary", [e * 2.3 + yv(1.0), e * 1.9 + yv(4.2), e * 0.95 + yv(5.9)], lambda u: 0.09 + 0.08 * u, 8, 5)
    bl = b.node("blade", (0, 7.0, 0), None, 0)

    def blade(q, ch, L, W, T, m=24, grow=0.0):
        rings = []
        for j in range(m + 1):
            u = j / m
            w = W * (math.sin(math.pi * (u * 0.82 + 0.13)) ** 1.2) * (1 - u) ** 0.45 * 1.4 + 0.01
            c = 0.34 * math.sin(u * 7.5) * (1 - u * 0.4)
            th = T * (1 - u) ** 0.6 + 0.01
            y = L * u
            rings.append(
                [
                    (0, y, c - w),
                    (th * 0.5, y, c - w * 0.45),
                    (th, y, c),
                    (th * 0.5, y, c + w * 0.45),
                    (0, y, c + w),
                    (-th * 0.5, y, c + w * 0.45),
                    (-th, y, c),
                    (-th * 0.5, y, c - w * 0.45),
                ]
            )
        q.loft(ch, F, rings)

    blade(bl, "Glow", 2.98, 0.95, 0.34)
    for s in (1, -1):
        pts = [(s * (0.34 * (1 - u) ** 0.6 + 0.03), 2.6 * u, 0.34 * math.sin(u * 7.5) * (1 - u * 0.4)) for u in (i / 10 for i in range(11))]
        pipe(bl, "Detail", pts, lambda u: 0.07 - 0.05 * u, 6, 2)
    b.spots["tip"] = [0, 9.95, 0]
    # ---- its own armor floats: four black silver plates shaped like lancet windows, around the front of the flame
    for i, a in enumerate((math.radians(52), math.radians(-52), math.radians(128), math.radians(-128))):
        e, t = E2(a)
        q = b.node(f"plate{i}", tuple(e * 3.1 + yv(4.4)), None, 0)
        O = e * 3.1 + yv(4.4)
        P_ = lambda y, r, w=0.0: e * r + yv(y * 0.9 + 2.6) + t * w - O
        ys_ = [-3.0, -2.2, -0.6, 1.0, 2.6, 3.8, 4.5]
        R = [3.0, 3.22, 3.42, 3.42, 3.15, 2.6, 2.1]
        W = [0.12, 1.55, 1.7, 1.6, 1.25, 0.75, 0.06]
        R = [r * 1.07 for r in R]
        ys0 = [y + 0 for y in ys_]
        pts = [P_(y - 0.0, r) for y, r in zip(ys0, R)]
        q.bent("Primary", pts, W, 0.3, t, 0.08)
        q.bent("Secondary", [P_(y, r + 0.17) for y, r in zip(ys0[1:6], R[1:6])], [w * 0.62 for w in W[1:6]], 0.12, t, 0.03)
        for sd in (1, -1):
            edge = [P_(y, r + 0.14, sd * w * 0.5) for y, r, w in zip(ys0, R, W)]
            pipe(q, "Detail", edge, 0.085, 6, 5)
            pipe(q, "Primary", [P_(y, r + 0.29, sd * w * 0.27) for y, r, w in zip(ys0[1:6], R[1:6], W[1:6])], 0.045, 5, 5)
            for y, r, w in zip(ys0[1:6], R[1:6], W[1:6]):
                q.ball("Detail", tuple(P_(y, r + 0.2, sd * w * 0.5)), 0.12, 6)
        # engraving: a spine and three pointed arches in silver
        pipe(q, "Detail", [P_(y, r + 0.3) for y, r in zip(ys0[1:6], R[1:6])], 0.055, 5, 5)
        for y, r, w in ((-1.6, 3.2, 0.52), (0.1, 3.33, 0.5), (1.8, 3.2, 0.4)):
            pipe(
                q,
                "Detail",
                [
                    P_(y, r + 0.3, -w),
                    P_(y + 0.55, r + 0.31, -w * 0.75),
                    P_(y + 1.0, r + 0.3, 0),
                    P_(y + 0.55, r + 0.31, w * 0.75),
                    P_(y, r + 0.3, w),
                ],
                0.05,
                5,
                4,
            )
        q.ball("Detail", tuple(P_(-0.2, 3.52)), 0.34, 12)
        spun(q, "Accent", P_(-0.2, 3.72), P_(-0.2, 3.95), [(0, 0.2), (0.5, 0.16), (1, 0.03)], 8)
        pipe(q, "Accent", [P_(y, r - 0.2) for y, r in zip(ys0[1:6], R[1:6])], lambda u: 0.05 + 0.13 * math.sin(u * math.pi), 6, 5)
        for y, r, w, sd in ((-1.8, 3.1, 1.55, 1), (0.2, 3.2, 1.65, -1), (1.8, 3.1, 1.45, 1)):
            icicle(q, "Accent", P_(y, r, sd * w * 0.5), t * sd + yv(0.5) * 0.6, 0.7, 0.13)
    # ---- ice needles that hang still in the air
    nd = b.node("needles", (0, 0, 0), None, 0)
    b.spots["needles"] = []
    for i in range(40):
        a = rr.uniform(-1.9, 1.9) if i % 3 else rr.uniform(0, TAU)
        e, t = E2(a)
        r = rr.uniform(3.5, 4.0)
        y = rr.uniform(-6, 9.3)
        r = max(r, 2.6) if y < 6 else rr.uniform(1.8, 3.2)
        c = e * r + yv(y)
        if c.x < -2.8:
            c.x = -2.8
        d = V_((rr.uniform(-0.25, 0.25), 1, rr.uniform(-0.25, 0.25))).normalized()
        L = rr.uniform(1.0, 2.4)
        spun(nd, "Accent", c - d * L * 0.5, c + d * L * 0.5, [(0, 0.004), (0.25, 0.085), (0.45, 0.06), (1, 0.004)], 6)
        b.spots["needles"].append(list(c + d * L * 0.5))
    b.shine = dict(
        Primary=(0.7, 0.34), Secondary=(0.35, 0.24), Detail=(0.95, 0.28), Accent=(0.25, 0.08), Hardware=(0.8, 0.4), Ivory=(0.02, 0.45)
    )
    return b
