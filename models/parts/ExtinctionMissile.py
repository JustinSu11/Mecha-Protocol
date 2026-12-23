"""Extinction missile, "No Escape". (Reaper). A burning gas crater is the silo. The missile hangs over it from a scythe strongback, and the crater's own armor floats off the rim. The mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Extinction"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (3.7, 12, 0)
PAINTS = dict(
    Primary="#1b1d22",
    Secondary="#474e57",
    Accent="#9ea4a6",
    Hardware="#0d0e11",
    Detail="#c2c5c4",
    Ivory="#e3dcc6",
    Rock="#5c4a46",
    Copper="#5d6568",
)
# The two sets of floating slabs breathe in the game. The dark paints share a mesh, so that the silver and the bone stay.
MESHES = {
    "Hardware.HaloA": [("slabA", None)],
    "Hardware.HaloB": [("slabB", None)],
    "Primary": [("*", ("Primary", "Hardware", "Rock"))],
    "Secondary": [("*", ("Secondary", "Copper"))],
    "Detail": [("*", ("Detail", "Accent", "Ivory"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#46e678"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000
# Where each tongue of fire stands, so that it can be bright at its root and dark at its tip.
ROOTS = []


def _fire(at):
    far, long = min(((at - root).length, long) for root, long in ROOTS)
    # Everything else that glows, such as the bands of the missile, stays as bright as it is.
    way = 1 - far / long if far < long * 1.1 else 0.75
    return [(0.03, 0.22, 0.1), (0.1, 0.55, 0.24), (0.22, 0.95, 0.42), (0.7, 1.0, 0.78)], way


SHADES = {"Glow": lit(GLOW, _fire)}


def build():

    b = Remake("ExtinctionMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(11)
    p.bevel = 0
    V3 = lambda x, y, z: Vector((x, y, z))
    CY, AY, AZ, MX = -1.2, 6.5, 4.55, 3.7

    def E(a, k, x):
        return V3(x, CY + AY * k * math.cos(a), AZ * k * math.sin(a))

    def seg(q, ch, a0, a1, k0, k1, x0, x1, j=0.0, c=0.16, seed=0):
        """A broken block of a ring around the crater: from angle a0 to a1, radius k0 to k1, depth x0 to x1."""
        d = random.Random(seed)
        J = lambda s: d.uniform(-j, j) * s
        pts = [
            (a0, k0 + J(0.5)),
            (a0 + J(0.3), k1 + J(1)),
            ((a0 + a1) / 2 + J(0.6), k1 + 0.02 + J(1.2)),
            (a1 + J(0.3), k1 + J(1)),
            (a1, k0 + J(0.5)),
            ((a0 + a1) / 2 + J(0.5), k0 + J(0.8)),
        ]
        am = (a0 + a1) / 2
        km = (k0 + k1) / 2
        xs = [J(2.2) for _ in pts]

        def ring_(x, s, w):
            return [tuple(E(am + (a - am) * s, km + (k - km) * s, x + xs[i] * w)) for i, (a, k) in enumerate(pts)]

        q.loft(ch, F, [ring_(x0, 0.9, 0), ring_(x0 + c, 1, 0), ring_(x1 - c, 1, 1), ring_(x1, 0.86, 1)])

    def spl(a, k):
        return E(a, k, 0)

    # ---- the crater: a bowl of iron outside, and three terraces of black rock inside
    N = 22

    def dome(x):
        return 0

    for i in range(N):
        a0, a1 = TAU * i / N, TAU * (i + 1) / N - 0.025
        seg(p, "Rock", a0, a1, 0.78, 1.0, -1.7, 0.35, 0.055, seed=i)  # upper wall
        seg(p, "Rock", a0 + 0.14, a1 + 0.14, 0.55, 0.83, -3.0, -1.1, 0.06, seed=100 + i)  # middle terrace
        seg(p, "Rock", a0 + 0.05, a1 + 0.05, 0.27, 0.61, -4.0, -2.4, 0.06, seed=200 + i)  # lower terrace
    for i in range(9):
        a0 = TAU * i / 9 + 0.2
        seg(p, "Rock", a0, a0 + TAU / 9 - 0.07, 0.03, 0.31, -4.6, -3.55, 0.03, seed=300 + i)
    # loose stones on the ledges
    for i in range(34):
        a = rr.uniform(0, TAU)
        k, x = rr.choice(((0.9, 0.42), (0.69, -1.05), (0.43, -2.35)))
        s = rr.uniform(0.35, 0.72)
        rock(
            p,
            Matrix.Translation(E(a, k + rr.uniform(-0.06, 0.06), x)) @ Matrix.Rotation(rr.uniform(0, 6), 4, (0.4, 0.7, 0.2)),
            (0, 0, 0),
            (s, s * 1.4, s),
            i,
            "Rock",
            1,
        )
    # rock strata: thin ledges of paler stone that show the layers
    for k, x, ch in ((0.80, -0.55, "Copper"), (0.575, -2.0, "Secondary"), (0.30, -3.25, "Copper")):
        for i in range(14):
            a0 = TAU * i / 14 + k * 3
            L = rr.uniform(0.18, 0.36)
            pipe(p, ch, [E(a0 + L * u / 3, k - 0.012 + rr.uniform(-0.01, 0.01), x + rr.uniform(-0.1, 0.1)) for u in range(4)], 0.11, 5, 1)
    # the floor: a burner vent with an iron grate and cracks full of light
    g_ = b.node("core")

    def cr(a, k, x):
        return E(a, k, x)

    for i in range(7):
        a = TAU * i / 7 + 0.3
        pts = [
            cr(a, 0.03, -3.45),
            cr(a + rr.uniform(-0.3, 0.3), 0.12, -3.42),
            cr(a + rr.uniform(-0.3, 0.3), 0.21, -3.5),
            cr(a + rr.uniform(-0.2, 0.2), 0.30, -3.75),
        ]
        pipe(g_, "Glow", pts, lambda t: 0.26 * (1 - t) + 0.05, 5, 1)
    for k, x in ((0.135, -3.36),):
        pipe(p, "Hardware", [E(TAU * i / 28, k, x) for i in range(29)], 0.24, 8, 1)
        for i in range(8):
            a = TAU * i / 8
            pipe(p, "Secondary", [E(a, 0.02, -3.2), E(a, 0.07, -3.12), E(a, 0.14, -3.3)], 0.13, 6, 1)
            p.ball("Detail", E(a, 0.14, -3.12), 0.17, 8)
    # burner nozzles in the walls: the flames start here
    burn = []
    g_fire = b.node("fire")
    ROOTS.clear()
    for k, x, n, off in ((0.775, -1.0, 15, 0.1), (0.55, -2.35, 11, 0.4), (0.29, -3.2, 7, 0.2)):
        for i in range(n):
            a = TAU * (i + off) / n
            c = E(a, k, x)
            inw = (E(a, k - 0.09, x) - c).normalized()
            spun(
                p,
                "Secondary",
                c - inw * 0.25,
                c + inw * 0.12 + V3(0.3, 0, 0),
                [(0, 0.2), (0.5, 0.34), (0.8, 0.34), (0.85, 0.24), (1, 0.3)],
                10,
            )
            burn.append([*(c + inw * 0.12 + V3(0.3, 0, 0)), *inw, k])
            # a tongue of fire stands on every other burner and leans up and out of the pit
            if i % 2 == 0 or k < 0.6:
                root = c + inw * 0.3 + V3(0.45, 0, 0)
                long = 2.5 + 0.4 * ((i * 3) % 4)
                lean = V3(0.42, 0, 0.85) + inw * 0.3
                lean.normalize()
                side = lean.cross(V3(1, 0, 0)).normalized() * (0.3 if i % 4 else -0.3)
                ROOTS.append((root, long))
                g_fire.horn(
                    "Glow",
                    [root, root + lean * long * 0.35 + side, root + lean * long * 0.7 - side * 0.4, root + lean * long + side * 0.3],
                    [0.48, 0.46, 0.25, 0.02],
                    5,
                )
    rim_ = []
    for i in range(18):
        a = TAU * (i + 0.5) / 18
        c = E(a, 1.07, -0.1)
        outw = (E(a, 1.2, -0.1) - c).normalized()
        spun(p, "Secondary", c - outw * 0.2, c + outw * 0.2, [(0, 0.22), (0.5, 0.34), (1, 0.24)], 8)
        rim_.append([*(c + outw * 0.2), *outw, a])
    b.spots["rim"] = rim_
    b.spots["burn"] = burn
    # ---- the rim: heavy iron plates, bolted, with teeth and lugs
    M = 14
    for i in range(M):
        a0, a1 = TAU * i / M + 0.045, TAU * (i + 1) / M - 0.045
        if i % 2:
            seg(p, "Rock", a0 - 0.06, a1 + 0.06, 0.93, 1.11, -0.5, 0.9, 0.075, 0.22, seed=40 + i)
            for k in range(3):
                a = a0 + (a1 - a0) * (0.15 + 0.35 * k)
                h = rr.uniform(0.5, 0.95)
                rock(
                    p,
                    Matrix.Translation(E(a, 1.0 + rr.uniform(-0.04, 0.05), 0.8)) @ Matrix.Rotation(rr.uniform(0, 6), 4, (0.3, 0.2, 0.9)),
                    (0, 0, 0),
                    (h, h * 0.8, h * 1.1),
                    60 + i * 3 + k,
                    "Rock",
                    1,
                )
            continue
        seg(p, "Secondary", a0, a1, 0.965, 1.085, -0.1, 0.85, 0, 0.14)
        seg(p, "Hardware", a0 + 0.05, a1 - 0.05, 0.99, 1.055, 0.82, 1.06, 0, 0.07)
        for u in (0.17, 0.5, 0.83):
            a = a0 + (a1 - a0) * u
            c = E(a, 1.022, 1.04)
            p.bolt(face(c, (0, -math.sin(a), math.cos(a)), (0, math.cos(a), math.sin(a)), X), 0, 0, 0, 0.17)
        am = (a0 + a1) / 2
        for u in (-0.09, 0.09):  # two teeth point into the pit
            p.horn("Accent", [E(am + u, 0.99, 0.75), E(am + u, 0.93, 1.0), E(am + u, 0.885, 0.86)], [0.19, 0.13, 0.03], 4)
        am = TAU * i / M
        p.horn("Accent", [E(am, 0.95, 0.45), E(am, 1.03, 1.15), E(am, 1.11, 0.4)], [0.16, 0.2, 0.16], 6)
    # the iron bowl outside: ribs, two rings and plates, so it reads as a made silo from behind
    prof = [(1.02, -0.15), (0.99, -1.3), (0.86, -2.8), (0.66, -4.0), (0.42, -4.85), (0.2, -5.2)]
    for i in range(16):
        a = TAU * i / 16 + 0.1
        pipe(p, "Secondary", [E(a, k + 0.015, x - 0.08) for k, x in prof], 0.26, 6, 2)
        for k, x in (prof[1], prof[3]):
            p.ball("Detail", E(a, k + 0.06, x - 0.12), 0.2, 8)
    for (k0, x0), (k1, x1) in zip(prof, prof[1:]):
        p.loft(
            "Primary",
            F,
            [
                [tuple(E(TAU * i / 40, k, x)) for i in range(40)]
                for k, x in ((k0, x0), (k1, x1), (k1 - 0.03, x1 + 0.15), (k0 - 0.03, x0 + 0.15))
            ],
            False,
        )
    for k, x in ((0.99, -1.35), (0.72, -3.85)):
        pipe(p, "Accent", [E(TAU * i / 40, k + 0.02, x) for i in range(41)], 0.2, 8, 1)
    spun(p, "Hardware", E(0, 0, -5.55), E(0, 0, -4.9), [(0, 2.2), (0.6, 2.5), (1, 1.8)], 28)
    # gas mains around the outside, with collars, valves and wheels
    for s in (1, -1):
        pts = [E(s * a, 1.0, -2.15) for a in [0.35 + 2.45 * i / 10 for i in range(11)]]
        pipe(p, "Copper", pts, 0.42, 9, 2)
        for i in (1, 4, 7, 9):
            d = (pts[i + 1] - pts[i - 1]).normalized()
            spun(p, "Accent", pts[i] - d * 0.22, pts[i] + d * 0.22, [(0, 0.48), (0.2, 0.6), (0.8, 0.6), (1, 0.48)], 12)
        fitting(p, pts[0], pts[0] - pts[1], 0.34, "Accent")
        fitting(p, pts[-1], pts[-1] - pts[-2], 0.34, "Accent")
        v = pts[5]
        n = (v - E(0, 0, -2.15)).normalized()
        spun(p, "Hardware", v, v + n * 0.75, [(0, 0.22), (1, 0.2)], 8)
        p.loop(
            "Ivory",
            [
                v + n * 0.8 + (V3(1, 0, 0) * math.cos(t) + n.cross(V3(1, 0, 0)) * math.sin(t)) * 0.62
                for t in [TAU * j / 14 for j in range(14)]
            ],
            0.11,
            6,
        )
        for t in (0, TAU / 3, TAU * 2 / 3):
            o = V3(1, 0, 0) * math.cos(t) + n.cross(V3(1, 0, 0)) * math.sin(t)
            pipe(p, "Ivory", [v + n * 0.8, v + n * 0.8 + o * 0.62], 0.07, 5, 1)
        braid(p, [E(s * 1.6, 1.0, -2.1), E(s * 1.75, 1.12, -1.3), E(s * 1.95, 1.09, -0.5), E(s * 2.05, 0.99, 0.2)], 0.22, "Accent")
    # ---- the bearing on the mech's side
    lug(p, (-7.6, -1.6, 0), (-5.3, -1.6, 0), 2.6)
    # ---- the strongback: a dark steel spine over the pit, on four crooked legs from the rim
    for z in (-0.75, 0.75):
        pipe(p, "Secondary", [(1.35, -9.0, z), (1.35, 4.6, z)], 0.3, 8, 1)
    for i in range(11):
        y = -8.4 + 1.25 * i
        pipe(p, "Hardware", [(1.35, y, -0.75), (1.35, y + 0.62, 0.75)], 0.15, 5, 1)
        pipe(p, "Accent", [(1.35, y + 0.62, 0.75), (1.35, y + 1.25, -0.75)], 0.13, 5, 1)
    for y, k in ((-6.2, 1), (2.6, -1)):
        for s in (1, -1):
            foot = E((math.pi - 0.9 if y < CY else 0.9) * s, 1.0, 0.8)
            leg = [V3(1.3, y, s * 1.0), V3(2.0, y - k * 0.2, s * 2.9), foot]
            pipe(p, "Secondary", leg, 0.34, 8, 3)
            p.piston(foot + V3(0, k * 0.9, 0), V3(1.4, y + k * 0.9, s * 1.1), 0.26, 0.45)
            spun(p, "Accent", foot + V3(-0.4, 0, 0), foot + V3(0.45, 0, 0), [(0, 0.6), (0.3, 0.72), (0.7, 0.72), (1, 0.4)], 8)
        # the clamp around the missile, open in front
        m = Matrix.Translation((MX, 0, 0))
        hoop(p, "Secondary", y - 0.45, y + 0.45, 1.5, 1.98, 0.14, 32, m)
        hoop(p, "Accent", y - 0.62, y - 0.42, 1.55, 2.12, 0.05, 32, m)
        hoop(p, "Accent", y + 0.42, y + 0.62, 1.55, 2.12, 0.05, 32, m)
        for i in range(10):
            e, t = E2(TAU * i / 10)
            p.bolt(face(e * 1.98 + V3(MX, y, 0), t, yv(1), e), 0, 0, 0, 0.15)
        p.slab("Hardware", frame((1.2, y - 0.5, 0), Y, Z), box(0, -0.9, 1.0, 0.9, 0.2), 1.0, 0.12)
    # the yoke at the tail: the pivot of the two scythes
    spun(
        p,
        "Hardware",
        (1.9, -7.2, -3.2),
        (1.9, -7.2, 3.2),
        [(0, 0.5), (0.05, 0.85), (0.2, 0.85), (0.22, 0.55), (0.78, 0.55), (0.8, 0.85), (0.95, 0.85), (1, 0.5)],
        20,
    )
    spun(p, "Accent", (1.9, -7.2, -3.45), (1.9, -7.2, -3.15), [(0, 0.5), (1, 0.42)], 8)
    spun(p, "Accent", (1.9, -7.2, 3.15), (1.9, -7.2, 3.45), [(0, 0.42), (1, 0.5)], 8)
    p.slab("Secondary", frame((1.0, -7.9, 0), Y, Z), box(0, -1.4, 1.4, 1.4, 0.35), 0.7, 0.14)
    # ---- the scythe: a snath from the yoke, and one long hooked blade that reaches over the missile
    pipe(p, "Secondary", [(1.9, -7.2, 2.6), (2.1, -8.3, 4.2), (2.4, -8.3, 5.6), (2.6, -7.2, 6.35)], 0.46, 9, 3)
    for z in (3.5, 4.3):
        spun(p, "Ivory", (2.03, -7.95, z - 0.28), (2.13, -8.15, z + 0.28), [(0, 0.5), (0.2, 0.62), (0.8, 0.62), (1, 0.5)], 12)
    spine = [(-8.0, 6.2), (-5.0, 6.65), (-1.2, 6.7), (2.4, 6.35), (5.4, 5.4), (7.8, 3.9), (9.4, 1.9)]
    edge = [(-7.0, 5.0), (-4.6, 5.45), (-1.4, 5.55), (1.7, 5.1), (4.5, 4.2), (7.2, 3.0), (9.4, 1.9)]
    Q = lambda y, z, x=2.6: V3(x + 0.05 * (y + 7), y, z)

    def plate(q, ch, pts, th):
        q.loft(ch, F, [[tuple(Q(y, z, 2.6 - th)) for y, z in pts], [tuple(Q(y, z, 2.6 + th)) for y, z in pts]])

    mid = lambda u, v, k: (u[0] + (v[0] - u[0]) * k, u[1] + (v[1] - u[1]) * k)
    for i in range(6):
        a, c, d, e = spine[i], mid(spine[i], spine[i + 1], 0.95), mid(edge[i], edge[i + 1], 0.95 if i < 5 else 1), edge[i]
        plate(p, "Secondary", [a, c, mid(c, d, 0.62), mid(a, e, 0.62)], 0.24)
        plate(p, "Detail", [mid(a, e, 0.66), mid(c, d, 0.66), d, e], 0.1)
        pipe(p, "Hardware", [Q(*a, 2.9), Q(*c, 2.9)], 0.27, 6, 1)
        for u in (0.25, 0.7):
            y, z = mid(mid(spine[i], spine[i + 1], u), mid(edge[i], edge[i + 1], u), 0.33)
            p.bolt(face(Q(y, z, 2.86), Y, (0, 0, 1), X), 0, 0, 0, 0.16)
        y, z = mid(mid(a, c, 0.5), mid(e, d, 0.5), 0.42)
        p.slab("Hardware", frame(Q(y, z, 2.82), Y, Z), box(-0.6, -0.12, 0.6, 0.12, 0.06), 0.1, 0.02)
    for i in (1, 2, 3, 4):
        y, z = spine[i]
        p.horn("Ivory", [Q(y, z - 0.1), Q(y - 0.35, z + 0.1), Q(y - 1.0, z + 0.14)], [0.24, 0.15, 0.02], 5)
    # the butt spur below: the other end of the snath
    pipe(p, "Secondary", [(1.9, -7.2, -2.6), (2.1, -8.4, -4.0), (2.4, -8.3, -5.4)], 0.46, 9, 3)
    p.horn("Detail", [(2.4, -8.3, -5.2), (2.5, -8.7, -6.2), (2.6, -10.2, -6.9)], [0.7, 0.42, 0.03], 6)
    p.horn("Secondary", [(2.4, -8.3, -5.3), (2.55, -6.6, -6.4), (2.7, -4.2, -6.6)], [0.6, 0.36, 0.03], 6)
    spun(p, "Ivory", (2.2, -8.4, -4.6), (2.35, -8.34, -5.4), [(0, 0.55), (0.2, 0.68), (0.8, 0.68), (1, 0.55)], 12)

    # ---- the missile: black body, bone fins, silver bands
    def lathe(q, ch, prof, sides=32):
        q.loft(
            ch,
            F,
            [[(MX + math.cos(TAU * i / sides) * r * 1.08, y, math.sin(TAU * i / sides) * r * 1.08) for i in range(sides)] for y, r in prof],
            True,
        )

    lathe(p, "Primary", [(-10.6, 1.05), (-10.1, 1.38), (6.8, 1.45), (7.6, 1.38)])
    lathe(p, "Ivory", [(7.55, 1.44), (8.7, 1.3), (9.9, 0.98), (10.9, 0.62)])
    lathe(p, "Accent", [(10.85, 0.66), (11.6, 0.34), (12.0, 0.03)], 14)
    for y, ch, w in (
        (-9.7, "Accent", 0.4),
        (-7.7, "Secondary", 0.25),
        (-4.2, "Accent", 0.25),
        (-0.3, "Ivory", 0.55),
        (0.55, "Accent", 0.18),
        (4.3, "Accent", 0.3),
        (6.9, "Secondary", 0.5),
    ):
        hoop(p, ch, y, y + w, 1.3, 1.58, 0.06, 32, Matrix.Translation((MX, 0, 0)))
    for y in (-8.9, -3.6, 1.2, 5.0, 6.4):
        for i in range(14):
            e, t = E2(TAU * (i + 0.5) / 14)
            p.rivet(face(e * 1.44 + V3(MX, y, 0), yv(1), t, e), 0, 0, 0, 0.1)
    # raceway along the side, hatches, and the reaper's tally marks
    for a in (0.62, -0.62):
        e, t = E2(a)
        o = V3(MX, 0, 0) + e * 1.5
        pipe(p, "Secondary", [o + yv(-9.0), o + yv(6.6)], 0.17, 6, 1)
        for y in (-8, -5, -2.2, 2.0, 5.6):
            spun(p, "Detail", o + yv(y - 0.18), o + yv(y + 0.18), [(0, 0.24), (1, 0.24)], 8)
    for y0, y1 in ((-3.5, -1.0), (1.4, 3.6)):
        fr = face((MX + 1.42, (y0 + y1) / 2, 0), Y, Z, X)
        p.slab("Secondary", fr, box(-(y1 - y0) / 2, -0.55, (y1 - y0) / 2, 0.55, 0.3), 0.14, 0.05)
        for u in (-1, 1):
            for v in (-1, 1):
                p.rivet(fr, u * ((y1 - y0) / 2 - 0.22), v * 0.34, 0.14, 0.09)
        for i in range(4):
            p.slab("Ivory", frame((MX + 1.54, y0 + 0.45 + i * 0.42, -0.3), Y, Z), box(0, 0, 0.14, 0.6, 0.03), 0.06, 0.01)
    g2 = b.node("eye")
    hoop(g2, "Glow", 7.25, 7.5, 1.3, 1.53, 0.03, 32, Matrix.Translation((MX, 0, 0)))
    for y in (-7.0, 4.9):
        hoop(g2, "Glow", y, y + 0.13, 1.35, 1.49, 0.02, 32, Matrix.Translation((MX, 0, 0)))
    # the motor bell
    lathe(p, "Hardware", [(-11.7, 1.05), (-11.3, 0.8), (-10.55, 1.12)], 24)
    hoop(p, "Accent", -11.85, -11.55, 0.75, 1.12, 0.06, 24, Matrix.Translation((MX, 0, 0)))

    def fin(y0, shape, ang, ch="Ivory", th=0.2):
        e, t = E2(ang)
        o = V3(MX, 0, 0)
        ring_ = lambda k, s: [tuple(o + e * r + yv(y) + t * th * s) for y, r in shape]
        p.loft(ch, F, [ring_(0, -0.5), ring_(0, 0.5)])
        return e, t, o

    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        e, t, o = fin(0, [(-6.0, 1.35), (-9.6, 4.5), (-11.9, 4.75), (-10.9, 3.0), (-11.4, 2.6), (-10.3, 1.35)], a)
        pipe(p, "Secondary", [o + e * 1.4 + yv(-5.9), o + e * 4.55 + yv(-9.6), o + e * 4.8 + yv(-11.9)], 0.18, 6, 1)
        for y1, y2, r2 in ((-7.6, -10.2, 3.9), (-8.8, -10.6, 2.8)):
            pipe(p, "Accent", [o + e * 1.45 + yv(y1) + t * 0.14, o + e * r2 + yv(y2) + t * 0.14], 0.09, 5, 1)
            pipe(p, "Accent", [o + e * 1.45 + yv(y1) - t * 0.14, o + e * r2 + yv(y2) - t * 0.14], 0.09, 5, 1)
        fin(0, [(7.0, 1.35), (5.4, 2.7), (4.6, 2.75), (5.0, 1.35)], a, "Ivory", 0.16)
        pipe(p, "Secondary", [o + e * 1.4 + yv(7.05), o + e * 2.75 + yv(5.4), o + e * 2.8 + yv(4.6)], 0.1, 5, 1)
        fin(0, [(1.6, 1.35), (0.2, 2.05), (-3.4, 2.05), (-3.9, 1.35)], a, "Secondary", 0.14)
    # ---- the crater's own armor floats off the rim: slabs of rock with iron faces, green light on their torn sides
    nodes = [b.node("slabA", (0, CY, 0)), b.node("slabB", (0, CY, 0))]

    def rel(v):
        return v - V3(0, CY, 0)

    # The light on the torn sides stays still, because only one mesh glows. The slabs move too little to leave it.
    light = b.node("slabLight", (0, CY, 0))
    for i, (a, wide, out) in enumerate(
        (
            (0.05, 0.25, 1.30),
            (0.62, 0.2, 1.27),
            (2.5, 0.2, 1.27),
            (3.1, 0.26, 1.30),
            (3.72, 0.22, 1.34),
            (4.28, 0.24, 1.38),
            (4.87, 0.22, 1.34),
            (5.66, 0.23, 1.34),
            (1.25, 0.17, 1.2),
            (1.95, 0.17, 1.2),
        )
    ):
        q = nodes[i % 2]
        L = wide
        x = -0.4 + (0.45 if i % 2 else -0.45)
        o = out - 1.19

        def sl(ch, a0, a1, k0, k1, x0, x1, j, c, seed):
            d = random.Random(seed)
            J = lambda s: d.uniform(-j, j) * s
            pts = [
                (a0, k0 + J(0.5)),
                (a0 + J(0.5), k1 + J(0.7)),
                ((a0 + a1) / 2 + J(1), k1 + J(0.9)),
                (a1 + J(0.5), k1 + J(0.7)),
                (a1, k0 + J(0.5)),
                ((a0 + a1) / 2 + J(0.9), k0 + J(1)),
            ]
            am, km = (a0 + a1) / 2, (k0 + k1) / 2
            xs = [J(3) for _ in pts]
            q.loft(
                ch,
                F,
                [
                    [tuple(rel(E(am + (u - am) * s, km + (k - km) * s, xx + xs[n] * w))) for n, (u, k) in enumerate(pts)]
                    for xx, s, w in ((x0, 0.85, 1), (x0 + c, 1, 0.4), (x1 - c, 1, 0.4), (x1, 0.85, 1))
                ],
            )

        sl("Rock", a - L, a + L, 1.13 + o, 1.37 + o, x - 0.85, x + 0.7, 0.035, 0.25, 500 + i)
        sl("Secondary", a - L * 0.5, a + L * 0.5, 1.185 + o, 1.31 + o, x + 0.62, x + 1.02, 0, 0.1, 600 + i)
        sl("Hardware", a - L * 0.28, a + L * 0.28, 1.21 + o, 1.285 + o, x + 0.98, x + 1.18, 0, 0.06, 700 + i)
        for u in (-0.38, 0.38):
            c = rel(E(a + L * u, 1.25 + o, x + 1.04))
            q.bolt(face(c, (0, -math.sin(a), math.cos(a)), (0, math.cos(a), math.sin(a)), X), 0, 0, 0, 0.2)
        pipe(
            light,
            "Glow",
            [rel(E(a + L * u, 1.142 + o + rr.uniform(-0.008, 0.008), x + rr.uniform(-0.2, 0.2))) for u in (-0.75, -0.35, 0, 0.4, 0.78)],
            lambda t: 0.06 + 0.1 * math.sin(t * math.pi),
            5,
            1,
        )
        for k in range(2):
            s = rr.uniform(0.14, 0.3)
            rock(
                q,
                Matrix.Translation(
                    rel(E(a + L + 0.06 + rr.uniform(-0.06, 0.06), 1.19 + o + rr.uniform(-0.04, 0.1), x + rr.uniform(-1, 1)))
                ),
                (0, 0, 0),
                (s, s * 1.5, s),
                900 + i * 3 + k,
                "Rock",
                1,
            )
    b.shine = dict(
        Primary=(0.6, 0.34),
        Secondary=(0.75, 0.38),
        Accent=(0.85, 0.3),
        Hardware=(0.5, 0.5),
        Detail=(0.95, 0.22),
        Ivory=(0.15, 0.45),
        Rock=(0.2, 0.85),
        Copper=(0.55, 0.5),
    )
    b.spots["axis"] = [MX, CY]
    return b
