"""Colossus seeker, "Long Shadow". A zoetrope of ice: a drum with a cold lamp inside and running wolves cut into its wall, grown into the middle of a slim gun. Frozen rings on the barrel, ice needles in a revolver ring. Mech at -x, muzzle +y"""

from kit.specials import *  # noqa: F403

GRADE = "Colossus"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(Primary="#27364c", Secondary="#8cc4f4", Accent="#c6d2de", Hardware="#0c1119", Detail="#5c7290", Ivory="#eef6ff")
MESHES = meshes({"Hardware.HaloA": [("drum", None)], "Secondary.HaloB": [("rev", None)]})
GLOW = "#6490d8"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def ice(point, _facing):
    """The lit wall of the drum: brightest around the lamp in its middle, deep blue above and below, with ferns of frost."""
    if math.hypot(point.x - 0.72, point.y + 1.3) > 2.6 or abs(point.z) > 1.8:
        return 1.0
    lamp = math.exp(-point.z * point.z * 0.8)
    fern = max(0, noise.noise(point * 1.9))
    much = min(1, 0.3 + 0.62 * lamp + 0.5 * fern)
    return (much * much, 0.25 + 0.75 * much, 0.6 + 0.4 * much)


SHADES = {"Glow": ice}


def build():

    b = Remake("ColossusSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    V3 = Vector
    rr = random.Random(8)
    D = math.radians
    Zv = V3((0, 0, 1))
    Xv = V3((1, 0, 0))
    Yv = V3((0, 1, 0))

    def rbox(q, ch, x0, x1, y0, y1, z0, z1, c=0.14):
        q.slab(ch, frame((x0, y0, z0), Y, Z), box(0, 0, y1 - y0, z1 - z0, c), x1 - x0, min(0.08, (x1 - x0) * 0.3))

    def riv(
        at,
        n,
        r=0.09,
        q=p,
    ):
        q.rivet(along(V3(at), V3(at) + V3(n)), 0, 0, 0, r, True)

    def ringx(q, ch, c, R, r, axis=X, n=18, sides=6):
        a = V3(axis).normalized()
        u = a.orthogonal().normalized()
        v = a.cross(u)
        q.loop(ch, [V3(c) + (u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)) * R for i in range(n)], r, sides)

    def crystal(q, a, c, r, ch="Secondary", n=6):
        """A six sided ice crystal with a slanted point, facets left hard."""
        a, c = V3(a), V3(c)
        spun(q, ch, a, c, [(0, r * 0.75), (0.08, r), (0.66, r * 0.82), (0.72, r * 0.9), (1, 0.015)], n)

    def cluster(q, at, d, size, seed, n=6, ch="Secondary"):
        r = random.Random(seed)
        at, d = V3(at), V3(d).normalized()
        crystal(q, at - d * 0.25, at + d * size, size * 0.2, ch)
        for i in range(n):
            o = V3((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1)))
            o = (o - d * o.dot(d)).normalized()
            e = (d * r.uniform(0.5, 1.2) + o).normalized()
            crystal(
                q,
                at + o * size * 0.12 - d * 0.1,
                at + o * size * 0.12 + e * size * r.uniform(0.4, 0.75),
                size * r.uniform(0.08, 0.15),
                "Ivory" if i % 3 == 2 else ch,
            )

    def icicle(q, at, L, r, lean=(0, 0, 0), ch="Secondary"):
        at = V3(at)
        e = at + V3((0, 0, -L)) + V3(lean)
        spun(
            q,
            ch,
            at + Zv * 0.1,
            e,
            [(0, r * 1.25), (0.12, r), (0.3, r * 0.78), (0.38, r * 0.86), (0.62, r * 0.46), (0.7, r * 0.5), (1, 0.012)],
            7,
        )

    # ---- the drum of the zoetrope: it stands upright in the middle of the gun
    CX, CY, R = 0.72, -1.3, 2.55
    C = V3((CX, CY, 0))

    def cyl(a, z, r=R):
        return V3((CX + math.cos(a) * r, CY + math.sin(a) * r, z))

    def zring(q, ch, z, r, t, n=64, sides=8):
        q.loop(ch, [cyl(TAU * i / n, z, r) for i in range(n)], t, sides)

    # the lit wall of ice behind the cut-outs, and the lamp's chimney inside it
    p.loft(
        "Glow", F, [[tuple(cyl(TAU * i / 72, z, R - 0.12)) for i in range(72)] for z in [-1.62 + 3.28 * k / 10 for k in range(11)]], True
    )
    d = b.node("drum", (CX, CY, 0), None, 0.02)

    def loc(a, z, r):
        return (math.cos(a) * r, math.sin(a) * r, z)

    def strip(q, pts, widths, a0, r0=R - 0.06, r1=R + 0.09, ch="Hardware"):
        """A flat shape wrapped on the drum: a path in (along the wall, height) with half widths."""
        P, W = [], []
        for i in range(len(pts) - 1):
            for k in range(4):
                t = k / 4
                P.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t))
                W.append(widths[i] + (widths[i + 1] - widths[i]) * t)
        P.append(pts[-1])
        W.append(widths[-1])
        rings = []
        for i, (u, v) in enumerate(P):
            du = P[min(i + 1, len(P) - 1)][0] - P[max(i - 1, 0)][0]
            dv = P[min(i + 1, len(P) - 1)][1] - P[max(i - 1, 0)][1]
            L = math.hypot(du, dv) or 1
            nu, nv = -dv / L * W[i], du / L * W[i]
            a_, c_ = (u + nu, v + nv), (u - nu, v - nv)
            rings.append(
                [
                    loc(a0 + a_[0] / R, a_[1], r0),
                    loc(a0 + a_[0] / R, a_[1], r1),
                    loc(a0 + c_[0] / R, c_[1], r1),
                    loc(a0 + c_[0] / R, c_[1], r0),
                ]
            )
        q.loft(ch, F, rings)

    def wolf(q, a0, ph):
        """A running wolf, cut out of the drum's wall. ph is where it is in its stride."""
        s = math.sin(TAU * ph)
        c = math.cos(TAU * ph)
        bob = 0.13 * math.sin(TAU * ph + 1.2)
        tilt = 0.09 * c
        y = lambda u, v: (u, v + bob + u * tilt - 0.05)
        strip(q, [y(-0.72, 0.06), y(-0.45, 0.08), y(-0.1, 0.0), y(0.25, 0.02), y(0.55, 0.12)], [0.17, 0.29, 0.22, 0.38, 0.27], a0)  # trunk
        strip(q, [y(0.45, 0.18), y(0.74, 0.36), y(0.92, 0.42)], [0.26, 0.2, 0.19], a0)  # neck
        strip(q, [y(0.88, 0.45), y(1.08, 0.4), y(1.33, 0.27 - 0.03 * s)], [0.2, 0.14, 0.045], a0)  # head and muzzle
        strip(q, [y(0.93, 0.3), y(1.2, 0.13 - 0.05 * s)], [0.07, 0.02], a0)  # open jaw
        for du in (0.0, 0.17):
            strip(q, [y(0.8 + du, 0.52), y(0.74 + du, 0.84)], [0.085, 0.01], a0)  # ears
        strip(q, [y(-0.7, 0.12), y(-1.02, 0.2 + 0.14 * s), y(-1.38, 0.16 + 0.3 * s)], [0.12, 0.17, 0.025], a0)  # tail
        for k, off in enumerate((0, 0.11)):  # legs: forelegs reach while hind legs push
            f = math.sin(TAU * (ph + off))
            h = math.sin(TAU * (ph + off) + 0.5)
            fa = 0.95 * f + 0.1
            ha = -0.95 * h - 0.15
            lift = max(0, math.cos(TAU * (ph + off)))
            hip = y(0.45 - 0.08 * k, -0.1)
            knee = (hip[0] + math.sin(fa) * 0.48, hip[1] - math.cos(fa) * 0.48)
            fb = fa - 1.25 * lift
            paw = (knee[0] + math.sin(fb) * 0.46, knee[1] - math.cos(fb) * 0.46)
            strip(q, [hip, knee, paw, (paw[0] + 0.16, paw[1] - 0.02)], [0.17, 0.085, 0.065, 0.045], a0)
            hip = y(-0.55 + 0.08 * k, -0.02)
            knee = (hip[0] + math.sin(ha + 0.55) * 0.46, hip[1] - math.cos(ha + 0.55) * 0.46)
            hb = ha - 0.45 - 0.5 * max(0, -math.cos(TAU * (ph + off) + 0.5))
            hock = (knee[0] + math.sin(hb) * 0.4, knee[1] - math.cos(hb) * 0.4)
            paw = (hock[0] + math.sin(hb + 0.9) * 0.26, hock[1] - math.cos(hb + 0.9) * 0.26)
            strip(q, [hip, knee, hock, paw], [0.24, 0.11, 0.07, 0.045], a0)

    for i in range(6):
        wolf(d, TAU * i / 6 + 0.25, i / 6)
    # the frame of the drum turns with the wolves: rims, the slitted band above, the ground line below, thin posts
    for z, t, ch in ((-1.66, 0.17, "Accent"), (-1.08, 0.045, "Hardware"), (1.02, 0.06, "Hardware"), (1.7, 0.17, "Accent")):
        d.loop(ch, [loc(TAU * i / 72, z, R + 0.06) for i in range(72)], t, 8)
    for i in range(24):
        a = TAU * i / 24
        d.loft(
            "Primary",
            F,
            [
                [loc(a + k, z, r) for r, z in ((R - 0.06, 1.06), (R + 0.1, 1.06), (R + 0.1, 1.64), (R - 0.06, 1.64))]
                for k in (-0.085, 0.085)
            ][:0]
            or [
                [loc(a + k, z, r) for r, z in ((R - 0.06, 1.06), (R + 0.1, 1.06), (R + 0.1, 1.64), (R - 0.06, 1.64))]
                for k in (-0.085, 0.0, 0.085)
            ],
        )
        for z in (-1.36,):
            d.loft(
                "Primary",
                F,
                [
                    [loc(a + k, q_, r) for r, q_ in ((R - 0.06, -1.6), (R + 0.06, -1.6), (R + 0.06, -1.1), (R - 0.06, -1.1))]
                    for k in (-0.03, 0.03)
                ],
            )
            d.loft(
                "Accent",
                F,
                [
                    [
                        loc(a + 0.13 + k, q_, r)
                        for r, q_ in ((R - 0.04, z - 0.1), (R + 0.12, z - 0.1), (R + 0.12, z + 0.1), (R - 0.04, z + 0.1))
                    ]
                    for k in (-0.035, 0.035)
                ],
            )
    for i in range(36):
        a = TAU * i / 36
        e = V3((math.cos(a), math.sin(a), 0))
        spun(
            d,
            "Ivory",
            e * (R + 0.16) + Zv * (1.7 if i % 2 else -1.66),
            e * (R + 0.3) + Zv * (1.7 if i % 2 else -1.66),
            [(0, 0.1), (1, 0.03)],
            6,
        )
    # ---- the drum's caps in dark steel, with frosted spokes, held top and bottom
    for s in (1, -1):
        spun(p, "Primary", (CX, CY, s * 1.84), (CX, CY, s * 2.2), [(0, R + 0.05), (0.4, R + 0.12), (1, R - 0.45)], 48)
        spun(p, "Hardware", (CX, CY, s * 2.18), (CX, CY, s * 2.36), [(0, R - 0.5), (1, R - 0.7)], 48)
        zring(p, "Accent", s * 2.24, R - 0.42, 0.09, 56, 6)
        for i in range(8):
            a = TAU * i / 8 + 0.2
            p.bent(
                "Detail",
                [cyl(a, s * 2.45, 0.4), cyl(a, s * 2.45, 1.1), cyl(a, s * 2.38, R - 0.55)],
                [0.3, 0.24, 0.46],
                0.16,
                tuple(V3((-math.sin(a), math.cos(a), 0))),
                0.04,
            )
            p.bolt(frame(cyl(a, s * 2.42, R - 0.7), X, Y) if s > 0 else frame(cyl(a, -2.42, R - 0.7), Y, X), 0, 0, 0, 0.14, "Accent")
        spun(
            p, "Accent", (CX, CY, s * 2.3), (CX, CY, s * 2.95), [(0, 0.72), (0.3, 0.72), (0.4, 0.5), (0.75, 0.46), (0.8, 0.6), (1, 0.4)], 16
        )
        for i in range(18):
            a = TAU * i / 18 + s * 0.1
            L = rr.uniform(0.35, 1.0)
            if s < 0:
                icicle(p, cyl(a, -2.02, R - 0.12), min(L * 1.3, 1.7), rr.uniform(0.11, 0.2))
            elif i % 2 == 0:
                crystal(
                    p,
                    cyl(a, 2.05, R - 0.35),
                    cyl(a, 2.2 + L * 0.85, R - 0.05 + L * 0.12),
                    rr.uniform(0.13, 0.22),
                    "Ivory" if i % 6 == 0 else "Secondary",
                )
        # the yoke arm from the spine over the cap to the axle
        p.bent(
            "Primary",
            [(-2.05, CY - 0.9, s * 1.6), (-2.0, CY - 0.5, s * 2.75), (-0.9, CY - 0.15, s * 3.08), (CX, CY, s * 2.98)],
            [1.3, 1.15, 0.9, 0.75],
            0.34,
            (0, 1, 0),
            0.09,
        )
        pipe(
            p,
            "Accent",
            [(-2.22, CY - 0.9, s * 1.6), (-2.18, CY - 0.5, s * 2.9), (-0.95, CY - 0.15, s * 3.3), (CX, CY, s * 3.2)],
            0.12,
            7,
            4,
        )
        spun(p, "Accent", (CX, CY, s * 3.0), (CX, CY, s * 3.4), [(0, 0.45), (0.5, 0.4), (1, 0.18)], 12)
    # big ice grown over the caps, mostly on the inner side so the wolves stay in the open
    cluster(p, (-0.9, CY + 1.6, 2.2), (-0.5, 0.5, 0.8), 1.7, 1)
    cluster(p, (-1.1, CY - 1.6, 2.2), (-0.45, -0.5, 0.75), 1.5, 2)
    cluster(p, (1.5, CY - 1.0, 2.4), (0.35, -0.6, 0.6), 1.25, 3, 5)
    cluster(p, (-1.0, CY + 1.5, -2.2), (-0.5, 0.45, -0.75), 1.6, 4)
    cluster(p, (1.3, CY + 1.2, -2.35), (0.3, 0.7, -0.5), 1.3, 5, 5)
    # ---- the spine and breech behind, in dark steel under clear slabs of ice
    rbox(p, "Primary", -2.3, -1.85, -7.6, 1.6, -1.7, 1.7, 0.5)
    for y in (-6.6, -4.9, -0.4, 0.9):
        for z in (-1.2, 1.2):
            p.bolt(frame((-2.3, y, z), (0, -1, 0), Z), 0, 0, 0, 0.18, "Accent")
    spun(p, "Primary", (0, -8.9, 0), (0, -4.0, 0), [(0, 0.8), (0.05, 1.25), (0.2, 1.3), (0.24, 1.1), (0.85, 1.1), (0.9, 1.35), (1, 1.2)], 8)
    for y in (-8.2, -6.4, -4.7):
        hoop(p, "Accent", y, y + 0.34, 0.9, 1.48, 0.09, 8)
    for y in (-7.3, -5.5):
        for i in range(8):
            a = TAU * i / 8 + TAU / 16
            riv((math.cos(a) * 1.08, y, math.sin(a) * 1.08), (math.cos(a), 0, math.sin(a)), 0.12)
    spun(p, "Accent", (0, -8.9, 0), (0, -9.55, 0), [(0, 0.75), (0.5, 0.55), (1, 0.3)], 14)
    ringx(p, "Detail", (0, -9.4, 0), 0.42, 0.13, Z, 16, 6)

    def slab_ice(y0, y1, a, w, r=1.2, th=0.42):
        n = V3((math.cos(a), 0, math.sin(a)))
        f = face(V3((0, (y0 + y1) / 2, 0)) + n * r, Y, (-n.z, 0, n.x), n)
        h = (y1 - y0) / 2
        p.slab(
            "Secondary",
            f,
            [
                (-h, -w * 0.5),
                (-h * 0.55, -w),
                (h * 0.5, -w * 0.8),
                (h, -w * 0.2),
                (h * 0.7, w * 0.85),
                (-h * 0.2, w * 0.65),
                (-h * 0.85, w),
            ],
            th,
            0.16,
        )
        p.slab(
            "Ivory",
            f @ Matrix.Translation((0, 0, th - 0.02)),
            [(-h * 0.7, -w * 0.2), (-h * 0.1, -w * 0.42), (h * 0.35, -w * 0.1), (-h * 0.2, w * 0.06)],
            0.07,
            0.02,
        )

    slab_ice(-7.9, -5.2, D(12), 0.62)
    slab_ice(-6.2, -3.7, D(78), 0.7)
    slab_ice(-7.6, -4.9, D(-70), 0.66)
    slab_ice(-6.0, -3.6, D(-12), 0.5, 1.18, 0.34)
    slab_ice(-8.4, -6.0, D(135), 0.7)
    for i, (y, a, sz) in enumerate(
        ((-7.6, D(95), 1.6), (-5.2, D(60), 1.25), (-8.0, D(35), 1.0), (-4.6, D(125), 1.2), (-6.8, D(-95), 1.0), (-5.0, D(-50), 0.95))
    ):
        n = V3((math.cos(a), 0, math.sin(a)))
        cluster(p, V3((0, y, 0)) + n * 1.15, n + V3((0, -0.55, 0)), sz, 20 + i, 5)
    for y in (-8.3, -7.3, -6.5, -5.6, -4.7):
        icicle(p, (0.25 * (rr.random() - 0.5), y, -1.2), rr.uniform(0.8, 1.9), rr.uniform(0.14, 0.24), (0, -0.15, 0))
    # the darts' feed: a silver pipe over and under, bringing cold from the breech to the front
    for s in (1, -1):
        pipe(
            p,
            "Detail",
            [
                (-0.7, -8.2, s * 1.1),
                (-1.7, -6.5, s * 2.0),
                (-2.45, -3.0, s * 1.9),
                (-2.45, 0.5, s * 1.85),
                (-1.5, 2.3, s * 1.5),
                (-0.5, 2.5, s * 0.8),
            ],
            0.2,
            9,
            5,
        )
        for y in (-3.6, -1.6, 0.4):
            spun(p, "Accent", (-2.45, y - 0.2, s * 1.9), (-2.45, y + 0.2, s * 1.9), [(0, 0.3), (0.5, 0.34), (1, 0.3)], 10)
        pipe(p, "Ivory", [(-1.9, -7.0, s * 0.5), (-2.5, -5.0, s * 0.9), (-2.55, -1.0, s * 0.7), (-2.3, 1.4, s * 0.5)], 0.13, 7, 4)
    lug(p, (-3.6, -2.6, 0), (-2.3, -2.6, 0), 1.45)
    # ---- the front: the throat behind the revolver, the slim barrel with its frozen rings
    spun(p, "Primary", (0, 1.2, 0), (0, 2.3, 0), [(0, 1.3), (0.5, 1.5), (1, 1.2)], 24)
    hoop(p, "Accent", 1.9, 2.3, 0.8, 1.62, 0.1, 32)
    spun(p, "Hardware", (0, 2.2, 0), (0, 9.2, 0), [(0, 0.55), (0.5, 0.48), (1, 0.36)], 16)
    for i in range(6):
        a = TAU * i / 6
        pipe(p, "Accent", [(math.cos(a) * 0.52, 4.8, math.sin(a) * 0.52), (math.cos(a) * 0.4, 8.9, math.sin(a) * 0.4)], 0.08, 5, 1)
    for y, r, k in ((5.45, 1.25, 0), (7.0, 1.08, 1), (8.45, 0.9, 2)):
        hoop(p, "Primary", y - 0.2, y + 0.2, 0.42, r - 0.1, 0.07, 24)
        ringx(p, "Secondary", (0, y, 0), r, 0.17, Y, 8, 6)
        ringx(p, "Ivory", (0, y + 0.14, 0), r - 0.14, 0.055, Y, 24, 4)
        p.turned("Glow", (0, y + 0.2, 0), (0, y + 0.27, 0), [(0, r - 0.42), (1, r - 0.46)], 24)
        for i in range(7):
            a = TAU * (i + 0.3 * k) / 7
            n = V3((math.cos(a), 0, math.sin(a)))
            if n.z < -0.3:
                icicle(p, V3((0, y, 0)) + n * r, 0.45 + 0.9 * rr.random() * (1 - 0.2 * k), 0.12)
            else:
                crystal(p, V3((0, y, 0)) + n * (r - 0.05), V3((0, y - 0.35, 0)) + n * (r + 0.35 + 0.4 * rr.random()), 0.12, "Secondary")
    spun(p, "Accent", (0, 8.95, 0), (0, 9.6, 0), [(0, 0.4), (0.15, 0.6), (0.6, 0.5), (0.65, 0.66), (0.85, 0.66), (1, 0.44)], 16)
    tube(p, "Hardware", [(9.55, 0.2), (9.55, 0.42), (9.65, 0.42), (9.65, 0.2)], 16)
    for i in range(6):
        a = TAU * i / 6 + 0.5
        n = V3((math.cos(a), 0, math.sin(a)))
        crystal(p, V3((0, 9.2, 0)) + n * 0.5, V3((0, 9.95, 0)) + n * 0.95, 0.11, "Ivory")
    # ---- the revolver ring: six ice needles in their chambers
    rv = b.node("rev", (0, 3.1, 0), None, 0.02)
    for y in (-0.55, 0.75):
        rv.loop("Accent", [V3((math.cos(TAU * i / 36) * 1.62, y, math.sin(TAU * i / 36) * 1.62)) for i in range(36)], 0.11, 6)
        for i in range(6):
            a = TAU * i / 6
            e = V3((math.cos(a), 0, math.sin(a)))
            o = e * 1.3 + V3((0, y, 0))
            ringx(rv, "Accent", o, 0.36, 0.11, Y, 14, 6)
            rv.bent(
                "Primary",
                [
                    V3((0, y, 0)) + V3((math.cos(a + 0.52), 0, math.sin(a + 0.52))) * 0.5,
                    V3((0, y, 0)) + V3((math.cos(a + 0.52), 0, math.sin(a + 0.52))) * 1.6,
                ],
                [0.3, 0.24],
                0.18,
                (0, 1, 0),
                0.04,
            )
    for i in range(6):
        a = TAU * i / 6
        o = V3((math.cos(a) * 1.3, 0, math.sin(a) * 1.3))
        spun(
            rv,
            "Secondary",
            o + Yv * -0.85,
            o + Yv * 2.15,
            [(0, 0.07), (0.05, 0.33), (0.58, 0.31), (0.62, 0.37), (0.68, 0.26), (1, 0.008)],
            6,
        )
        spun(rv, "Ivory", o + Yv * -1.05, o + Yv * -0.75, [(0, 0.12), (0.5, 0.2), (1, 0.16)], 6)
        for k in range(3):
            t = TAU * k / 3 + a
            f = V3((math.cos(t), 0, math.sin(t)))
            rv.slab("Ivory", frame(o + Yv * -0.7, Y, f), [(0, 0.2), (0.45, 0.2), (0.1, 0.5), (-0.25, 0.5)], 0.05, 0.01)
    # a searching eye on the front, above the muzzle
    pipe(p, "Primary", [(0, 7.9, 0.4), (0, 8.5, 1.25), (0, 9.0, 1.3)], 0.17, 7, 4)
    spun(p, "Hardware", (0, 8.75, 1.3), (0, 9.4, 1.3), [(0, 0.28), (0.3, 0.45), (1, 0.42)], 14)
    ringx(p, "Accent", (0, 9.4, 1.3), 0.4, 0.09, Y, 16, 6)
    p.ball("Glow", (0, 9.36, 1.3), 0.3, 14)
    b.spots["drum"] = [CX, CY, 0, R]
    b.round = (0, 1)
    b.shine = dict(
        Primary=(0.6, 0.36), Secondary=(0.15, 0.12), Accent=(0.9, 0.24), Hardware=(0.3, 0.5), Detail=(0.85, 0.3), Ivory=(0, 0.45)
    )
    return b
