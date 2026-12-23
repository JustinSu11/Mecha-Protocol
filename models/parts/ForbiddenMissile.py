"""Forbidden missile, "Inevitable". (Zero Hour): the launch that already happened. Two clock rings, the missile between them in frozen slices, the blast frozen behind. y forward, the mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Forbidden"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (1.5, 11.6, 0)
PAINTS = dict(
    Primary="#1a151b",
    Secondary="#8c0b30",
    Accent="#dcc08a",
    Hardware="#0e0c10",
    Detail="#b9b2aa",
    Gold="#c49a54",
    Red="#e0124e",
    Ivory="#f1e6cf",
)
# The hands of both clock rings tick in the game. Their mesh is painted pale, so that they show against the gold rings.
MESHES = {
    "Detail.HaloA": [("handsF", None)],
    "Detail.HaloB": [("handsR", None)],
    "Primary": [("*", ("Primary", "Hardware"))],
    "Secondary": [("*", ("Secondary", "Red"))],
    "Accent": [("*", ("Accent", "Gold", "Detail", "Ivory"))],
    "Glow": [("*", ("Glow",))],
}
# Every glowing point gets its own red from SHADES, at most as pale as this.
GLOW = "#ff6e7a"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def _red(at):
    dark, red, pale = (0.5, 0.0, 0.1), (1.0, 0.02, 0.2), (1.0, 0.52, 0.6)
    if at.x < -3.0:
        return [dark, red, pale], 0.6  # the clock face
    far = math.hypot(at.x - 1.5, at.y + 9.4, at.z)
    if at.y < -5.8 and far < 9:
        return [dark, red, pale], 1.15 - far / 6.0  # the blast: white-hot at the nozzle, dark at the tips
    return [dark, red, pale], 0.68


SHADES = {"Glow": lit(GLOW, _red)}


def build():

    b = Remake("ForbiddenMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    rr = random.Random(12)
    V3 = lambda x, y, z: Vector((x, y, z))
    AX = 1.5
    YAW = math.radians(20)
    RINGS = (("R", -7.5), ("F", 2.3))
    RK, MK = 0.91, 1.34

    def lathe(q, ch, prof, sides=28, x=AX):
        q.loft(
            ch, F, [[(x + math.cos(TAU * i / sides) * r, y, math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True
        )

    def rng(q, ch, y0, y1, r0, r1, sides=40, c=0.07, x=AX):
        hoop(q, ch, y0, y1, r0, r1, c, sides, Matrix.Translation((x, 0, 0)))

    def yr(q, ch, y0, y1, r0, r1, c=0.07, n=48):
        hoop(q, ch, y0, y1, r0, r1, c, n)  # around a node's own axis

    def E(a):
        return V3(math.cos(a), 0, math.sin(a)), V3(-math.sin(a), 0, math.cos(a))

    def rad(q, ch, a, r0, r1, w0, w1, y0, y1):
        """A raised radial bar in a ring's plane, from radius r0 to r1, between depth y0 and y1."""
        e, t = E(a)
        o = [(r0, -w0), (r1, -w1), (r1, w1), (r0, w0)]
        q.loft(ch, F, [[tuple(e * r + t * w + yv(y)) for r, w in o] for y in (y0, y1)])

    def cog(q, ch, c, r, n, th, hole=0.4):
        c = Vector(c)
        pts = []
        for i in range(n):
            for u, k in ((0, 0.82), (0.18, 1.0), (0.48, 1.0), (0.66, 0.82)):
                a = TAU * (i + u) / n
                pts.append((math.cos(a) * r * k, math.sin(a) * r * k))
        q.loft(ch, F, [[(c.x + x, c.y + y, c.z + z) for x, z in pts] for y in (-th / 2, th / 2)])
        for s in (1, -1):
            hoop(
                q,
                "Hardware",
                c.y + s * th / 2 - 0.08,
                c.y + s * th / 2 + 0.08,
                r * 0.44,
                r * 0.62,
                0.03,
                20,
                Matrix.Translation((c.x, 0, c.z)),
            )
        spun(q, "Ivory", c - yv(th * 0.75), c + yv(th * 0.75), [(0, r * 0.14), (0.2, r * 0.24), (0.8, r * 0.24), (1, r * 0.14)], 8)
        for i in range(5):
            a = TAU * i / 5
            d = V3(math.cos(a), 0, math.sin(a))
            pipe(q, "Hardware", [c + yv(th / 2 + 0.02), c + d * r * 0.5 + yv(th / 2 + 0.02)], r * 0.07, 4, 1)

    for nm, Y0 in RINGS:
        turn = (0, 0, -YAW)
        d_ = b.node("dial" + nm, (AX, Y0, 0), turn)
        h_ = b.node("hands" + nm, (AX, Y0, 0), turn)
        g_ = b.node("cogs" + nm, (AX, Y0, 0), turn)
        # the toothed rim
        yr(d_, "Primary", -0.75, 0.75, 5.45, 6.12, 0.14, 56)
        for i in range(36):
            a = TAU * i / 36
            rad(d_, "Secondary" if i % 3 == 0 else "Hardware", a, 6.02, 6.55, 0.36, 0.19, -0.5, 0.5)
        for y in (-0.86, 0.86):
            yr(d_, "Accent", y - 0.11, y + 0.11, 5.95, 6.18, 0.04, 56)
            yr(d_, "Accent", y - 0.1, y + 0.1, 5.32, 5.55, 0.03, 56)
        # the inner rim, crimson, with a white-hot edge
        yr(d_, "Secondary", -0.62, 0.62, 3.35, 3.95, 0.16, 48)
        for y in (-0.66, 0.66):
            yr(d_, "Accent", y - 0.09, y + 0.09, 3.82, 4.02, 0.03)
        for i in range(6):
            a = TAU * i / 6 + 0.26
            rad(d_, "Primary", a, 3.8, 5.55, 0.34, 0.48, -0.45, 0.45)
            e, t = E(a)
            for y in (-0.5, 0.5):
                pipe(d_, "Accent", [e * 3.95 + yv(y), e * 5.4 + yv(y)], 0.1, 5, 1)
                d_.ball("Detail", e * 4.65 + yv(y * 1.06), 0.19, 8)
        # hour marks: raised bars on both faces, and small minute marks
        for s in (1, -1):
            for i in range(12):
                a = TAU * i / 12
                big = i % 3 == 0
                rad(d_, "Accent", a, 4.75 if big else 5.0, 5.92, 0.2 if big else 0.12, 0.3 if big else 0.17, s * 0.7, s * 1.08)
                if big:
                    rad(d_, "Ivory", a, 4.95, 5.75, 0.07, 0.1, s * 1.06, s * 1.16)
            for i in range(48):
                if i % 4:
                    rad(d_, "Ivory", TAU * i / 48, 5.55, 5.9, 0.045, 0.06, s * 0.72, s * 0.88)
            for i in range(12):
                e, t = E(TAU * (i + 0.5) / 12)
                d_.ball("Detail", e * 5.68 + yv(s * 0.8), 0.14, 8)
        # the hands, on a collar that rides around the missile's path
        yr(h_, "Accent", 0.7, 1.35, 2.55, 3.15, 0.14, 40)
        yr(h_, "Hardware", 1.3, 1.55, 2.68, 3.0, 0.05, 32)
        for i in range(10):
            e, t = E(TAU * i / 10)
            spun(h_, "Detail", e * 2.84 + yv(1.45), e * 2.84 + yv(1.75), [(0, 0.14), (1, 0.1)], 8)

        def hand(a, L, w, y, moon=False):
            e, t = E(a)
            P = lambda r, s: tuple(e * r + t * s + yv(y))
            o = [(3.0, -w * 0.5), (L - 1.5, -w * 0.3), (L - 1.6, -w), (L, 0), (L - 1.6, w), (L - 1.5, w * 0.3), (3.0, w * 0.5)]
            h_.loft("Ivory", F, [[tuple(e * r + t * s + yv(y + dy)) for r, s in o] for dy in (-0.12, 0.12)])
            pipe(h_, "Secondary", [V3(*P(3.1, 0)) + yv(0.16), V3(*P(L - 0.6, 0)) + yv(0.16)], 0.11, 5, 1)
            h_.loop(
                "Accent",
                [e * (L - 2.3) + yv(y) + (e * math.cos(u) + t * math.sin(u)) * w * 0.75 for u in [TAU * j / 12 for j in range(12)]],
                0.1,
                5,
            )
            # the tail of the hand
            e2 = -e
            h_.horn("Accent", [e2 * 2.9 + yv(y), e2 * 3.7 + yv(y)], [w * 0.35, w * 0.3], 4)
            h_.loop(
                "Accent",
                [e2 * 4.15 + yv(y) + (e * math.cos(u) + t * math.sin(u)) * w * 0.62 for u in [TAU * j / 12 for j in range(12)]],
                0.13,
                5,
            )

        hand(math.radians(100 if nm == "F" else 75), 6.4, 0.55, 1.3)
        hand(math.radians(-25 if nm == "F" else 200), 5.2, 0.7, 1.05)
        # the gears behind the ring
        for a, r, n in ((0.78, 1.15, 12), (2.35, 0.85, 9), (3.75, 1.3, 14), (5.5, 0.95, 10)):
            e, t = E(a)
            cog(g_, "Gold", e * 4.55 + yv(-1.0), r, n, 0.34)
            spun(d_, "Hardware", e * 4.55 + yv(-0.9), e * 4.55 + yv(-0.4), [(0, 0.25), (1, 0.3)], 8)
    # ---- what holds the rings: a spine along the mech side with two saddles
    for z in (-1.1, 1.1):
        pipe(p, "Primary", [(-4.9, -3.9, z), (-5.0, 1.0, z * 1.25), (-4.9, 7.0, z), (-4.4, 8.9, z * 0.7)], 0.46, 9, 3)
        for y in (-2.5, -0.5, 3.0, 5.0):
            spun(
                p, "Accent", (-4.95, y - 0.22, z * 1.14), (-4.95, y + 0.22, z * 1.14), [(0, 0.52), (0.2, 0.64), (0.8, 0.64), (1, 0.52)], 12
            )
    for i in range(9):
        y = -3.2 + 1.3 * i
        pipe(p, "Hardware", [(-4.9, y, -1.1), (-5.0, y + 0.65, 1.1)], 0.17, 5, 1)
    for nm, Y0 in RINGS:
        c = V3(AX - 6.15 * RK * math.cos(YAW), Y0 + 6.15 * RK * math.sin(YAW), 0)
        M = Matrix.Translation(c) @ Matrix.Rotation(-YAW, 4, "Z")
        for s in (1, -1):
            p.slab(
                "Hardware",
                M @ frame((-0.55, s * 0.98, -1.5), X, Z) if s > 0 else M @ frame((-0.55, -0.98, -1.5), X, Z),
                box(0, 0, 1.6, 3.0, 0.45),
                0.34,
                0.1,
            )
            for z in (-1.0, 1.0):
                p.bolt(M @ face((0.3, s * (1.32 if s > 0 else 0.98), z), X, Z, (0, s, 0)), 0, 0, 0, 0.2)
        for z in (-1.25, 1.25):
            spun(p, "Accent", M @ V3(0.55, -1.2, z), M @ V3(0.55, 1.5, z), [(0, 0.2), (0.1, 0.34), (0.9, 0.34), (1, 0.2)], 10)
        p.piston((-5.0, Y0 + (4.5 if nm == "R" else -1.2), 1.0), c + V3(0, 0, 1.6), 0.26, 0.45)
        p.piston((-5.0, Y0 + (4.5 if nm == "R" else -1.2), -1.0), c + V3(0, 0, -1.6), 0.26, 0.45)
    lug(p, (-7.6, 1.0, 0), (-5.6, 1.0, 0), 2.6)
    spun(p, "Hardware", (-5.8, 1.0, 0), (-4.7, 1.0, 0), [(0, 2.2), (0.5, 2.0), (1, 1.4)], 24)
    spun(p, "Accent", (-5.55, 1.0, 0), (-5.25, 1.0, 0), ring(2.0, 2.45, 0.3, 0.08), 24)
    for s in (1, -1):
        braid(
            p,
            [(-5.4, 1.0 + s * 2.0, 0.6 * s), (-4.6, 2.6 * s + 1.0, 1.6 * s), (-4.4, 4.0 * s + 1, 1.4 * s), (-4.7, 5.0 * s + 0.8, 0.6 * s)],
            0.19,
            "Accent",
        )
    # ---- the missile. The nose has already left through the front ring
    m_ = b.node("body")
    pm = p
    p = m_
    lathe(p, "Primary", [(1.0, 1.3), (1.2, 1.55), (8.0, 1.55), (8.3, 1.45)])
    lathe(p, "Secondary", [(8.25, 1.52), (9.4, 1.36), (10.6, 0.95), (11.5, 0.45)])
    lathe(p, "Ivory", [(11.4, 0.5), (12.0, 0.03)], 12)
    for y, w in ((1.4, 0.3), (3.9, 0.55), (5.0, 0.22), (6.6, 0.5), (8.05, 0.34)):
        rng(p, "Accent", y, y + w, 1.4, 1.72, 28)
    for i in range(4):
        e, t = E(TAU * i / 4 + math.pi / 4)
        o = V3(AX, 0, 0)

        def fin(ch, pts, th, edge):
            p.loft(ch, F, [[tuple(o + e * r + yv(y) + t * u) for y, r in pts] for u in (-th, th)])
            pipe(p, edge, [o + e * r + yv(y) for y, r in pts[:3]], th + 0.05, 5, 1)

        fin("Accent", [(7.9, 1.35), (5.0, 3.55), (3.8, 3.6), (4.5, 1.35)], 0.09, "Secondary")  # the great wings
        fin("Accent", [(10.3, 1.05), (9.0, 2.35), (8.45, 2.35), (8.8, 1.3)], 0.08, "Secondary")  # the small ones by the nose
        pipe(p, "Ivory", [o + e * 1.55 + yv(5.0), o + e * 3.0 + yv(4.6)], 0.07, 4, 1)
        pipe(p, "Secondary", [o + e * 1.62 + yv(y) for y in (1.5, 8.0)], 0.13, 5, 1)
    for i in range(12):
        e, t = E(TAU * (i + 0.5) / 12)
        p.rivet(face(e * 1.54 + V3(AX, 7.5, 0), yv(1), t, e), 0, 0, 0, 0.11)
    g_ = b.node("edge")
    rng(g_, "Glow", 0.92, 1.04, 0.5, 1.5, 28, 0.02)
    rng(g_, "Glow", 8.44, 8.52, 1.3, 1.62, 28, 0.02)
    p = pm
    # the slices: four lengths of the body, each a moment of the flight
    S0, SP, SL = -5.3, 2.4, 1.45
    for k in range(3):
        q = b.node(f"slice{k}", (AX, S0 + SP * k, 0))
        lathe(q, "Primary", [(0, 1.3), (0.14, 1.55), (SL - 0.14, 1.55), (SL, 1.3)], 28, 0)
        yr(q, "Accent", 0.18, 0.36, 1.45, 1.7, 0.04, 28)
        yr(q, "Secondary", 0.52, 0.98, 1.45, 1.64, 0.05, 28)
        yr(q, "Accent", SL - 0.36, SL - 0.18, 1.45, 1.7, 0.04, 28)
        for i in range(4):
            e, t = E(TAU * i / 4 + math.pi / 4)
            rad(q, "Detail", TAU * i / 4 + math.pi / 4, 1.55, 1.82, 0.16, 0.12, 0.3, SL - 0.3)
        for i in range(8):
            e, t = E(TAU * i / 8)
            q.rivet(face(e * 1.63 + yv(0.75), yv(1), t, e), 0, 0, 0, 0.1)
        for y in (-0.02, SL + 0.02):  # the cut face: a gold wheel work
            s = -1 if y < 0 else 1
            yr(q, "Accent", y - 0.05, y + 0.05, 0.82, 1.0, 0.02, 24)
            for i in range(8):
                rad(q, "Gold", TAU * i / 8, 0.25, 0.85, 0.07, 0.09, y - 0.03, y + 0.03)
        q2 = b.node(f"hot{k}", (AX, S0 + SP * k, 0))
        for y in (0, SL):
            yr(q2, "Glow", y - 0.05, y + 0.05, 1.26, 1.38, 0.015, 28)
        lathe(q2, "Glow", [(-0.04, 0.34), (0.0, 0.44), (SL, 0.44), (SL + 0.04, 0.34)], 10, 0)
    # the tail: inside the rear ring, with its fins and nozzle
    p = m_
    lathe(p, "Primary", [(-9.2, 1.15), (-8.9, 1.52), (-5.9, 1.55), (-5.65, 1.3)])
    for y, w, ch in ((-8.8, 0.3, "Accent"), (-7.6, 0.55, "Secondary"), (-6.25, 0.28, "Accent")):
        rng(p, ch, y, y + w, 1.4, 1.68, 28)
    lathe(p, "Hardware", [(-9.9, 1.15), (-9.6, 0.85), (-9.15, 1.0)], 20)
    rng(p, "Accent", -10.0, -9.75, 0.8, 1.2, 24)
    for i in range(4):
        e, t = E(TAU * i / 4 + math.pi / 4)
        o = V3(AX, 0, 0)
        pts = [(-5.6, 1.4), (-8.4, 2.15), (-10.0, 2.22), (-9.4, 1.75), (-9.5, 1.3)]
        p.loft("Secondary", F, [[tuple(o + e * r + yv(y) + t * th) for y, r in pts] for th in (-0.1, 0.1)])
        pipe(p, "Accent", [o + e * r + yv(y) for y, r in pts[:3]], 0.12, 5, 1)
        pipe(p, "Gold", [o + e * 1.55 + yv(-7.6), o + e * 2.55 + yv(-9.1)], 0.09, 5, 1)
    p = pm
    g3 = b.node("edge2")
    rng(g3, "Glow", -5.66, -5.56, 0.5, 1.45, 28, 0.02)
    rng(g3, "Glow", -9.82, -9.72, 0.2, 0.9, 24, 0.02)

    # ---- the launch blast, frozen: jagged shards that burst out and back from the nozzle
    def spike(q, ch, a, b_, r, sides=4, seed=0):
        d = random.Random(seed)
        a, b_ = Vector(a), Vector(b_)
        m = a.lerp(b_, 0.42)
        u = (b_ - a).orthogonal().normalized()
        m += u * d.uniform(-0.35, 0.35)
        q.horn(ch, [a, m, b_], [r * 0.5, r, 0.02], sides)

    sh = b.node("shard")
    O = V3(AX, -9.4, 0)
    tips = []
    for i in range(26):
        a = i * 2.39996 + 0.3
        e, t = E(a)
        big = i % 3 == 0
        R = rr.uniform(6.4, 7.0) if big else rr.uniform(2.4, 4.6)
        back = rr.uniform(0.4, 2.9) if big else rr.uniform(1.4, 2.9)
        tip = O + e * R - yv(back)
        if tip.x < -5.0:
            tip.x = -5.0
        if tip.y < -12.3:
            tip.y = -12.3
        start = O + e * rr.uniform(0.6, 1.2) - yv(0.1)
        spike(p, "Secondary" if i % 2 else "Hardware", start, tip, 0.62 if big else 0.4, 4, i)
        spike(sh, "Glow", start.lerp(tip, 0.1) + yv(-0.15), start.lerp(tip, 0.86) + yv(-0.22) + t * 0.18, 0.26 if big else 0.18, 4, i + 40)
        if big:
            tips.append(list(tip))
        for j in range(2):
            u = rr.uniform(0.5, 0.95)
            side = t * rr.uniform(-1, 1) - yv(rr.uniform(0, 0.6))
            base = start.lerp(tip, u)
            spike(p, "Red" if j else "Secondary", base, base + side * rr.uniform(0.6, 1.3) + e * 0.5, 0.2, 3, i * 7 + j)

    def widen(q, at_x, kx, kz=None):
        for bm in q.mesh.values():
            for v in bm.verts:
                v.co.x = at_x + (v.co.x - at_x) * kx
                v.co.z *= kz or kx

    for name, q, at, turn in b.nodes:
        q.bevel = 0
        if name in ("body", "edge", "edge2"):
            widen(q, AX, MK)
        elif name.startswith(("slice", "hot")):
            widen(q, 0, MK)
        elif name.startswith(("dial", "hands", "cogs")):
            widen(q, 0, RK)
    # small wheels and hour marks that have come loose: a world of its own around the flight
    for k, (y, x, z, r, n) in enumerate(
        ((-2.6, 0.4, 5.3, 0.95, 11), (-0.3, 2.4, 5.0, 0.55, 8), (-3.2, 2.6, -5.1, 0.75, 9), (-0.8, 0.2, -5.4, 0.95, 12))
    ):
        q = b.node(f"loose{k}", (x, y, z), (0, 0, -YAW + 0.2 * (k - 1.5)))
        q.bevel = 0
        cog(q, "Gold" if k % 2 else "Accent", (0, 0, 0), r, n, 0.34)
        for i in range(3):
            a = k + i * 2.1
            rad(q, "Secondary" if i else "Accent", a, r + 0.25, r + 0.7 - 0.15 * i, 0.13, 0.16, -0.14, 0.14)
    # ---- the hour that it happened: a clock face drawn in light behind the whole flight
    face_ = b.node("clock")
    face_.bevel = 0
    C_ = V3(-3.6, 3.6, 0)

    def at_(a, r):
        return C_ + V3(0, math.cos(a) * r, math.sin(a) * r)

    for r, thick in ((6.86, 0.14), (5.75, 0.09)):
        pipe(face_, "Glow", [at_(TAU * i / 56, r) for i in range(57)], thick, 5, 1)
    for i in range(48):
        big = i % 4 == 0
        pipe(face_, "Glow", [at_(TAU * i / 48, 5.8 if big else 6.3), at_(TAU * i / 48, 6.75)], 0.17 if big else 0.07, 4, 1)
    b.spots["tips"] = tips
    b.shine = dict(
        Primary=(0.65, 0.3),
        Secondary=(0.45, 0.28),
        Accent=(0.88, 0.28),
        Hardware=(0.55, 0.45),
        Detail=(0.9, 0.25),
        Gold=(0.9, 0.32),
        Red=(0.3, 0.22),
        Ivory=(0.25, 0.4),
    )
    b.spots["axis"] = [AX]
    b.spots["rings"] = [y for _, y in RINGS]
    b.spots["rk"] = RK
    b.spots["slices"] = [S0, SP, SL]
    b.spots["yaw"] = YAW
    return b
