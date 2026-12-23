"""Siege seeker, "Falconer". A perch that is a launch rail: steel falcon darts wait in a rack, the front one lies in the groove under a tooled leather hood. A crank spring catapult, a brazier with coals under the rail, a brass spyglass on a swivel. Mech at -x, muzzle +y"""

from kit.specials import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#d4601a",
    Secondary="#bcc6d0",
    Accent="#8a2f14",
    Hardware="#1b1c20",
    Detail="#737a82",
    Gold="#dfa23a",
    Red="#c4241a",
    Ivory="#efe6cc",
    Rock="#2a1d18",
)
MESHES = meshes({"Accent.LampA": [("bell*", None)], "Accent.LampB": [("eye", None)]})
GLOW = "#ff6414"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def crust(point, _facing):
    """The coals: a dark crust with hot veins and patches between it."""
    n = 0.65 * noise.noise(point * 2.1) + 0.35 * noise.noise(point * 4.6)
    vein = max(0, 1 - abs(n) / 0.16)
    hot = min(1, max(0, n * 3))
    much = min(1, 0.16 + 0.84 * max(vein, hot))
    return (0.3 + 0.7 * much, much, much)


SHADES = {"Glow": crust}


def build():

    b = Remake("SiegeSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    rr = random.Random(6)
    D = math.radians
    Zv = V3((0, 0, 1))
    Xv = V3((1, 0, 0))

    def rbox(q, ch, x0, x1, y0, y1, z0, z1, c=0.14):
        q.slab(ch, frame((x0, y0, z0), Y, Z), box(0, 0, y1 - y0, z1 - z0, c), x1 - x0, min(0.08, (x1 - x0) * 0.3))

    def riv(at, n, r=0.09, q=p):
        q.rivet(along(V3(at), V3(at) + V3(n)), 0, 0, 0, r, True)

    def ringx(q, ch, c, R, r, axis=X, n=18, sides=6):
        a = V3(axis).normalized()
        u = a.orthogonal().normalized()
        v = a.cross(u)
        q.loop(ch, [V3(c) + (u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)) * R for i in range(n)], r, sides)

    # ---- the rail: two iron cheeks with a groove between them, brass lips, leather wrapped flanks with tooling
    RZ = -0.15
    for s in (-1, 1):
        x = s * 0.72
        rbox(p, "Hardware", x - 0.26, x + 0.26, -9.2, 9.0, RZ - 0.55, RZ + 0.35, 0.2)
        rbox(p, "Detail", x - 0.14, x + 0.14, -8.8, 9.2, RZ + 0.33, RZ + 0.52, 0.05)
        for i in range(30):
            riv((x, -8.6 + i * 0.6, RZ + 0.53), (0, 0, 1), 0.07)
    rbox(p, "Hardware", -0.5, 0.5, -9.2, 8.6, RZ - 0.5, RZ - 0.15, 0.08)
    rbox(p, "Gold", -0.09, 0.09, -9.0, 8.8, RZ - 0.17, RZ - 0.06, 0.03)
    # the muzzle end: an iron nose with a brass collar and two curved guide horns
    for s in (-1, 1):
        pipe(
            p,
            "Hardware",
            [(s * 0.75, 8.6, RZ + 0.2), (s * 1.15, 9.1, RZ + 0.3), (s * 1.1, 9.7, RZ + 0.55)],
            lambda t: 0.24 * (1 - 0.6 * t),
            8,
            4,
        )
        p.ball("Detail", (s * 0.75, 8.95, RZ - 0.1), 0.3, 12)
    rbox(p, "Detail", -1.05, 1.05, 8.45, 9.15, RZ - 0.85, RZ - 0.45, 0.12)
    # hoops that hold the two cheeks together, under the rail
    for y in (-8.6, -5.4, -2.6, 2.6, 5.4, 7.9):
        p.loop(
            "Detail",
            [V3((math.cos(a) * 1.22, y, RZ - 0.12 + math.sin(a) * 0.86)) for a in [D(150 + 240 * i / 14) for i in range(15)]]
            + [V3((0.55, y, RZ - 0.4)), V3((-0.55, y, RZ - 0.4))],
            0.15,
            7,
        )
        for s in (-1, 1):
            p.bolt(frame((s * 1.2, y, RZ - 0.1), (0, s, 0), Z), 0, 0, 0, 0.19, "Gold")
    # tooled leather on the flanks: stitched edges and brass diamonds
    for s in (-1, 1):
        for y0, y1 in ((-8.3, -5.75), (-5.05, -2.95), (2.95, 5.05), (5.75, 7.6)):
            f = face((s * 0.98, (y0 + y1) / 2, RZ - 0.1), Y, Z, (s, 0, 0))
            w = (y1 - y0) / 2
            p.slab("Primary", f, box(-w, -0.44, w, 0.42, 0.18), 0.16, 0.05)
            for k in range(int(w * 2 / 0.3)):
                for h in (-0.33, 0.31):
                    p.slab("Ivory", f @ Matrix.Translation((-w + 0.2 + k * 0.3, h, 0.15)), box(-0.08, -0.025, 0.08, 0.025), 0.04, 0.006)
            for k in (-1, 0, 1):
                c = f @ Matrix.Translation((k * w * 0.56, -0.01, 0.15))
                p.slab("Gold", c, [(-0.3, 0), (0, -0.23), (0.3, 0), (0, 0.23)], 0.08, 0.025)
                p.slab("Red", c @ Matrix.Translation((0, 0, 0.07)), [(-0.13, 0), (0, -0.1), (0.13, 0), (0, 0.1)], 0.06, 0.015)

    # ---- the falcon darts
    def falcon(q, at, d, L, side=X, hooded=False):
        """A steel dart shaped like a stooping falcon: hooked brass beak, eyes, folded blade wings, a fan of tail blades. d is forward."""
        d = V3(d).normalized()
        s = V3(side)
        s = (s - d * s.dot(d)).normalized()
        u = s.cross(d)
        if u.z < 0:
            u = -u
        P = lambda t, x=0, z=0: V3(at) + d * (t * L) + s * (x * L) + u * (z * L)
        spun(q, "Secondary", P(-0.32), P(0.3), [(0, 0.035 * L), (0.2, 0.075 * L), (0.55, 0.115 * L), (0.8, 0.105 * L), (1, 0.075 * L)], 14)
        spun(q, "Gold", P(-0.04), P(0.02), [(0, 0.11 * L), (0.5, 0.126 * L), (1, 0.115 * L)], 14)
        spun(q, "Hardware", P(0.28), P(0.33), [(0, 0.08 * L), (0.5, 0.086 * L), (1, 0.075 * L)], 14)
        # head, brow and hooked beak
        spun(q, "Detail", P(0.32), P(0.43), [(0, 0.068 * L), (0.35, 0.088 * L), (0.75, 0.07 * L), (1, 0.045 * L)], 14)
        q.horn(
            "Gold",
            [P(0.42, 0, 0.005), P(0.485, 0, 0), P(0.53, 0, -0.018), P(0.548, 0, -0.055)],
            [0.046 * L, 0.032 * L, 0.018 * L, 0.003 * L],
            6,
        )
        q.horn("Hardware", [P(0.42, 0, -0.035), P(0.49, 0, -0.038)], [0.022 * L, 0.004 * L], 5)
        for k in (-1, 1):
            q.ball("Red", tuple(P(0.39, k * 0.072, 0.025)), 0.024 * L, 8)
            ringx(q, "Gold", P(0.39, k * 0.068, 0.025), 0.03 * L, 0.008 * L, tuple(s), 10, 4)
            q.horn("Hardware", [P(0.43, k * 0.06, 0.06), P(0.33, k * 0.085, 0.07)], [0.016 * L, 0.006 * L], 5)
            # folded wings: three blades, each longer and lower than the one before, tips crossing behind the tail
            for j, (t0, t1, z0, z1, w, ch) in enumerate(
                (
                    (0.24, -0.3, 0.07, 0.07, 0.115, "Secondary"),
                    (0.2, -0.44, 0.02, 0.05, 0.1, "Detail"),
                    (0.14, -0.56, -0.035, 0.035, 0.085, "Secondary"),
                )
            ):
                x = 0.105 + j * 0.008
                q.bent(
                    ch,
                    [
                        P(t0, k * (x - 0.02), z0),
                        P(t0 - 0.09, k * (x + 0.025), z0 + 0.005),
                        P((t0 + t1) / 2, k * (x + 0.012), (z0 + z1) / 2),
                        P(t1, k * 0.03, z1),
                    ],
                    [w * L * 0.35, w * L, w * L * 0.65, 0.012 * L],
                    0.022 * L,
                    tuple(u),
                    0.02,
                )
            q.horn("Gold", [P(0.25, k * 0.1, 0.1), P(0.16, k * 0.14, 0.095), P(0, k * 0.128, 0.09)], [0.02 * L, 0.024 * L, 0.006 * L], 6)
            q.bent(
                "Detail",
                [P(-0.26, k * 0.02, 0), P(-0.4, k * 0.07, -0.005), P(-0.5, k * 0.11, -0.005)],
                [0.05 * L, 0.07 * L, 0.035 * L],
                0.016 * L,
                tuple(s),
                0.01,
            )
        for i in range(4):
            a = TAU * i / 4 + math.pi / 4
            e = s * math.cos(a) + u * math.sin(a)
            base = P(-0.34)
            q.slab(
                "Red",
                frame(base, d, e),
                [(-0.2 * L, 0.03 * L), (0.07 * L, 0.05 * L), (-0.1 * L, 0.2 * L), (-0.22 * L, 0.2 * L)],
                0.025 * L,
                0.006 * L,
            )
        spun(q, "Detail", P(0.535, 0, -0.012), P(0.64, 0, -0.012), [(0, 0.022 * L), (0.2, 0.018 * L), (1, 0.002 * L)], 8)
        q.bent("Red", [P(-0.27, 0, 0.0), P(-0.4, 0, 0.02), P(-0.53, 0, 0.045)], [0.06 * L, 0.075 * L, 0.035 * L], 0.018 * L, tuple(s), 0.01)
        q.bent(
            "Primary",
            [P(0.3, 0, 0.085), P(0.16, 0, 0.122), P(-0.06, 0, 0.112)],
            [0.03 * L, 0.065 * L, 0.015 * L],
            0.022 * L,
            tuple(s),
            0.01,
        )

    # the waiting darts: a rack above the outer cheek, each in its cradle, nose up
    waits = []
    for i, y in enumerate((-6.9, -4.35, -1.8)):
        d = V3((0, math.cos(D(34)), math.sin(D(34))))
        c = V3((0.85, y, RZ + 2.0))
        falcon(p, c, d, 4.3)
        for t, h in ((-0.2, 0.0), (0.18, 0.0)):
            e = c + d * (t * 4.3)
            base = V3((0.85, e.y + 0.1, RZ + 0.45))
            pipe(p, "Detail", [base, e - V3((0, -0.05, 0.42))], 0.16, 8, 1)
            spun(p, "Gold", base - Zv * 0.1, base + Zv * 0.2, [(0, 0.3), (0.7, 0.3), (1, 0.2)], 10)
            ringx(p, "Gold", e, 0.52, 0.09, tuple(d), 16, 6)
        waits.append(list(c))
    # the front dart in the launch groove, with its shoe and its hood
    FC = V3((0, 4.6, RZ + 1.15))
    falcon(p, FC, (0, 1, 0), 8.0)
    for y in (2.9, 5.2):
        rbox(p, "Hardware", -0.34, 0.34, y - 0.3, y + 0.3, RZ - 0.08, FC.z - 0.55, 0.08)
    HY = FC.y + 0.325 * 8

    def dome(q, ch, prof, lift=0.0, a0=-30, a1=210, n=22, th=0.12, c=FC):
        rings = []
        for y, r in prof:
            out = [
                (math.cos(D(a0 + (a1 - a0) * i / n)) * (r + lift), y, c.z + math.sin(D(a0 + (a1 - a0) * i / n)) * (r + lift))
                for i in range(n + 1)
            ]
            inn = [
                (math.cos(D(a0 + (a1 - a0) * i / n)) * (r + lift - th), y, c.z + math.sin(D(a0 + (a1 - a0) * i / n)) * (r + lift - th))
                for i in range(n, -1, -1)
            ]
            rings.append(out + inn)
        q.loft(ch, F, rings)

    dome(p, "Primary", [(HY - 1.25, 0.9), (HY - 0.9, 1.05), (HY - 0.2, 1.04), (HY + 0.2, 0.86), (HY + 0.42, 0.7)])
    dome(p, "Gold", [(HY - 1.34, 0.93), (HY - 1.12, 0.98)], 0.07)
    dome(p, "Gold", [(HY + 0.32, 0.78), (HY + 0.5, 0.68)], 0.07)
    dome(p, "Accent", [(HY - 0.95, 1.05), (HY - 0.25, 1.06), (HY + 0.2, 0.93)], 0.05, 68, 112, 6)
    for a in (8, 172, 40, 140):
        for y in (HY - 0.82, HY - 0.48, HY - 0.14):
            riv((math.cos(D(a)) * 1.07, y, FC.z + math.sin(D(a)) * 1.07), (math.cos(D(a)), 0, math.sin(D(a))), 0.09)
    for s in (-1, 1):
        f = face((s * 1.05, HY - 0.45, FC.z + 0.02), Y, Z, (s, 0, 0))
        p.slab("Accent", f, [(-0.5, 0), (-0.2, -0.3), (0.3, -0.22), (0.55, 0.05), (0.2, 0.32), (-0.25, 0.28)], 0.1, 0.03)
        p.slab("Gold", f @ Matrix.Translation((0, 0, 0.09)), [(-0.18, 0), (0.03, -0.13), (0.26, 0.02), (0.02, 0.15)], 0.07, 0.02)
        pipe(p, "Red", [(s * 0.95, HY - 1.2, FC.z - 0.25), (s * 1.3, HY - 2.0, FC.z - 0.55), (s * 1.15, HY - 2.9, FC.z - 1.1)], 0.09, 6, 5)
        p.ball("Gold", (s * 1.15, HY - 2.9, FC.z - 1.12), 0.17, 10)
    # the plume: a brass socket and strips of red leather that fall back
    top = V3((0, HY - 0.5, FC.z + 1.05))
    spun(p, "Gold", top - Zv * 0.08, top + Zv * 0.65, [(0, 0.3), (0.3, 0.34), (0.45, 0.2), (0.7, 0.24), (1, 0.3)], 14)
    for i in range(9):
        x = (i - 4) * 0.13
        h = 1.0 - abs(i - 4) * 0.08
        L = 2.3 + 0.5 * ((i * 5) % 3)
        p.bent(
            "Red" if i % 3 else "Primary",
            [
                top + V3((x * 0.3, 0, 0.5)),
                top + V3((x * 1.0, -L * 0.25, 0.55 + h * 0.75)),
                top + V3((x * 1.8, -L * 0.62, 0.5 + h * 0.8)),
                top + V3((x * 2.5, -L, h * 0.45)),
            ],
            [0.14, 0.3, 0.24, 0.03],
            0.05,
            (1, 0, 0),
            0.015,
        )
    # ---- the crank spring catapult at the back: two big springs under the rail, the sled, the windlass and its wheel
    for s in (-1, 1):
        a, c = V3((s * 0.75, -8.7, RZ - 1.25)), V3((s * 0.75, -4.2, RZ - 1.25))
        spring(p, a, c, 0.5, 11, 0.15, "Detail", "Hardware")
        for y in (-8.85, -4.1):
            rbox(p, "Hardware", s * 0.75 - 0.35, s * 0.75 + 0.35, y - 0.2, y + 0.2, RZ - 1.85, RZ - 0.4, 0.1)
    pipe(p, "Gold", [(-0.75, -4.15, RZ - 1.25), (0.75, -4.15, RZ - 1.25)], 0.2, 10, 1)
    rbox(p, "Primary", -0.55, 0.55, -8.4, -7.3, RZ + 0.36, RZ + 0.95, 0.18)
    rbox(p, "Gold", -0.62, 0.62, -7.45, -7.2, RZ + 0.3, RZ + 1.0, 0.06)
    for s in (-1, 1):
        p.horn("Hardware", [(s * 0.3, -7.3, RZ + 0.75), (s * 0.5, -6.75, RZ + 0.8), (s * 0.2, -6.55, RZ + 0.72)], [0.22, 0.17, 0.06], 8)
    DR = V3((0, -9.05, RZ - 0.5))
    spun(p, "Detail", DR - Xv * 1.25, DR + Xv * 1.25, [(0, 0.45), (0.08, 0.6), (0.12, 0.38), (0.88, 0.38), (0.92, 0.6), (1, 0.45)], 16)
    coil(p, "Ivory", DR - Xv * 0.7, DR + Xv * 0.7, 0.46, 8, 0.08)
    pipe(p, "Ivory", [DR + Zv * 0.5, (0, -8.4, RZ + 0.7)], 0.09, 6, 1)

    def cog(x, c, r, n, ch):
        pts = []
        for i in range(n):
            a = TAU * i / n
            for da, k in ((0, 0.8), (0.2, 1), (0.45, 1), (0.65, 0.8)):
                aa = a + da * TAU / n
                pts.append((math.cos(aa) * r * k, math.sin(aa) * r * k))
        p.slab(ch, frame((x, c.y, c.z), Y, Z), pts, 0.24, 0.04)

    cog(1.3, DR, 0.85, 14, "Detail")
    cog(-1.55, DR, 0.85, 14, "Detail")
    WH = V3((2.35, -8.3, RZ - 0.65))
    spun(p, "Hardware", (1.2, -8.3, WH.z), (2.3, -8.3, WH.z), [(0, 0.4), (0.8, 0.34), (1, 0.34)], 12)
    cog(1.56, V3((0, -8.3, WH.z)), 0.6, 10, "Gold")
    ringx(p, "Hardware", WH, 1.35, 0.18, X, 28, 8)
    ringx(p, "Gold", WH + Xv * 0.1, 1.35, 0.07, X, 28, 5)
    for i in range(5):
        a = TAU * i / 5 + 0.5
        e = V3((0, math.cos(a), math.sin(a)))
        pipe(p, "Detail", [WH, WH + e * 1.3], 0.12, 6, 1)
        spun(p, "Primary", WH + e * 1.35, WH + e * 1.35 + Xv * 0.55, [(0, 0.14), (0.3, 0.2), (0.8, 0.2), (1, 0.1)], 8)
    spun(p, "Gold", WH - Xv * 0.15, WH + Xv * 0.35, [(0, 0.4), (0.7, 0.4), (1, 0.22)], 8)
    # ---- the brazier under the rail: an iron basket of coals
    BC = V3((0.35, 0.15, -2.75))

    def hring(q, ch, z, rx, ry, r=0.13, c=BC):
        q.loop(ch, [V3((c.x + math.cos(TAU * i / 24) * rx, c.y + math.sin(TAU * i / 24) * ry, z)) for i in range(24)], r, 6)

    for z, k in ((-3.72, 0.62), (-3.2, 0.9), (-2.45, 1.06), (-1.85, 1.14)):
        hring(p, "Hardware" if z > -3.5 else "Detail", z, 1.45 * k, 1.95 * k, 0.12 if k < 1.1 else 0.18)
    hring(p, "Gold", -1.68, 1.68, 2.26, 0.09)
    for i in range(14):
        a = TAU * (i + 0.5) / 14
        pt = lambda z, k: V3((BC.x + math.cos(a) * 1.45 * k, BC.y + math.sin(a) * 1.95 * k, z))
        pipe(p, "Hardware", [pt(-3.8, 0.4), pt(-3.72, 0.66), pt(-3.2, 0.93), pt(-2.45, 1.09), pt(-1.85, 1.16), pt(-1.5, 1.22)], 0.1, 6, 3)
        spun(p, "Gold", pt(-1.55, 1.21), pt(-1.1, 1.3), [(0, 0.14), (0.3, 0.19), (1, 0.02)], 6)
    p.loft(
        "Hardware",
        F,
        [
            [(BC.x + math.cos(TAU * i / 24) * 1.45 * k, BC.y + math.sin(TAU * i / 24) * 1.95 * k, z) for i in range(24)]
            for z, k in ((-3.9, 0.3), (-3.78, 0.66), (-3.62, 0.7))
        ],
    )
    for y in (-1.55, 1.85):
        for s in (-1, 1):
            pipe(p, "Detail", [(BC.x + s * 1.3, y, -1.9), (BC.x + s * 1.05, y, -1.2), (s * 0.9, y, RZ - 0.5)], 0.13, 6, 3)
    # the coals: dark lumps with glowing ones between them, heaped
    co = b.node("coals", tuple(BC), None, 0.0)
    for i in range(58):
        a = rr.uniform(0, TAU)
        k = math.sqrt(rr.random())
        h = 1 - k * k
        c = (math.cos(a) * k * 1.22, math.sin(a) * k * 1.68, -0.55 + rr.uniform(-0.12, 0.3) + h * 0.8)
        s = rr.uniform(0.25, 0.46)
        rock(co, F, c, (s, s, s * 0.8), i + 3, "Glow" if i % 9 < 4 else "Rock", 2)
    rock(co, F, (0, 0, -0.6), (1.15, 1.55, 0.5), 99, "Glow", 3)
    b.spots["coals"] = [BC.x, BC.y, BC.z]
    # a kettle hook and pipes: a bellows that fans the coals
    bf = frame((BC.x - 0.2, 2.55, -2.75), X, Z)
    for k in range(5):
        w = 0.95 - (k % 2) * 0.28
        p.slab(
            "Primary" if k % 2 == 0 else "Accent",
            frame((BC.x - 0.2, 2.55 + k * 0.26, -2.75), Z, X),
            box(-w * 0.8, -w, w * 0.8, w, 0.3),
            0.24,
            0.05,
        )
    for y in (2.4, 3.9):
        p.slab("Detail", frame((BC.x - 0.2, y, -2.75), Z, X), box(-0.85, -1.05, 0.85, 1.05, 0.35), 0.18, 0.05)
    spun(p, "Gold", (BC.x - 0.2, 2.45, -2.75), (BC.x - 0.2, 1.9, -2.75), [(0, 0.32), (0.6, 0.2), (1, 0.16)], 10)
    pipe(p, "Gold", [(BC.x - 0.2, 3.95, -2.75), (BC.x - 0.2, 4.4, -2.0), (0.6, 4.5, RZ - 0.5)], 0.14, 8, 4)

    # ---- bells on jesses: two bunches that sway, and leather straps
    def bell(q, c, r=0.34):
        c = V3(c)
        spun(
            q,
            "Gold",
            c - Zv * r * 1.1,
            c + Zv * r * 0.9,
            [(0, r * 1.15), (0.12, r * 1.22), (0.3, r * 0.95), (0.7, r * 0.85), (0.9, r * 0.55), (1, r * 0.15)],
            14,
        )
        ringx(q, "Gold", c + Zv * r * 1.05, r * 0.28, r * 0.09, Y, 10, 4)
        q.ball("Hardware", tuple(c - Zv * r * 1.25), r * 0.25, 8)
        ringx(q, "Accent", c - Zv * r * 0.25, r * 0.93, r * 0.09, Z, 14, 4)

    for name, at in (("bellA", (1.3, 5.5, RZ - 0.55)), ("bellB", (1.3, -3.4, RZ - 0.55))):
        q = b.node(name, at, None, 0.02)
        ringx(q, "Gold", (0, 0, 0), 0.24, 0.07, Y, 12, 5)
        for k, (dx, dy, dz) in enumerate(((0.55, -0.45, -1.45), (0.3, 0.5, -2.05), (0.75, 0.2, -0.95))):
            q.bent(
                "Accent" if k == 1 else "Primary",
                [(0, 0, 0), (dx * 0.5, dy * 0.3, dz * 0.35), (dx * 0.9, dy * 0.8, dz * 0.75), (dx, dy, dz + 0.42)],
                [0.2, 0.22, 0.2, 0.14],
                0.06,
                (0, 1, 0),
                0.015,
            )
            bell(q, (dx, dy, dz), 0.36 - k * 0.02)
        spun(p, "Hardware", (0.9, at[1], at[2]), (1.3, at[1], at[2]), [(0, 0.25), (0.6, 0.22), (1, 0.14)], 10)
    # ---- the spyglass on its swivel: the eye
    SW = V3((2.45, 0.9, RZ - 0.2))
    spun(p, "Hardware", (1.0, SW.y, SW.z - 0.75), (2.45, SW.y, SW.z - 0.75), [(0, 0.38), (0.8, 0.34), (1, 0.42)], 12)
    spun(p, "Gold", (SW.x, SW.y, SW.z - 1.0), (SW.x, SW.y, SW.z - 0.55), [(0, 0.42), (0.6, 0.52), (1, 0.48)], 16)
    e = b.node("eye", tuple(SW), None, 0.03)
    spun(e, "Gold", (0, 0, -0.6), (0, 0, -0.25), [(0, 0.24), (1, 0.3)], 12)
    for s in (-1, 1):
        e.bent(
            "Gold",
            [(0, 0, -0.35), (s * 0.55, 0, -0.3), (s * 0.72, 0, 0.2), (s * 0.66, 0, 0.55)],
            [0.45, 0.4, 0.36, 0.3],
            0.14,
            (0, 1, 0),
            0.03,
        )
        spun(e, "Hardware", (s * 0.55, 0, 0.48), (s * 0.9, 0, 0.48), [(0, 0.22), (0.6, 0.22), (1, 0.12)], 8)

    def seg(y0, y1, r, ch="Gold"):
        spun(e, ch, (0, y0, 0.48), (0, y1, 0.48), [(0, r * 0.9), (0.06, r), (0.94, r), (1, r * 0.9)], 24)

    seg(-2.2, -1.85, 0.28, "Hardware")
    seg(-1.9, -0.7, 0.34)
    seg(-0.75, 0.55, 0.46, "Primary")
    seg(0.5, 1.6, 0.56)
    seg(1.55, 2.15, 0.7)
    for y, r in ((-1.9, 0.42), (-0.75, 0.54), (0.5, 0.64), (1.5, 0.76), (2.08, 0.8)):
        spun(e, "Gold", (0, y - 0.07, 0.48), (0, y + 0.12, 0.48), [(0, r - 0.08), (0.3, r), (0.7, r), (1, r - 0.08)], 24)
    tube(e, "Hardware", [(2.15, 0.55), (2.15, 0.74), (2.35, 0.72), (2.35, 0.55)], 24, Matrix.Translation((0, 0, 0.48)))
    e.turned("Ivory", (0, 2.14, 0.48), (0, 2.34, 0.48), [(0, 0.56), (0.6, 0.42), (1, 0.12)], 24)
    b.spots["eye"] = [SW.x, SW.y + 2.5, SW.z + 0.48]
    # ---- the mount and the armor on the inner side
    rbox(p, "Primary", -1.55, -0.95, -4.6, 1.2, -1.55, 0.9, 0.45)
    rbox(p, "Gold", -1.68, -1.5, -4.1, 0.7, -1.15, -0.9, 0.05)
    rbox(p, "Gold", -1.68, -1.5, -4.1, 0.7, 0.3, 0.55, 0.05)
    for y in (-4.1, -2.9, -0.5, 0.7):
        for z in (-1.2, 0.55):
            p.bolt(frame((-1.56, y, z), (0, -1, 0), Z), 0, 0, 0, 0.16, "Detail")
    lug(p, (-3.6, -1.7, -0.35), (-1.45, -1.7, -0.35), 1.45)
    b.shine = dict(
        Primary=(0.1, 0.55),
        Secondary=(0.85, 0.26),
        Accent=(0.1, 0.6),
        Hardware=(0.55, 0.45),
        Detail=(0.85, 0.34),
        Gold=(0.9, 0.28),
        Red=(0.15, 0.45),
        Ivory=(0, 0.5),
        Rock=(0.2, 0.8),
    )
    chips(p, 24, 6, "Primary", 0.7)
    return b
