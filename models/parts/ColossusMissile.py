"""Colossus missile, "Stormchaser". (Thunderhead): the missile lies in a glass launch tube and a whole tornado turns around it. The mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Colossus"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.4, 11.8, 0)
PAINTS = dict(
    Primary="#24467e",
    Secondary="#8799b4",
    Accent="#4f86c8",
    Hardware="#161a22",
    Detail="#8a929e",
    Copper="#d07c42",
    Gold="#e3ac3a",
    Red="#c22a20",
    Ivory="#e9e7dc",
    Foam="#969ba6",
)
MESHES = meshes({"Secondary.HaloA": [("funnelA", None)], "Glow.LawA": [("funnelB", None)]})
GLOW = "#5a9cff"


def cloud(co, no):
    """Dark under each lip and pale on its edge, with broken patches."""
    a = math.atan2(co.z, co.x - 0.4)
    u = (co.y - FUNNEL[0]) / (FUNNEL[1] - FUNNEL[0])
    lip = (u * LIPS + a / math.tau * 2 + 0.3 * noise.noise(Vector((math.cos(a), co.y * 0.4, math.sin(a))))) % 1
    much = 0.13 + 0.95 * lip**2 + 0.35 * noise.noise(co * 0.9) + 0.15 * noise.noise(co * 2.3)
    much = min(1, max(0.06, much))
    return (much, much, much)


SHADES = {"Secondary.HaloA": cloud}
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where the funnel cloud starts and ends along the missile, and how many lips climb it.
FUNNEL = (-10.2, 3.6)
LIPS = 5


def funnel_r(u):
    return 2.15 + 2.3 * max(0, u) ** 1.5


def build():

    b = Remake("ColossusMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    CX = 0.4
    V3 = lambda x, y, z: Vector((x, y, z))
    AX = V3(CX, 0, 0)
    T3 = Matrix.Translation((CX, 0, 0))
    rr = random.Random(8)

    def pol(a, r, y):
        return V3(CX + math.cos(a) * r, y, math.sin(a) * r)

    def lerp_(tab, y):
        if y <= tab[0][0]:
            return tab[0][1]
        for (a, u), (c, v) in zip(tab, tab[1:]):
            if y <= c:
                return u + (v - u) * (y - a) / (c - a)
        return tab[-1][1]

    def knob(q, ch, c, r):
        c = Vector(c)
        spun(
            q, ch, c - Vector((0, 0, r)), c + Vector((0, 0, r)), [(0, r * 0.3), (0.2, r * 0.85), (0.5, r), (0.8, r * 0.85), (1, r * 0.3)], 8
        )

    def radial(a, r, y, s=0.13):
        e = V3(math.cos(a), 0, math.sin(a))
        t = V3(-math.sin(a), 0, math.cos(a))
        p.rivet(face(pol(a, r, y), t, yv(1), e), 0, 0, 0, s)

    # ---- armor petals, beaten by hail: each is a curved shell with real dents
    def petal(a0, half, stations, ch, seed, th=0.36, dents=13, keel=0.22, ny=19, na=12):
        d = random.Random(seed)
        ys = [s[0] for s in stations]
        y0, y1 = ys[0], ys[-1]
        R = lambda y: lerp_([(s[0], s[1]) for s in stations], y)
        W = lambda y: lerp_([(s[0], s[2]) for s in stations], y)
        holes = [(d.uniform(y0 + 0.4, y1 - 0.6), d.uniform(-0.7, 0.7), d.uniform(0.34, 0.66), d.uniform(0.18, 0.3)) for _ in range(dents)]

        def pt(y, u, o):
            a = a0 + u * half * W(y)
            r = R(y) + keel * (1 - abs(u)) - (0.14 if abs(u) > 0.93 else 0)
            for hy, hu, hw, deep in holes:
                q = math.hypot((y - hy) / hw, (a - a0 - hu * half * W(hy)) * r / hw)
                if q < 1.25:
                    r += -deep * (1 - (q / 1.0) ** 2) if q < 1 else 0.035 * (1 - abs(q - 1.12) / 0.13)
            return tuple(pol(a, r + o, y))

        rings = []
        for i in range(ny + 1):
            y = y0 + (y1 - y0) * i / ny
            rings.append(
                [pt(y, -1 + 2 * k / na, 0) for k in range(na + 1)]
                + [tuple(pol(a0 + (1 - 2 * k / na) * half * W(y), R(y) - th, y)) for k in range(na + 1)]
            )
        p.loft(ch, F, rings)
        return R, W

    N = 8
    half = math.pi / N - 0.035
    REAR = [(-11.1, 4.55, 0.9), (-10.5, 5.55, 1), (-9.4, 5.95, 1), (-8.2, 5.95, 0.97), (-7.3, 5.75, 0.62), (-6.3, 5.62, 0.1)]
    FRONT = [(0.1, 5.62, 0.1), (1.0, 5.75, 0.62), (1.9, 5.95, 0.97), (3.0, 5.85, 1), (4.1, 5.9, 0.95), (4.9, 6.05, 0.7)]
    for i in range(N):
        a = TAU * i / N + math.pi / N
        for k, (st, seed) in enumerate(((REAR, 20 + i), (FRONT, 40 + i))):
            R, W = petal(a, half, st, "Primary", seed)
            pipe(
                p,
                "Copper" if k else "Accent",
                [
                    pol(a + s * half * W(y), R(y) + 0.02, y)
                    for s, ys in (
                        (
                            -1,
                            [
                                st[0][0],
                                -10.5 if not k else 1.0,
                                -9.4 if not k else 1.9,
                                -8.2 if not k else 3.0,
                                -7.3 if not k else 4.1,
                                st[-1][0],
                            ],
                        ),
                    )
                    for y in ys
                ],
                0.15,
                6,
                2,
            )
            pipe(
                p,
                "Copper" if k else "Accent",
                [
                    pol(a + half * W(y), R(y) + 0.02, y)
                    for y in [
                        st[0][0],
                        -10.5 if not k else 1.0,
                        -9.4 if not k else 1.9,
                        -8.2 if not k else 3.0,
                        -7.3 if not k else 4.1,
                        st[-1][0],
                    ]
                ],
                0.15,
                6,
                2,
            )
            ya, yb = (-10.1, -8.0) if not k else (1.8, 3.9)
            for y in (ya, (ya + yb) / 2, yb):
                for s in (-0.72, 0.72):
                    radial(a + s * half * W(y), R(y) + 0.08, y, 0.13)
            # a second raised plate in the middle of every other petal
            if i % 2 == 0:
                petal(
                    a,
                    half * 0.5,
                    [
                        (ya, R(ya) + 0.3, 0.75),
                        (ya + 0.5, R(ya + 0.5) + 0.34, 1),
                        (yb - 0.5, R(yb - 0.5) + 0.34, 1),
                        (yb, R(yb) + 0.3, 0.75),
                    ],
                    "Secondary",
                    seed + 100,
                    0.3,
                    3,
                    0.1,
                    10,
                    6,
                )
                for y in (ya + 0.35, yb - 0.35):
                    for s in (-0.6, 0.6):
                        radial(a + s * half * 0.5, R(y) + 0.46, y, 0.12)
        # copper lightning rods on the lips of the front petals
        if i % 2 == 1:
            e = V3(math.cos(a), 0, math.sin(a))
            root = pol(a, 5.95, 4.2)
            spun(p, "Gold", root, root + e * 0.25 + yv(0.35), [(0, 0.38), (1, 0.3)], 8)
            pipe(p, "Copper", [root, pol(a, 6.2, 5.0), pol(a, 6.1, 5.5)], 0.13, 6, 3)
            knob(p, "Gold", pol(a, 6.1, 5.55), 0.24)
    # the drums under the petals, and the copper rings that clamp the glass
    for y0, y1 in ((-10.9, -7.7), (1.5, 4.1)):
        tube(p, "Hardware", [(y0, 4.8), (y0, 5.5), (y1, 5.5), (y1, 4.8)], 48, T3)
    for y, r, h in ((-7.7, 5.48, 0.55), (1.5, 5.48, 0.55)):
        tube(
            p,
            "Copper",
            [(y - h / 2, 5.0), (y - h / 2, r - 0.1), (y - h / 4, r + 0.12), (y + h / 4, r + 0.12), (y + h / 2, r - 0.1), (y + h / 2, 5.0)],
            56,
            T3,
        )
        for i in range(24):
            radial(TAU * i / 24, r + 0.12, y, 0.16)
    for y in (-3.1,):
        tube(p, "Copper", [(y - 0.2, 5.28), (y - 0.2, 5.48), (y - 0.08, 5.6), (y + 0.08, 5.6), (y + 0.2, 5.48), (y + 0.2, 5.28)], 56, T3)
        for i in range(6):
            a = TAU * i / 6 + math.pi / 6
            e = V3(math.cos(a), 0, math.sin(a))
            t = V3(-math.sin(a), 0, math.cos(a))
            p.slab("Hardware", face(pol(a, 5.42, y), t, yv(1), e), box(-0.35, -0.42, 0.35, 0.42, 0.14), 0.34, 0.08)
            p.bolt(face(pol(a, 5.76, y), t, yv(1), e), 0, 0, 0, 0.15)
    # three spines hold the two ends together: above, below and on the side of the mech. The outer side stays open
    for a in (math.pi / 2, -math.pi / 2, math.pi):
        e = V3(math.cos(a), 0, math.sin(a))
        t = V3(-math.sin(a), 0, math.cos(a))
        for s in (-0.11, 0.11):
            pipe(p, "Detail", [pol(a + s, 5.55, -7.8), pol(a + s, 5.55, 1.6)], 0.2, 8, 1)
        for y0, y1 in ((-6.8, -3.9), (-2.3, 0.7)):
            p.slab(
                "Primary", face(pol(a, 5.52, (y0 + y1) / 2), yv(1), t, e), box(-(y1 - y0) / 2, -0.62, (y1 - y0) / 2, 0.62, 0.3), 0.36, 0.12
            )
            for y in (y0 + 0.35, y1 - 0.35):
                for s in (-0.06, 0.06):
                    radial(a + s, 5.9, y, 0.12)
        for y in (-5.35, -0.8):
            p.slab("Copper", face(pol(a, 5.86, y), yv(1), t, e), box(-0.7, -0.22, 0.7, 0.22, 0.1), 0.2, 0.06)
    # cables along the spines
    for a, ch in ((math.pi / 2 + 0.24, "Hardware"), (-math.pi / 2 - 0.24, "Copper"), (math.pi - 0.24, "Hardware")):
        pipe(
            p,
            ch,
            [
                pol(a, 5.7, -7.2),
                pol(a, 5.95, -5.2),
                pol(a, 5.6, -3.1),
                pol(a, 5.95, -1.6),
                pol(a, 5.6, -0.4),
                pol(a, 5.95, 0.6),
                pol(a, 5.7, 1.4),
            ],
            0.17,
            7,
            4,
        )
    # the tornado: a dense funnel cloud around the middle of the missile, narrow behind and wide toward the muzzle. It is one solid
    # body with ragged lips that spiral up it, so that it seems to climb while it turns
    b.round = (0, 2)
    funnel = b.node("funnelA", (CX, 0, 0), None, 0.02)
    storm = b.node("funnelB", (CX, 0, 0), None, 0.02)
    na, ny = 40, 56
    rings = []
    for i in range(ny + 1):
        u = i / ny
        ring_ = []
        for k in range(na):
            a = TAU * k / na
            y = FUNNEL[0] + (FUNNEL[1] - FUNNEL[0]) * u
            lip = (u * LIPS + a / TAU * 2 + 0.3 * noise.noise(V3(math.cos(a), y * 0.4, math.sin(a)))) % 1
            lump = 0.3 * noise.noise(V3(math.cos(a) * 2.6, y * 0.9, math.sin(a) * 2.6))
            r = max(1.95, min(4.85, funnel_r(u) + 0.8 * lip**2 - 0.4 + lump))
            if i in (0, ny):
                r = 1.8
            # a lip that hangs over the one behind it
            ring_.append((math.cos(a) * r, y + (0.5 * lip**3 if 0 < i < ny else 0), math.sin(a) * r))
        rings.append(ring_)
    funnel.loft("Foam", F, rings)
    # lightning in the folds of the funnel: jagged forks that turn around it
    d = random.Random(21)
    for n in range(5):
        a = TAU * n * 0.4 + 0.4
        u = 0.08 + 0.17 * n
        pts = []
        for k in range(7):
            aa = a + 0.19 * k + d.uniform(-0.1, 0.1)
            uu = u + 0.035 * k + d.uniform(-0.035, 0.035)
            rr_ = min(4.95, funnel_r(uu) + 0.42)
            pts.append(V3(math.cos(aa) * rr_, FUNNEL[0] + (FUNNEL[1] - FUNNEL[0]) * uu, math.sin(aa) * rr_))
        pipe(storm, "Glow", pts, lambda t: 0.16 * (1 - 0.7 * t), 5, 1)
        fork = pts[3]
        side = V3(fork.x, 0, fork.z).normalized()
        pipe(
            storm,
            "Glow",
            [fork, fork + yv(0.9) + side * 0.1, fork + yv(1.1) + side * 0.15 + V3(-side.z, 0, side.x) * 0.7],
            lambda t: 0.1 * (1 - 0.7 * t),
            5,
            1,
        )
    # light in the gaps between the petals
    g = b.node("seams")
    for i in range(N):
        a = TAU * i / N
        for y0, y1 in ((-10.4, -8.2), (2.0, 4.0)):
            pipe(g, "Glow", [pol(a, 5.54, y0), pol(a, 5.56, y1)], 0.12, 6, 1)
    for y, r in ((-8.1, 5.0), (1.9, 5.0)):
        tube(g, "Glow", [(y - 0.06, r), (y - 0.06, r + 0.14), (y + 0.06, r + 0.14), (y + 0.06, r)], 56, T3)
    # ---- the rear: a solid breech cap, stepped, with six locking dogs and a hand lock in its middle
    tube(p, "Hardware", [(-11.55, 4.0), (-11.55, 4.75), (-11.2, 4.95), (-10.7, 4.85), (-10.7, 4.0)], 56, T3)
    p.loft(
        "Hardware",
        F,
        [
            [(CX + math.cos(TAU * i / 48) * r, y, math.sin(TAU * i / 48) * r) for i in range(48)]
            for y, r in ((-11.72, 3.0), (-11.72, 3.25), (-11.55, 3.45), (-11.5, 4.15), (-10.9, 4.2))
        ],
        True,
    )
    p.loft(
        "Primary",
        F,
        [
            [(CX + math.cos(TAU * i / 48) * r, y, math.sin(TAU * i / 48) * r) for i in range(48)]
            for y, r in ((-11.92, 2.0), (-11.92, 2.55), (-11.72, 3.0), (-11.6, 3.0))
        ],
        True,
    )
    tube(p, "Copper", [(-11.8, 3.2), (-11.8, 3.5), (-11.55, 3.62), (-11.55, 3.2)], 48, T3)
    tube(p, "Copper", [(-12.0, 1.75), (-12.0, 2.05), (-11.85, 2.15), (-11.85, 1.75)], 40, T3)
    for i in range(20):
        radial(TAU * i / 20, 4.9, -11.15, 0.15)
    for i in range(6):
        a = TAU * i / 6 + math.pi / 6
        e = V3(math.cos(a), 0, math.sin(a))
        t = V3(-math.sin(a), 0, math.cos(a))
        fr = face(Vector((CX, -11.55, 0)), t, e, V3(0, -1, 0))
        p.slab("Hardware", fr, box(-0.6, 3.55, 0.6, 4.95, 0.2), 0.36, 0.1)
        p.slab("Gold", face(Vector((CX, -11.9, 0)), t, e, V3(0, -1, 0)), box(-0.34, 3.8, 0.34, 4.6, 0.14), 0.1, 0.03)
        p.bolt(face(Vector((CX, -11.99, 0)), t, e, V3(0, -1, 0)), 0, 4.2, 0, 0.2)
    for i in range(12):
        a = TAU * i / 12
        knob(p, "Detail", pol(a, 2.75, -11.82), 0.17)
    p.slab(
        "Hardware", face(Vector((CX, -11.86, 0)), V3(1, 0, 0), V3(0, 0, 1), V3(0, -1, 0)), box(-1.45, -0.42, 1.45, 0.42, 0.2), 0.12, 0.04
    )
    p.slab("Gold", face(Vector((CX, -11.9, 0)), V3(1, 0, 0), V3(0, 0, 1), V3(0, -1, 0)), box(-0.55, -0.55, 0.55, 0.55, 0.22), 0.1, 0.03)
    for x in (-1.15, 1.15):
        knob(p, "Copper", (CX + x, -11.9, 0), 0.26)
    # ---- the front: the muzzle lip, and four guide shoes that hold the missile
    tube(p, "Copper", [(4.0, 4.7), (4.0, 5.3), (4.45, 5.45), (4.75, 5.2), (4.75, 4.85), (4.45, 4.7)], 56, T3)
    tube(p, "Hardware", [(2.6, 4.55), (2.6, 4.85), (4.2, 4.85), (4.2, 4.55)], 48, T3)
    for i in range(24):
        a = TAU * i / 24
        knob(p, "Hardware", pol(a, 5.03, 4.76), 0.19)
    for i in range(4):
        a = TAU * i / 4 + 0.75 + 0.3
        p.horn("Detail", [pol(a, 4.8, 3.4), pol(a, 3.4, 3.0), pol(a, 2.15, 3.0)], [0.34, 0.28, 0.24], 6)
        spun(p, "Copper", pol(a, 2.35, 3.0), pol(a, 1.85, 3.0), [(0, 0.28), (0.6, 0.42), (1, 0.34)], 8)
    # ---- weather instruments of a storm chaser
    # a cup anemometer on top
    AN = V3(3.6, -9.3, 6.35)
    p.horn("Hardware", [(3.3, -9.3, 4.5), (3.55, -9.3, 5.2), (3.6, -9.3, 6.0)], [0.45, 0.28, 0.24], 8)
    spun(p, "Copper", (3.6, -9.3, 5.2), (3.6, -9.3, 5.5), [(0, 0.42), (1, 0.36)], 10)
    an = b.node("anemo", tuple(AN))
    spun(an, "Gold", (0, 0, -0.35), (0, 0, 0.3), [(0, 0.3), (0.3, 0.4), (1, 0.2)], 10)
    for i in range(3):
        a = TAU * i / 3
        e = V3(math.cos(a), math.sin(a), 0)
        t = V3(-math.sin(a), math.cos(a), 0)
        pipe(an, "Detail", [V3(0, 0, 0), e * 1.45], 0.09, 6, 1)
        c = e * 1.6
        spun(an, "Red", c - t * 0.42, c + t * 0.18, [(0, 0.06), (0.2, 0.33), (0.55, 0.5), (1, 0.56)], 14)
        spun(an, "Ivory", c + t * 0.1, c + t * 0.2, [(0, 0.48), (1, 0.57)], 14)
    # a wind vane underneath
    VN = V3(3.6, -9.3, -6.35)
    p.horn("Hardware", [(3.3, -9.3, -4.5), (3.55, -9.3, -5.2), (3.6, -9.3, -6.1)], [0.45, 0.28, 0.22], 8)
    spun(p, "Copper", (3.6, -9.3, -5.2), (3.6, -9.3, -5.5), [(0, 0.42), (1, 0.36)], 10)
    vn = b.node("vane", tuple(VN))
    pipe(vn, "Gold", [(0, -1.8, 0), (0, 1.5, 0)], 0.11, 8, 1)
    spun(vn, "Gold", (0, 1.4, 0), (0, 2.1, 0), [(0, 0.32), (1, 0.02)], 8)
    knob(vn, "Copper", (0, 0, 0), 0.3)
    vn.slab(
        "Red", frame((-0.06, -1.8, 0), (0, 1, 0), (0, 0, 1)), [(-0.5, -0.6), (0.7, -0.12), (0.7, 0.12), (-0.5, 0.6), (-0.2, 0)], 0.12, 0.03
    )
    # a great pressure gauge on the outer side, and a second dial for the wind
    for a, y, r, turn in ((0.12, -8.8, 1.25, 0.5), (-0.62, -8.9, 0.78, 2.1), (0.66, 2.4, 0.8, 1.3)):
        e = V3(math.cos(a), 0, math.sin(a))
        t = V3(-math.sin(a), 0, math.cos(a))
        base = 6.25 if y < 0 else 6.15
        spun(p, "Hardware", pol(a, 5.5, y), pol(a, base, y), [(0, r * 0.8), (1, r * 1.05)], 20)
        fr = face(pol(a, base + 0.1, y), -t if a < 1 else t, yv(1), e)
        gauge(p, fr, r, "Copper", "Ivory", turn)
    pipe(p, "Copper", [pol(0.12, 6.0, -7.7), pol(0.2, 6.35, -7.0), pol(0.5, 6.1, -7.1), pol(0.66, 5.6, -7.4)], 0.14, 7, 4)
    pipe(p, "Copper", [pol(-0.62, 5.9, -9.7), pol(-0.45, 6.3, -10.3), pol(-0.2, 6.0, -10.6), pol(0, 5.4, -10.9)], 0.12, 7, 4)
    label(
        p,
        face(pol(-0.2, 6.22, 2.4), V3(math.sin(-0.2), 0, -math.cos(-0.2)), yv(1), V3(math.cos(-0.2), 0, math.sin(-0.2))),
        1.3,
        1.7,
        "Gold",
        4,
        8,
    )
    stripes(p, face(pol(0.02, 6.32, 2.3), V3(0, 0, -1), yv(1), V3(1, 0, 0)), 1.5, 0.8, 5)

    # ---- the missile: red, fat, its front third out of the muzzle with four swept fins and a pointed warhead
    def lathe(ch, prof, sides=28):
        p.loft(
            ch, F, [[(CX + math.cos(TAU * i / sides) * r, y, math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True
        )

    lathe("Red", [(-9.6, 1.1), (-8.8, 1.65), (8.3, 1.75), (8.8, 1.7)])
    lathe("Hardware", [(8.75, 1.82), (9.0, 1.9), (9.3, 1.62), (10.2, 1.32), (11.0, 0.85), (11.5, 0.46)])
    lathe("Gold", [(11.4, 0.52), (11.62, 0.44), (12.0, 0.04)], 12)
    for y, ch, w, r in (
        (-8.6, "Copper", 0.45, 1.66),
        (-3.2, "Hardware", 1.1, 1.69),
        (1.4, "Ivory", 0.45, 1.71),
        (4.3, "Hardware", 0.4, 1.73),
        (8.45, "Gold", 0.4, 1.8),
        (9.7, "Gold", 0.22, 1.44),
    ):
        tube(
            p,
            ch,
            [(y, r - 0.1), (y, r + 0.06), (y + 0.06, r + 0.12), (y + w - 0.06, r + 0.12), (y + w, r + 0.06), (y + w, r - 0.1)],
            28,
            T3,
        )
    for y in (-7.4, 0.4, 3.0, 5.0, 7.9):
        for i in range(14):
            radial(TAU * (i + 0.5) / 14, 1.76, y, 0.09)
    for i in range(4):
        e, t = E2(i * math.pi / 2 + 0.3)
        side = 1 if yv(1).cross(e).dot(t) > 0 else -1
        # the big front fins
        p.slab(
            "Red", frame(AX + e * 1.6 - t * 0.14 * side, yv(1), e), [(5.5, 0), (8.7, 0), (7.0, 4.25), (5.6, 4.25), (5.9, 1.7)], 0.28, 0.07
        )
        pipe(p, "Gold", [AX + e * 1.75 + yv(8.65), AX + e * 5.85 + yv(7.0), AX + e * 5.85 + yv(5.65)], 0.17, 6, 1)
        p.slab("Hardware", frame(AX + e * 1.6 - t * 0.22 * side, yv(1), e), [(5.4, 0), (8.0, 0), (7.4, 0.55), (5.5, 0.55)], 0.44, 0.08)
        # tail fins, inside the tube
        e, t = E2(i * math.pi / 2 + math.pi / 4)
        side = 1 if yv(1).cross(e).dot(t) > 0 else -1
        p.slab(
            "Primary",
            frame(AX + e * 1.55 - t * 0.09 * side, yv(1), e),
            [(-7.9, 0), (-3.9, 0), (-6.8, 2.4), (-8.4, 2.4), (-8.2, 1.0)],
            0.18,
            0.05,
        )
        pipe(p, "Copper", [AX + e * 1.6 + yv(-3.8), AX + e * 3.95 + yv(-6.8), AX + e * 3.95 + yv(-8.4)], 0.17, 6, 1)
    lathe("Hardware", [(-10.9, 1.2), (-10.1, 1.0), (-9.55, 1.25)], 16)
    # ---- the arm to the mech, and a keel along that side
    lug(p, (-7.57, -8.8, 0), (-5.9, -8.8, 0), 2.3)
    p.slab("Hardware", frame((-5.95, -8.8, 0), (0, 1, 0), (0, 0, 1)), box(-1.9, -1.9, 1.9, 1.9, 0.8), 0.8, 0.2)
    p.horn("Primary", [(-6.3, -7.4, 0), (-6.6, -3.0, 0), (-5.6, 1.5, 0)], [1.0, 0.8, 0.45], 6, 0.8, Z)
    for z in (1.3, -1.3):
        p.piston((-6.6, -6.8, z), (-5.55, -2.4, z), 0.38, 0.45)
        pipe(p, "Copper", [(-6.0, -8.0, z * 1.7), (-6.3, -5.0, z * 1.9), (-5.5, -2.0, z * 1.5), (-5.2, 0, z * 1.2)], 0.15, 7, 4)
    b.spots["axis"] = [CX, 0, 0]
    b.spots["rods"] = [list(pol(TAU * i / N + math.pi / N, 6.1, 5.55)) for i in range(1, N, 2)]
    chips(p, 40, 3, "Primary", 0.9)
    b.shine = dict(
        Primary=(0.55, 0.46),
        Secondary=(0.65, 0.42),
        Accent=(0.5, 0.36),
        Detail=(0.9, 0.3),
        Gold=(0.95, 0.32),
        Copper=(0.95, 0.3),
        Red=(0.3, 0.4),
        Ivory=(0.15, 0.4),
        Hardware=(0.6, 0.45),
    )
    return b
