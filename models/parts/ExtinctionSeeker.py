"""Extinction seeker, "Carrion Swarm". A barrel like a raven's bill, a rib frame that holds a flock of dark darts lit from inside, and black feather armor that floats around it. The mech is at -x, the muzzle at +y"""

from kit.specials import *  # noqa: F403
from mathutils import noise

GRADE = "Extinction"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(Primary="#23252f", Secondary="#4d5866", Accent="#17804a", Hardware="#101116", Detail="#cfcab4", Foam="#5cf0a0")
# The two halves of the feather armor breathe apart and together. Their light is painted, because the glow can't move with them.
MESHES = meshes({"Primary.HaloA": [("plumeA", None)], "Primary.HaloB": [("plumeB", None)]})
GLOW = "#528f66"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def ghost(point, _facing):
    """The heart of the flock: slow patches of light and dark, so that it isn't a flat sticker. Other glow stays even."""
    if (point.x - 0.2) ** 2 + point.z**2 > 0.4 or not -7.4 < point.y < -1.8:
        return 1.0
    patch = 0.5 + 0.8 * noise.noise(point * 1.8)
    hot = min(1, max(0, (patch - 0.3) / 0.35))
    return (0.45 + 0.55 * hot, 0.6 + 0.4 * hot, 0.5 + 0.5 * hot)


SHADES = {"Glow": ghost}


def build():

    b = Remake("ExtinctionSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    V3 = Vector
    CX = 0.2
    rr = random.Random(9)

    def radial(a):
        return V3((math.cos(a), 0, math.sin(a)))

    def tang(a):
        return V3((-math.sin(a), 0, math.cos(a)))

    def cyl(a, y, r):
        return V3((CX, y, 0)) + radial(a) * r

    def lerp(tab, y):
        if y <= tab[0][0]:
            return tab[0][1]
        for (y0, v0), (y1, v1) in zip(tab, tab[1:]):
            if y <= y1:
                return v0 + (v1 - v0) * (y - y0) / (y1 - y0)
        return tab[-1][1]

    # ---- the bill: an upper blade with a ridge and a hooked tip, a shorter lower one, and a gap between them for the darts
    UT = [(1.0, 1.85), (3.0, 1.98), (5.0, 1.95), (7.0, 1.76), (8.6, 1.44), (9.5, 1.04), (10.0, 0.24)]
    UB = [(1.0, 0.62), (4.0, 0.9), (7.0, 1.02), (8.6, 0.9), (9.3, 0.72), (9.6, 0.52), (10.0, 0.16)]
    UW = [(1.0, 1.15), (3.0, 1.0), (5.0, 0.8), (7.0, 0.56), (8.6, 0.34), (9.5, 0.18), (10.0, 0.03)]
    LT = [(1.0, -0.66), (4.0, -0.96), (6.0, -1.08), (7.6, -1.02)]
    LB = [(1.0, -1.5), (3.0, -1.72), (5.0, -1.66), (6.4, -1.46), (7.6, -1.1)]
    LW = [(1.0, 0.95), (3.5, 0.78), (5.5, 0.52), (7.0, 0.24), (7.6, 0.04)]

    def mandible(top, bot, wid, y1, sign):
        ys = [1.0 + (y1 - 1.0) * i / 30 for i in range(31)]

        def ring(y):
            t, bm, w = lerp(top, y), lerp(bot, y), lerp(wid, y)
            edge, ridge = (bm, t) if sign > 0 else (t, bm)
            h = ridge - edge
            return [
                (CX + x * w, y, edge + h * z)
                for x, z in (
                    (-1, 0),
                    (-0.93, 0.3),
                    (-0.66, 0.62),
                    (-0.28, 0.9),
                    (0, 1),
                    (0.28, 0.9),
                    (0.66, 0.62),
                    (0.93, 0.3),
                    (1, 0),
                    (0.55, 0.2),
                    (0, 0.06),
                    (-0.55, 0.2),
                )
            ]

        rings = [ring(y) for y in ys]
        if sign < 0:
            rings = [r[::-1] for r in rings]
        p.loft("Primary", F, rings)
        pipe(
            p,
            "Detail",
            [(CX, y, lerp(top, y) + 0.03) if sign > 0 else (CX, y, lerp(bot, y) - 0.03) for y in ys],
            lambda t: 0.15 - 0.11 * t,
            6,
            1,
        )
        for s in (1, -1):
            pipe(
                p,
                "Detail",
                [(CX + s * lerp(wid, y), y, lerp(bot, y) if sign > 0 else lerp(top, y)) for y in ys],
                lambda t: 0.11 - 0.07 * t,
                6,
                1,
            )
            pipe(
                p,
                "Secondary",
                [
                    (CX + s * lerp(wid, y) * 0.9, y, lerp(bot, y) + (lerp(top, y) - lerp(bot, y)) * (0.42 if sign > 0 else 0.58))
                    for y in ys[:24]
                ],
                lambda t: 0.085 - 0.05 * t,
                5,
                1,
            )
            pipe(
                p,
                "Glow",
                [(CX + s * lerp(wid, y) * 0.74, y, lerp(bot, y) + 0.12 if sign > 0 else lerp(top, y) - 0.12) for y in ys[1:26]],
                lambda t: 0.07 - 0.04 * t,
                5,
                1,
            )
        for y in (2.3, 4.4, 6.4) if sign > 0 else (2.3, 4.4):
            r = ring(y)
            pts = [V3(q) for q in (r[::-1] if sign < 0 else r)][:9]
            c = V3((CX, y, (lerp(top, y) + lerp(bot, y)) / 2))
            pts = [c + (q - c) * 1.07 for q in pts]
            p.bent("Secondary", pts, [0.34] * len(pts), 0.1, Y, 0.02)
            for q in (pts[1], pts[4], pts[7]):
                p.ball("Detail", tuple(q + (q - c).normalized() * 0.06), 0.1, 8)

    mandible(UT, UB, UW, 10.0, 1)
    mandible(LT, LB, LW, 7.6, -1)
    # the bore in the open bill: a dark tube with banded rings and a mouth, and the point of a dart looking out of it
    AXB = Matrix.Translation((CX, 0, 0))
    tube(p, "Hardware", [(0.9, 0.26), (0.9, 0.56), (6.3, 0.5), (6.3, 0.3)], 24, AXB)
    for k in range(8):
        y = 1.4 + k * 0.62
        tube(p, "Secondary", [(y, 0.5), (y, 0.66 - k * 0.005), (y + 0.22, 0.66 - k * 0.005), (y + 0.22, 0.5)], 24, AXB)
    tube(p, "Detail", [(6.1, 0.34), (6.1, 0.7), (6.3, 0.82), (6.75, 0.74), (6.85, 0.56), (6.55, 0.5), (6.55, 0.34)], 28, AXB)
    boltring(p, (CX, 6.34, 0), Z, X, 0.72, 8, 0.07)
    spun(p, "Hardware", (CX, 6.3, 0), (CX, 6.5, 0), [(0, 0.48), (1, 0.48)], 24)
    spun(p, "Glow", (CX, 6.5, 0), (CX, 6.56, 0), [(0, 0.34), (1, 0.32)], 24)
    spun(p, "Hardware", (CX, 6.54, 0), (CX, 6.6, 0), [(0, 0.24), (1, 0.22)], 24)
    spun(p, "Detail", (CX, 6.5, 0), (CX, 8.7, 0), [(0, 0.15), (0.45, 0.15), (0.5, 0.34), (0.7, 0.2), (1, 0.01)], 4)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        p.horn("Accent", [cyl(a, 6.5, 0.72), cyl(a, 7.3, 0.86), cyl(a, 7.9, 0.5)], [0.13, 0.1, 0.01], 5)
    # silver bristles over the root of the bill, as a raven has
    for s in (-1, 1):
        for k in range(5):
            a = math.pi / 2 - s * (0.12 + k * 0.27)
            o = cyl(a, 0.75, 1.45)
            p.horn(
                "Detail",
                [o, cyl(a - s * 0.06, 1.9, 1.62 - k * 0.09), cyl(a - s * 0.12, 3.2 - k * 0.2, 1.42 - k * 0.12)],
                [0.1, 0.07, 0.01],
                5,
            )
    # ---- the collar that holds the bill: stepped rings, bolts, two small scythe clamps
    ax = Matrix.Translation((CX, 0, 0))
    tube(p, "Secondary", [(-0.9, 0.5), (-0.9, 1.55), (-0.65, 1.78), (-0.25, 1.78), (-0.1, 1.6), (-0.1, 0.5)], 32, ax)
    tube(p, "Hardware", [(-0.15, 0.5), (-0.15, 1.42), (0.75, 1.42), (0.75, 0.5)], 24, ax)
    tube(p, "Detail", [(0.65, 0.9), (0.65, 1.6), (0.85, 1.7), (1.15, 1.6), (1.15, 0.9)], 32, ax)
    boltring(p, (CX, -0.95, 0), X, Z, 1.25, 12, 0.13)
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        p.slab("Accent", face(cyl(a, 0.28, 1.4), Y, tang(a), radial(a)), box(-0.34, -0.18, 0.34, 0.18, 0.1), 0.14, 0.04)
    for s in (-1,):
        a = s * math.pi / 2
        p.horn(
            "Detail",
            [cyl(a, -0.5, 1.7), cyl(a, -0.1, 2.6), cyl(a, 1.3, 2.85), cyl(a, 2.6, 2.45)],
            [0.3, 0.26, 0.14, 0.01],
            6,
            0.35,
            (0, 1, 0),
        )
        spun(
            p, "Hardware", cyl(a, -0.5, 1.6) - X_(0.45), cyl(a, -0.5, 1.6) + X_(0.45), [(0, 0.26), (0.2, 0.36), (0.8, 0.36), (1, 0.26)], 12
        )
    # ---- the rib frame: a spine on the mech's side, ribs that reach round and stay open to the outside, rails along their ends
    SA = math.pi
    for k in range(10):
        y = -8.4 + k * 0.84
        c = cyl(SA, y, 2.0)
        spun(p, "Secondary", c - yv(0.34), c + yv(0.34), [(0, 0.24), (0.18, 0.46), (0.4, 0.3), (0.6, 0.3), (0.82, 0.46), (1, 0.24)], 10)
        spun(p, "Detail", c - yv(0.42), c - yv(0.32), [(0, 0.3), (1, 0.3)], 10)
        p.horn(
            "Detail", [c + radial(SA) * 0.25, c + radial(SA) * 0.75 + yv(-0.2), c + radial(SA) * 0.95 + yv(-0.55)], [0.18, 0.12, 0.02], 5
        )
    for k, y in enumerate((-7.4, -4.4, -1.5)):
        reach = 1.25
        for s in (1, -1):
            pts = []
            for i in range(8):
                u = i / 7
                a = SA - s * (SA - reach) * u
                r = 2.0 + 0.32 * math.sin(u * math.pi)
                pts.append(cyl(a, y - 0.75 * math.sin(u * math.pi * 0.7), r))
            pipe(p, "Secondary", pts, lambda t: 0.24 - 0.12 * t, 7, 4)
            pass
            e = pts[-1]
            spun(p, "Detail", e - yv(0.08), e + yv(0.08), [(0, 0.14), (1, 0.14)], 8)
    for s in (1, -1):
        pipe(
            p,
            "Secondary",
            [cyl(s * 0.8, -8.6, 1.75), cyl(s * 0.8, -6.3, 2.05), cyl(s * 0.8, -3.0, 2.08), cyl(s * 0.8, -0.6, 1.75)],
            0.12,
            6,
            5,
        )
    # the back: a knot of bone with three short silver tail quills
    spun(p, "Secondary", (CX, -8.7, 0), (CX, -9.5, 0), [(0, 0.5), (0.2, 1.05), (0.5, 0.9), (0.7, 1.1), (1, 0.45)], 12)
    for k in range(6):
        a = TAU * (k + 0.5) / 6
        pipe(p, "Secondary", [cyl(a, -9.0, 0.8), cyl(a, -8.55, 1.6), cyl(a, -8.2, 2.0)], lambda t: 0.2 - 0.08 * t, 6, 4)
    for a in (0.0, 2.1, -2.1):
        p.horn("Detail", [cyl(a, -9.3, 0.4), cyl(a, -9.75, 0.75), cyl(a, -10.0, 1.3)], [0.3, 0.2, 0.02], 6, 0.45, tuple(tang(a)))
    spun(p, "Glow", (CX, -9.55, 0), (CX, -9.45, 0), [(0, 0.35), (1, 0.35)], 10)
    # ---- the lug, on the spine under the collar
    lug(p, (-3.58, -0.9, 0), (CX - 1.6, -0.9, 0), 1.6)
    pipe(p, "Hardware", [(CX - 1.75, -8.4, 0), (CX - 1.75, -0.9, 0)], 0.3, 8, 1)
    # ---- the heart of the flock: a twisted shard of ghost light
    c = b.node("core", (CX, -4.6, 0), None, 0)

    def twist(q, L, R, m, phase, th=1.0):
        rings = []
        for i in range(29):
            u = i / 28
            r = R * math.sin(math.pi * u) ** 0.8 + 0.03
            a = phase + u * 4.2
            rings.append(
                [
                    (
                        math.cos(a + TAU * k / m) * r * (1 if k % 2 == 0 else 0.36),
                        -L / 2 + L * u,
                        math.sin(a + TAU * k / m) * r * (1 if k % 2 == 0 else 0.36),
                    )
                    for k in range(m)
                ]
            )
        q.loft("Glow", F, rings)

    twist(c, 5.4, 0.5, 8, 0)
    # ---- the flock: a dozen ravens with swept wings that stream from the tail to the bill
    fl = b.node("flock", (0, 0, 0), None, 0)

    def bird(q, M, s, lift=0.3):
        P = lambda x, y, z: M @ (V3((x, y, z)) * s)
        spun(q, "Hardware", P(0, -0.55, 0), P(0, 0.45, 0), [(0, 0.04 * s), (0.3, 0.15 * s), (0.65, 0.24 * s), (1, 0.13 * s)], 8)
        q.ball("Hardware", tuple(P(0, 0.55, 0.06)), 0.17 * s, 8)
        q.horn("Detail", [P(0, 0.66, 0.07), P(0, 0.86, 0.04), P(0, 1.0, -0.05)], [0.09 * s, 0.05 * s, 0.008 * s], 4)
        for x in (1, -1):
            q.ball("Glow", tuple(P(x * 0.12, 0.63, 0.12)), 0.055 * s, 6)
            lead = [P(x * 0.12, 0.24, 0.04), P(x * 0.55, 0.42, lift * 0.75), P(x * 0.9, 0.14, lift), P(x * 1.28, -0.42, lift * 0.8)]
            pts = [P(x * 0.1, 0.02, 0.02), P(x * 0.55, 0.14, lift * 0.72), P(x * 0.9, -0.1, lift * 0.97), P(x * 1.28, -0.45, lift * 0.8)]
            q.bent("Primary", pts, [0.46 * s, 0.5 * s, 0.4 * s, 0.03 * s], 0.05 * s, M.to_3x3() @ V3((0, 1, 0)), 0.01)
            pipe(q, "Glow", lead, lambda t: s * (0.05 - 0.035 * t), 5, 2)
            for k, (ax_, back) in enumerate(((0.62, 0.42), (0.86, 0.55), (1.05, 0.5))):
                q.horn(
                    "Primary",
                    [P(x * ax_, -0.02 - 0.1 * k, lift * 0.8), P(x * (ax_ + 0.1), -back - 0.08 * k, lift * 0.75)],
                    [0.07 * s, 0.008 * s],
                    4,
                )
            q.horn("Primary", [P(x * 0.03, -0.4, 0), P(x * 0.3, -1.02, 0.03)], [0.11 * s, 0.012 * s], 5)
        pipe(q, "Detail", [P(0, 0.4, 0.18), P(0, -0.1, 0.25), P(0, -0.6, 0.06)], 0.035 * s, 4, 3)

    def stream(u):
        """A point of the way the flock flies, u from the tail (0) to the bill (1): inside the ribs, then out of the open side."""
        tab = [
            (0, -9.0, 1.9, 0.2),
            (0.2, -7.0, 2.8, -0.2),
            (0.42, -4.8, 3.0, 0.1),
            (0.62, -2.6, 3.1, -0.15),
            (0.8, -0.2, 3.1, 0.15),
            (1.0, 3.6, 2.4, -0.1),
        ]
        for (u0, y0, r0, a0), (u1, y1, r1, a1) in zip(tab, tab[1:]):
            if u <= u1:
                k = (u - u0) / (u1 - u0)
                return V3(
                    (
                        CX + math.cos(a0 + (a1 - a0) * k) * (r0 + (r1 - r0) * k),
                        y0 + (y1 - y0) * k,
                        math.sin(a0 + (a1 - a0) * k) * (r0 + (r1 - r0) * k),
                    )
                )
        return V3((CX + 2.2, 3.6, 0))

    def heading(at, fwd, roll):
        f = V3(fwd).normalized()
        u = radial(roll)
        u = (u - f * u.dot(f)).normalized()
        r = f.cross(u)
        M = Matrix((r, f, u)).transposed().to_4x4()
        M.translation = V3(at)
        return M

    for u, dz, size, ang in (
        (0.06, 0.3, 1.15, 0.1),
        (0.27, -1.0, 1.4, -0.1),
        (0.47, 1.3, 1.5, 0.1),
        (0.66, -1.3, 1.5, -0.1),
        (0.84, 0.5, 1.35, 0.15),
        (0.98, -0.5, 1.0, 0.0),
    ):
        at = stream(u) + V3((0, 0, dz))
        bird(fl, heading(at, stream(min(1, u + 0.06)) - stream(max(0, u - 0.04)), ang), size)
    up_ = b.node("plumeA", (0, 0, 0), None, 0)
    lo_ = b.node("plumeB", (0, 0, 0), None, 0)

    def feather(q, a, y0, L, W, R, side, flare=0.75):
        n = 26
        e, t = radial(a), tang(a)

        def pos(u):
            return cyl(a, y0 - L * u, R - 0.65 * (1 - u) ** 2 + flare * u**1.3)

        def width(u):
            return W * (0.14 + 0.86 * min(1, u / 0.42) ** 0.7) * (1.0 if u < 0.68 else max(0.1, 1 - ((u - 0.68) / 0.33) ** 2) ** 0.6)

        for s in (1, -1):  # the two vanes, split where barbs have parted
            cuts = [0, 0.34 if s == side else 0.46, 0.56 if s == side else 0.66, 0.76 if s == side else 0.84, 1.0]
            for c0, c1 in zip(cuts, cuts[1:]):
                rings = []
                m = 9
                c0 = c0 + (0.06 if c0 > 0 else 0)
                for i in range(m):
                    v = i / (m - 1)
                    u = c0 + (c1 - c0) * v
                    w = (
                        width(u)
                        * (1.0 if c1 == 1.0 else 1 - 0.55 * max(0, v - 0.55) / 0.45)
                        * (1.22 if v > 0.5 and c1 < 1 and v < 0.8 else 1.0)
                    )
                    u2 = min(1.02, u + 0.1 * (w / W))
                    inner = pos(u) + t * s * 0.03
                    outer = pos(u2) + t * s * w - e * 0.28 * (w / W)
                    mid = pos((u + u2) / 2) + t * s * w * 0.5 + e * 0.02
                    if c0 > 0 and i == 0:
                        outer = pos(u + 0.14) + t * s * w * 0.9 - e * 0.24
                    ring = [inner + e * 0.1, mid + e * 0.08, outer + e * 0.02, outer - e * 0.04, mid - e * 0.05, inner - e * 0.08]
                    rings.append([tuple(x) for x in (ring if s > 0 else ring[::-1])])
                q.loft("Primary", F, rings)
            # barbs: fine gunmetal ridges running out and back from the quill
            for k in range(11):
                u = 0.08 + k * 0.078
                w = width(u + 0.06)
                pipe(
                    q,
                    "Secondary",
                    [
                        pos(u) + e * 0.13 + t * s * 0.12,
                        pos(u + 0.055) + e * 0.12 + t * s * w * 0.5,
                        pos(u + 0.12) - e * 0.12 + t * s * w * 0.9,
                    ],
                    lambda v: 0.07 - 0.045 * v,
                    4,
                    1,
                )
            # a silver edge on the leading half
            pipe(
                q,
                "Secondary",
                [
                    pos(min(1, i / 12 * 0.4 + 0.03 + 0.1 * width(i / 12 * 0.4 + 0.03) / W))
                    + t * s * width(i / 12 * 0.4 + 0.03) * 0.98
                    - e * 0.24 * width(i / 12 * 0.4 + 0.03) / W
                    for i in range(13)
                ],
                0.055,
                4,
                1,
            )
        pipe(q, "Detail", [pos(i / 12) + e * 0.17 for i in range(13)], lambda v: 0.21 - 0.18 * v, 6, 1)
        pipe(q, "Foam", [pos(0.04 + 0.25 * i / 12) - e * 0.12 for i in range(13)], 0.06, 5, 1)
        for u, r in ((0.02, 0.34), (0.09, 0.3)):
            o = pos(u) + e * 0.1
            d = (pos(u + 0.03) - pos(u)).normalized()
            spun(q, "Secondary", o - d * 0.16, o + d * 0.16, [(0, r * 0.7), (0.2, r), (0.8, r), (1, r * 0.7)], 10)
        q.ball("Foam", tuple(pos(0.055) + e * 0.42), 0.15, 8)
        q.slab(
            "Accent",
            face(pos(0.19) + e * 0.1, Y, t, e),
            [(-0.75, 0), (-0.25, -0.3), (0.55, -0.16), (0.75, 0), (0.55, 0.16), (-0.25, 0.3)],
            0.2,
            0.05,
        )

    for s, q in ((1, up_), (-1, lo_)):
        for a, y0, L, W, R, fl_ in ((1.2, -0.2, 5.4, 1.0, 2.7, 1.1), (1.85, -3.0, 6.3, 1.1, 2.6, 1.35), (2.55, -1.4, 5.0, 0.9, 2.75, 0.9)):
            feather(q, s * a, y0 if s > 0 else y0 - 0.4, L if s > 0 else L - 0.4, W, R, s, fl_)
    # ---- the darts: black feather darts spread in a fan-shaped clip on the outer side
    hub = V3((CX + 1.55, -0.7, -0.62))
    FAN = [-0.1 - 0.215 * k for k in range(5)]

    def dart(q, a, x, L):
        d = V3((0, math.cos(a), math.sin(a)))
        n = V3((0, -math.sin(a), math.cos(a)))
        o = hub + d * 1.0 + X_(x)
        pipe(q, "Secondary", [o - d * 0.6, o + d * (L - 0.8)], 0.13, 6, 1)
        spun(q, "Detail", o + d * (L - 0.95), o + d * L, [(0, 0.14), (0.22, 0.3), (0.45, 0.22), (1, 0.01)], 4)
        spun(q, "Glow", o + d * (L - 1.15), o + d * (L - 0.93), [(0, 0.19), (1, 0.19)], 8)
        pts = [(0.5, 0.08), (-0.05, 0.46), (0.95, 0.42), (1.7, 0.08)]
        for s in (1, -1):
            q.slab("Primary", frame(o - X_(0.05 * s), d, n * s), pts, 0.1, 0.02)
            pipe(q, "Detail", [o + d * u + n * s * y for u, y in pts], 0.045, 4, 1)
            pipe(q, "Glow", [o + d * 0.4 + n * s * 0.12 + X_(0.09), o + d * 1.0 + n * s * 0.3 + X_(0.09)], 0.045, 4, 1)

    for k, a in enumerate(FAN):
        dart(p, a, 0.12 * (k % 2), 2.95)
    arc(p, "Secondary", frame(hub, (0, 1, 0), (0, 0, 1)), 0.95, 1.3, -1.25, 0.0, -0.3, 0.4, 0.08, 14)
    arc(p, "Accent", frame(hub, (0, 1, 0), (0, 0, 1)), 1.28, 1.4, -1.2, -0.05, -0.05, 0.3, 0.03, 14)
    spun(p, "Secondary", hub - X_(0.55), hub + X_(0.45), [(0, 0.4), (0.3, 0.55), (0.75, 0.5), (1, 0.3)], 16)
    boltring(p, hub + X_(0.4), Y, Z, 0.34, 4, 0.08)
    spun(p, "Glow", hub + X_(0.42), hub + X_(0.55), [(0, 0.16), (1, 0.12)], 10)
    pipe(p, "Secondary", [(CX + 0.5, -0.5, -1.4), (hub.x - 0.3, hub.y, hub.z)], 0.28, 8, 1)
    # ---- the searching head: not an eye but a crystal prism in two silver rings, on a neck above the collar
    EX, EY, EZ = 0.75, 2.1, 2.9
    pipe(p, "Secondary", [(CX + 0.2, -0.5, 1.6), (CX + 0.5, -0.1, 2.6), (EX, EY - 1.15, EZ)], 0.26, 8, 5)
    spun(p, "Detail", (EX, EY - 1.3, EZ), (EX, EY - 0.9, EZ), [(0, 0.3), (0.5, 0.46), (1, 0.34)], 12)
    h = b.node("eye", (EX, EY, EZ), None, 0)
    tube(h, "Detail", [(-0.1, 0.72), (-0.1, 0.9), (0.1, 0.9), (0.1, 0.72)], 28)
    spun(h, "Glow", (0, -0.55, 0), (0, 0.95, 0), [(0, 0.02), (0.35, 0.38), (0.6, 0.4), (1, 0.02)], 6)
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        e = radial(a)
        h.horn(
            "Secondary", [e * 0.35 + yv(-0.7), e * 0.85 + yv(-0.15), e * 0.72 + yv(0.55), e * 0.24 + yv(1.05)], [0.16, 0.14, 0.1, 0.02], 5
        )
    spun(h, "Hardware", (0, -0.85, 0), (0, -0.5, 0), [(0, 0.2), (0.4, 0.46), (1, 0.3)], 10)
    for s in (1, -1):
        spun(h, "Detail", (0, 0, s * 0.85), (0, 0, s * 1.05), [(0, 0.2), (1, 0.1)], 8)
    for bm in h.mesh.values():
        bmesh.ops.scale(bm, vec=(1.12, 1.12, 1.1), verts=bm.verts)
    b.spots["eye"] = [EX, EY, EZ]
    b.shine = dict(Primary=(0.72, 0.3), Secondary=(0.85, 0.3), Accent=(0.45, 0.3), Hardware=(0.6, 0.34), Detail=(0.9, 0.38))
    return b
