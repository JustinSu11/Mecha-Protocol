"""Military missile, "Bloodhound". A ramjet air defense missile with a glass seeker nose on a girder rail. The mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#dcdacb",
    Secondary="#58672c",
    Accent="#c4251b",
    Hardware="#17191b",
    Detail="#b4b9bc",
    Copper="#d8893e",
    Red="#c4261d",
    Gold="#f0bb1c",
    Ivory="#e8e4d4",
)
MESHES = meshes({"Secondary.HaloA": [("dish", None)]})
GLOW = "#f08440"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def _screen(co, _normal):
    """The screen is dim with bright range circles. The other glows of the part stay as they are."""
    away = math.hypot(co.x, co.z - 3.72)
    if abs(co.y - 8.4) > 0.5 or away > 1.7:
        return 1.0
    return 0.9 if 1.4 < away or 0.8 < away < 1.2 or away < 0.2 else 0.08


SHADES = {"Glow": _screen}


def build():

    b = Remake("MilitaryMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    A = 1.9
    AT = lambda y, x=0.0, z=0.0: Vector((x, y, A + z))

    def lathe(q, ch, c, prof, sides=28):
        q.loft(
            ch,
            F,
            [[(c[0] + math.cos(TAU * i / sides) * r, y, c[2] + math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof],
            True,
        )

    def band(q, ch, c, y0, y1, r, h=0.14, sides=28):
        tube(
            q,
            ch,
            [(y0, r - 0.1), (y0, r + h * 0.5), (y0 + 0.06, r + h), (y1 - 0.06, r + h), (y1, r + h * 0.5), (y1, r - 0.1)],
            sides,
            Matrix.Translation((c[0], 0, c[2])),
        )

    def rivring(q, c, y, r, n, s=0.085):
        for i in range(n):
            e, t = E2(TAU * (i + 0.5) / n)
            q.rivet(
                frame(Vector((c[0], y, c[2])) + e * r, yv(1), t)
                if yv(1).cross(t).dot(e) > 0
                else frame(Vector((c[0], y, c[2])) + e * r, t, yv(1)),
                0,
                0,
                0,
                s,
            )

    O = AT(0)
    # ---- the missile body: white, built in sections with collars
    lathe(p, "Primary", O, [(-10.4, 1.15), (-8.6, 1.34), (5.0, 1.36), (6.8, 1.55), (7.7, 1.9)])
    for y0, ch, w, h in (
        (-10.6, "Detail", 0.35, 0.12),
        (-8.2, "Hardware", 0.2, 0.1),
        (-1.6, "Detail", 0.2, 0.09),
        (3.9, "Accent", 0.75, 0.1),
        (5.0, "Detail", 0.22, 0.11),
        (6.3, "Gold", 0.28, 0.08),
    ):
        band(p, ch, O, y0, y0 + w, 1.36, h)
    for y in (-9.6, -7.4, -2.0, 3.4, 5.6):
        rivring(p, O, y, 1.37, 18)
    band(p, "Hardware", O, 7.6, 8.3, 1.9, 0.18)
    band(p, "Accent", O, 8.3, 8.65, 1.9, 0.24)
    band(p, "Detail", O, 8.65, 9.0, 1.9, 0.2)
    boltring(p, AT(8.3), X, Z, 0.01, 1, 0.01)
    for i in range(12):
        e, t = E2(TAU * (i + 0.5) / 12)
        spun(p, "Detail", AT(7.95) + e * 2.04, AT(7.95) + e * 2.26, [(0, 0.17), (0.7, 0.17), (1, 0.1)], 6)
    # exhaust of the sustainer
    lathe(p, "Hardware", O, [(-11.9, 1.05), (-11.6, 1.0), (-10.5, 0.7), (-10.3, 1.0)])
    # access hatches, raceway and umbilical plug on the outer side
    for y, ch in ((2.2, "Secondary"), (6.0, "Detail")):
        f = face(AT(y, 1.33), Z, Y, X)
        p.slab(ch, f, box(-0.55, -0.7, 0.55, 0.7, 0.18), 0.14, 0.05)
        for u in (-1, 1):
            for v in (-1, 1):
                p.rivet(f, u * 0.36, v * 0.5, 0.14, 0.08)
    stripes(p, face(AT(-0.55, 1.37), Y, Z, X), 1.6, 0.55, 5)
    for a in (0.62, 2.52):
        e, t = E2(a)
        pipe(p, "Detail", [AT(-10.2) + e * 1.3, AT(-9.0) + e * 1.5, AT(7.2) + e * 1.52, AT(7.6) + e * 1.6], 0.13, 8, 1)
        for y in (-5.0, 0.6, 4.4):
            spun(p, "Hardware", AT(y) + e * 1.5, AT(y + 0.35) + e * 1.5, ring(0.05, 0.24, 0.35, 0.05), 10)
    # ---- the glass nose: a yoke that holds the gimbal, ribs and a probe at the tip
    NOSE = AT(9.0)
    lathe(p, "Hardware", O, [(8.5, 1.75), (9.0, 1.75)])
    for a in (1.5708, 3.6652, 5.7596):
        e, _ = E2(a)
        p.horn("Detail", [NOSE + e * 2.04, AT(10.0) + e * 1.85, AT(10.9) + e * 1.23, AT(11.45) + e * 0.36], [0.11, 0.09, 0.08, 0.07], 8)
    lathe(p, "Detail", O, [(11.3, 0.42), (11.55, 0.36), (11.6, 0.16), (12.5, 0.08), (12.55, 0.02)], 14)
    band(p, "Accent", O, 11.9, 12.05, 0.1, 0.1, 10)
    for s in (1, -1):
        p.horn("Hardware", [AT(9.0, s * 1.55), AT(9.95, s * 1.5)], [0.2, 0.16], 8)
        spun(p, "Gold", AT(9.95, s * 1.72), AT(9.95, s * 1.32), [(0, 0.14), (0.3, 0.26), (1, 0.24)], 8)
    d = b.node("dish", tuple(AT(9.95)), None, 0.02)
    tube(
        d, "Ivory", [(-0.45, 0.02), (-0.42, 0.42), (-0.25, 0.78), (0.08, 1.1), (0.16, 1.08), (-0.1, 0.72), (-0.26, 0.35), (-0.3, 0.02)], 32
    )
    tube(d, "Accent", [(0.04, 1.08), (0.04, 1.2), (0.2, 1.2), (0.2, 1.08)], 32)
    spun(d, "Hardware", yv(-0.95), yv(-0.4), [(0, 0.3), (0.2, 0.46), (0.8, 0.42), (1, 0.3)], 12)
    for i in range(3):
        e, _ = E2(TAU * i / 3 + 0.7)
        pipe(d, "Detail", [e * 0.95 + yv(0.02), yv(0.95)], 0.05, 6, 1)
    spun(d, "Copper", yv(0.75), yv(1.02), [(0, 0.16), (0.6, 0.24), (1, 0.2)], 10)
    d.ball("Gold", (0, 1.12, 0), 0.24, 12)
    tube(d, "Gold", [(-0.19, 0.42), (-0.14, 0.52), (-0.1, 0.5), (-0.15, 0.4)], 28)
    tube(d, "Gold", [(-0.02, 0.78), (0.03, 0.88), (0.07, 0.86), (0.02, 0.76)], 28)
    for bm in d.mesh.values():
        for v in bm.verts:
            v.co *= 1.22
    sc = b.node("scope", (0, 0, 0))
    # the radar screen behind the dish: rings, so that range circles can be painted onto it
    sc.loft(
        "Glow",
        F,
        [
            [(math.cos(TAU * i / 40) * r, y, A + math.sin(TAU * i / 40) * r) for i in range(40)]
            for y, r in ((9.02, 1.6), (9.07, 1.55), (9.07, 1.3), (9.07, 1.15), (9.07, 0.9), (9.07, 0.75), (9.07, 0.5), (9.07, 0.02))
        ],
        True,
    )
    # ---- two ramjets, above and below on stub wings
    for s in (1, -1):
        c = AT(0, 0, s * 2.9)
        j = b.node("jetA" if s > 0 else "jetB", (0, 0, 0))
        lathe(p, "Detail", c, [(-4.4, 0.7), (-3.4, 0.86), (3.5, 0.88), (4.4, 0.93)])
        band(p, "Accent", c, 4.35, 4.75, 0.83, 0.2)
        band(p, "Hardware", c, 4.7, 4.95, 0.7, 0.18)
        lathe(p, "Secondary", c, [(4.2, 0.56), (4.9, 0.54), (6.3, 0.06)], 18)
        band(p, "Gold", c, 4.85, 5.1, 0.5, 0.06, 18)
        for y, ch, w in ((2.6, "Accent", 0.9), (1.2, "Gold", 0.25), (-1.6, "Hardware", 0.3), (-3.4, "Hardware", 0.3)):
            band(p, ch, c, y, y + w, 0.88, 0.08)
            rivring(p, c, y + 0.15, 0.99, 10, 0.07)
        tube(
            p,
            "Hardware",
            [(-4.3, 0.55), (-4.3, 0.78), (-5.0, 0.84), (-5.7, 1.02), (-5.75, 0.9), (-5.05, 0.7), (-4.6, 0.52)],
            24,
            Matrix.Translation((c.x, 0, c.z)),
        )
        for i in range(10):
            e, t = E2(TAU * i / 10)
            p.horn("Detail", [c + e * 0.88 + yv(-4.2), c + e * 1.06 + yv(-5.5)], [0.07, 0.06], 5)
        tube(j, "Glow", [(-4.55, 0.25), (-4.55, 0.58), (-4.45, 0.58), (-4.45, 0.25)], 20, Matrix.Translation((c.x, 0, c.z)))
        spun(p, "Hardware", c + yv(-4.6), c + yv(-4.2), [(0, 0.12), (1, 0.26)], 10)
        f = frame((-0.16, 0, A + s * 1.2), (0, 1, 0), (0, 0, 1))
        pts = [(-2.6, 0), (3.0, 0), (1.4, s * 1.1), (-2.0, s * 1.1)]
        p.slab("Primary", f, pts if s > 0 else pts[::-1], 0.32, 0.07)
        for y in (-1.6, 0.9):
            p.slab("Hardware", frame((-0.3, y - 0.3, A + s * 2.02 - 0.14), X, Y), box(0, 0, 0.6, 0.6, 0.1), 0.28, 0.05)
        pipe(p, "Copper", [AT(2.6, 0.55, s * 1.2), AT(3.0, 0.75, s * 1.8), AT(2.2, 0.72, s * 2.4), AT(0.4, 0.75, s * 2.45)], 0.1, 7, 4)
        pipe(p, "Hardware", [AT(-2.6, 0.5, s * 1.25), AT(-3.0, 0.72, s * 1.8), AT(-2.6, 0.65, s * 2.4)], 0.13, 7, 4)
    # ---- four boosters strapped around the waist, each with a fin
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        e, t = E2(a)
        c = AT(0) + e * 2.2
        lathe(p, "Secondary", c, [(-10.6, 0.74), (-10.0, 0.84), (-5.8, 0.84), (-5.1, 0.74)], 22)
        lathe(p, "Primary", c, [(-5.15, 0.74), (-4.4, 0.58), (-3.7, 0.3), (-3.35, 0.1)], 22)
        band(p, "Accent", c, -5.3, -4.95, 0.74, 0.1, 22)
        spun(p, "Detail", c + yv(-3.4), c + yv(-2.9), [(0, 0.1), (0.4, 0.15), (1, 0.02)], 8)
        for y, ch in ((-6.4, "Accent"), (-9.3, "Detail")):
            band(p, ch, c, y, y + 0.42, 0.82, 0.08, 22)
        band(p, "Gold", c, -7.2, -7.0, 0.82, 0.04, 22)
        rivring(p, c, -5.9, 0.85, 12, 0.07)
        rivring(p, c, -8.4, 0.85, 12, 0.07)
        tube(
            p,
            "Hardware",
            [(-10.5, 0.55), (-10.5, 0.74), (-10.9, 0.68), (-11.75, 0.93), (-11.8, 0.82), (-10.95, 0.5), (-10.7, 0.5)],
            22,
            Matrix.Translation((c.x, 0, c.z)),
        )
        band(p, "Hardware", c, -10.45, -10.15, 0.8, 0.12, 22)
        fr = frame(c + e * 0.74 - t * 0.1, yv(1), e) if yv(1).cross(e).dot(t) > 0 else frame(c + e * 0.74 + t * 0.1, yv(1), e)
        p.slab("Primary", fr, [(-10.6, 0), (-6.2, 0), (-9.4, 2.0), (-11.0, 2.0)], 0.2, 0.06)
        p.slab("Accent", fr @ Matrix.Translation((0, 0, -0.02)), [(-10.95, 1.6), (-8.8, 1.6), (-9.5, 2.08), (-11.05, 2.08)], 0.25, 0.05)
        for v in (-10.0, -7.6):
            p.bolt(fr, v, 0.25, 0.2, 0.13)
        # thrust link to the body
        for y in (-9.0, -5.7):
            p.horn("Hardware", [AT(y) + e * 1.3, AT(y) + e * 1.5], [0.3, 0.24], 8)
    # the strap that holds the four together, and its turnbuckles
    for y in (-8.2,):
        pts = [AT(y) + E2(math.pi / 4 + k * math.pi / 2 + d_)[0] * r for k in range(4) for d_, r in ((-0.26, 2.95), (0, 3.1), (0.26, 2.95))]
        for i in range(12):
            u, v = pts[i], pts[(i + 1) % 12]
            if i % 3 == 2:
                pipe(p, "Detail", [u, v], 0.13, 7, 1)
                m = u.lerp(v, 0.5)
                w = (v - u).normalized()
                spun(p, "Gold", m - w * 0.3, m + w * 0.3, [(0, 0.16), (0.2, 0.24), (0.8, 0.24), (1, 0.16)], 6)
            else:
                pipe(p, "Hardware", [u, v], 0.16, 6, 1)
    # ---- wings, swept, with a roundel above and below
    for s in (1, -1):
        f = frame((0, 0, A - 0.14), (0, 1, 0), (-1, 0, 0)) if False else frame((0, 0, A - 0.14), (1, 0, 0), (0, 1, 0))
        pts = [(1.25, -1.3), (1.25, 4.4), (5.5, -0.7), (5.5, -2.5), (3.2, -2.1)]
        p.slab("Primary", f, [(s * u, v) for u, v in pts][::s], 0.28, 0.09)
        p.slab(
            "Accent",
            frame((0, 0, A - 0.17), X, Y),
            [(s * u, v) for u, v in ((4.75, -2.34), (4.75, 0.15), (5.55, -0.72), (5.55, -2.54))][::s],
            0.34,
            0.05,
        )
        pipe(p, "Detail", [AT(4.3, s * 1.3), AT(-0.65, s * 5.45)], 0.14, 7, 1)
        spun(p, "Hardware", AT(0.6, s * 1.2), AT(0.6, s * 1.8), [(0, 0.7), (0.6, 0.66), (1, 0.45)], 14)
        spun(p, "Detail", AT(0.6, s * 1.75), AT(0.6, s * 1.95), [(0, 0.3), (1, 0.2)], 6)
        for u_, v_ in ((2.0, -0.9), (2.0, 2.2), (3.6, -1.4), (3.6, 0.4)):
            p.rivet(frame((0, 0, A + 0.14), X, Y), s * u_, v_, 0, 0.1)
            p.rivet(frame((0, 0, A - 0.14), X, (0, -1, 0)), s * u_, -v_, 0, 0.1)
        for up in (1, -1):
            c = AT(-0.2, s * 3.0, up * 0.1)
            for r_, ch, h in ((0.82, "Gold", 0.06), (0.64, "Secondary", 0.09), (0.44, "Ivory", 0.12), (0.22, "Accent", 0.15)):
                spun(p, ch, c, c + Vector((0, 0, up * h)), [(0, r_), (1, r_ * 0.94)], 22)
        stripes(p, frame((s * 2.3 - 0.9, -1.7, A + 0.15), X, Y) @ Matrix.Translation((0.9, 0, 0)), 1.7, 0.45, 5)
    # ---- the launch rail: a girder under the missile
    RT, RB = -2.75, -4.15
    for s in (1, -1):
        x = s * 1.5
        for z, r in ((RT, 0.3), (RB, 0.34)):
            pipe(p, "Secondary", [(x, -11.2, z), (x, 5.2, z)], r, 8, 1)
        ys = [-11.0 + 2.3 * i for i in range(8)]
        for i, y in enumerate(ys):
            pipe(p, "Secondary", [(x, y, RT), (x, y, RB)], 0.2, 7, 1)
            if i < 7:
                pipe(p, "Secondary", [(x, y, RB if i % 2 else RT), (x, ys[i + 1], RT if i % 2 else RB)], 0.17, 7, 1)
            for z in (RT, RB):
                spun(p, "Hardware", (x - 0.33, y, z), (x + 0.33, y, z), [(0, 0.3), (0.2, 0.44), (0.8, 0.44), (1, 0.3)], 8)
                p.bolt(face((x + s * 0.33, y, z), Y, Z, X_(s)), 0, 0, 0, 0.15)
        pipe(p, "Detail", [(x, -11.0, RT + 0.34), (x, 5.0, RT + 0.34)], 0.1, 6, 1)
        # saddles that carry the two lower boosters
        for y in (-9.6, -6.6):
            p.slab("Hardware", frame((s * 1.56 - 0.35, y - 0.55, RT), X, Y), box(0, 0, 0.7, 1.1, 0.15), 2.0, 0.1)
            arc(p, "Gold", along(yv(y - 0.4), yv(y + 0.4)), 3.38, 3.6, 0, 0.001, 0, 0.8) if False else None
            c = AT(y) + E2(-math.pi / 4 if s > 0 else 5 * math.pi / 4)[0] * 2.2
            tube(p, "Detail", [(y - 0.3, 0.8), (y - 0.3, 1.03), (y + 0.3, 1.03), (y + 0.3, 0.8)], 24, Matrix.Translation((c.x, 0, c.z)))
    for y in (-11.0, -6.4, -1.8, 2.8, 5.1):
        pipe(p, "Hardware", [(-1.5, y, RB), (1.5, y, RB)], 0.2, 7, 1)
        pipe(p, "Hardware", [(-1.5, y, RT), (1.5, y, RB)], 0.12, 6, 1)
    # the front end of the rail: a buffer with warning stripes, and the tail stop behind
    for y, sign in ((5.25, 1), (-11.35, -1)):
        p.slab(
            "Hardware",
            frame((0, y, (RT + RB) / 2), X, Z) if sign < 0 else frame((0, y, (RT + RB) / 2), (-1, 0, 0), Z),
            box(-2.0, -1.2, 2.0, 1.1, 0.4),
            0.55,
            0.14,
        )
        stripes(
            p,
            frame((0, y + sign * 0.55, (RT + RB) / 2 - 0.1), X, Z)
            if sign < 0
            else frame((0, y + sign * 0.55, (RT + RB) / 2 - 0.1), (-1, 0, 0), Z),
            3.2,
            0.8,
            7,
        )
    # the umbilical cable to the missile
    p.hose([AT(4.6, 1.3, -0.4), AT(4.8, 2.4, -1.0), (2.5, 2.8, -1.3), (1.9, 3.2, RT)], 0.2, "Hardware")
    # tilt everything built so far about the rear trunnion
    TL = math.radians(6.5)
    PV = Vector((0, -8.0, -3.7))
    RM = Matrix.Rotation(TL, 4, "X")

    def tilt(v):
        return PV + RM @ (Vector(v) - PV)

    b.spots["scope"] = [0, 9.05, A]
    for name, part_, at, turn in b.nodes:
        for bm in part_.mesh.values():
            for v in bm.verts:
                v.co = tilt(v.co + at) - tilt(at)
    b.nodes = [(n, q, tilt(at) if at.length else at, tn) for n, q, at, tn in b.nodes]
    for i, (n, q, at, tn) in enumerate(b.nodes):
        if not at.length:
            for bm in q.mesh.values():
                pass
    b.spots["scope"] = list(tilt((0, 9.05, A)))
    b.spots["nose"] = list(tilt(NOSE))
    b.spots["dish"] = list(tilt(AT(9.95)))
    b.spots["tilt"] = TL
    b.spots["jets"] = [list(tilt(AT(-5.6, 0, s * 2.9))) for s in (1, -1)]
    # ---- the foundation: two beams, the trunnion, elevation cylinders, cable drums and the generator
    for s in (1, -1):
        x = s * 1.9
        p.slab("Hardware", frame((x - 0.35, -10.6, -6.6), X, Y), box(0, 0, 0.7, 14.6, 0.2), 1.0, 0.14)
        p.slab(
            "Secondary", frame((x - 0.5, -9.4, -5.65), Y, Z) @ Matrix.Identity(4), [(0, 0), (3.0, 0), (2.0, 2.3), (0.8, 2.3)], 0.5, 0.1
        ) if False else p.slab("Secondary", frame((x - 0.28, -8.0, -5.7), Y, Z), [(-1.6, 0), (1.6, 0), (0.6, 2.4), (-0.6, 2.4)], 0.56, 0.1)
        spun(p, "Detail", (x - 0.5, -8.0, -3.7), (x + 0.5, -8.0, -3.7), [(0, 0.55), (0.15, 0.75), (0.85, 0.75), (1, 0.55)], 14)
        p.bolt(face((x + s * 0.5, -8.0, -3.7), Y, Z, X_(s)), 0, 0, 0, 0.34)
        for y in (-10.0, -6.8, -3.6, -0.4, 2.8):
            p.bolt(frame((x, y, -5.6), X, Y), 0, 0, 0, 0.2)
        # feet that spread the load
        for y in (-10.0, 3.2):
            spun(p, "Detail", (x, y, -6.5), (x, y, -7.0), [(0, 0.55), (0.5, 0.55), (0.6, 0.9), (1, 0.8)], 12)
        top = tilt((s * 1.5, 1.2, RB - 0.3))
        bot = Vector((s * 1.5, -3.6, -5.7))
        p.piston(bot, top, 0.55, 0.42)
        for e in (bot, top):
            spun(p, "Hardware", e + Vector((-0.55, 0, 0)), e + Vector((0.55, 0, 0)), [(0, 0.45), (0.2, 0.62), (0.8, 0.62), (1, 0.45)], 12)
            spun(p, "Gold", e + Vector((-0.7, 0, 0)), e + Vector((0.7, 0, 0)), [(0, 0.24), (1, 0.24)], 8)
        pipe(
            p,
            "Red" if s > 0 else "Gold",
            [
                bot.lerp(top, 0.1) + Vector((s * 0.6, 0, 0.1)),
                (s * 2.4, -2.4, -5.6),
                (s * 2.3, 0, -5.9),
                (s * 1.6, 1.8, -5.6),
                (s * 1.2, 2.9, -5.2),
            ],
            0.14,
            7,
            4,
        )
    for y in (-10.4, -5.6, -1.0, 3.6):
        p.slab("Hardware", frame((-1.9, y - 0.25, -6.45), X, Y), box(0, 0, 3.8, 0.5, 0.1), 0.5, 0.08)
    # cable drums, one on each side
    for s in (1, -1):
        c = Vector((s * 3.05, -5.4, -5.35))
        for dx in (-0.62, 0.62):
            spun(p, "Accent", c + X_(dx - 0.1), c + X_(dx + 0.1), [(0, 1.45), (0.3, 1.55), (0.7, 1.55), (1, 1.45)], 22)
        for i in range(6):
            e = Vector((0, math.cos(TAU * i / 6), math.sin(TAU * i / 6)))
            pipe(p, "Detail", [c + X_(s * 0.76) + e * 0.2, c + X_(s * 0.76) + e * 1.3], 0.09, 6, 1)
        spun(p, "Hardware", c + X_(-1.2), c + X_(0.9), [(0, 0.4), (1, 0.4)], 12)
        spun(p, "Gold", c + X_(s * 0.7), c + X_(s * 1.0), [(0, 0.34), (1, 0.22)], 8)
        for k, rr_ in enumerate((0.62, 0.9)):
            coil(p, "Hardware" if k == 0 else "Copper", c + X_(-0.46 + k * 0.02), c + X_(0.46), rr_ + 0.12 * k, 6 - k, 0.12, 5, 14, k)
        pipe(
            p,
            "Copper",
            [c + Vector((0, 0, 1.15)), c + Vector((-s * 0.2, 2.0, 1.1)), (s * 2.6, -1.0, -5.0), (s * 2.3, 1.6, -4.6), (s * 1.9, 2.8, -4.6)],
            0.13,
            7,
            5,
        )
    # the generator box with vents, gauges, exhaust and status lamps
    p.slab("Secondary", frame((0, 2.6, -6.9), X, Y), box(-2.3, 0, 2.3, 5.2, 0.6), 3.2, 0.3)
    p.slab("Hardware", frame((0, 2.45, -6.95), X, Y), box(-2.45, 0, 2.45, 0.5, 0.2), 3.35, 0.1)
    p.slab("Hardware", frame((0, 7.45, -6.95), X, Y), box(-2.45, 0, 2.45, 0.5, 0.2), 3.35, 0.1)
    p.slab("Primary", frame((0, 3.3, -3.75), X, Y), box(-1.7, 0, 1.7, 3.8, 0.4), 0.3, 0.1)
    for s in (1, -1):
        G = lambda y, z, d=2.3: face((s * d, y, z), Y, Z, X_(s))
        p.vent(G(4.1, -5.1), 1.9, 2.0, 6)
        p.slab("Hardware", G(6.3, -5.1), box(-0.95, -1.15, 0.95, 1.15, 0.2), 0.16, 0.05)
        gauge(p, G(6.3, -4.55, 2.42), 0.5, "Gold", turn=0.7 + s)
        stripes(p, G(4.9, -6.55, 2.31), 4.2, 0.45, 9)
        for i in range(3):
            c = Vector((s * 2.45, 5.75 + i * 0.55, -5.75))
            spun(p, "Detail", c, c + X_(s * 0.18), ring(0.14, 0.25, 0.18, 0.03), 10)
            q = b.node(f"lamp{i}{'r' if s > 0 else 'l'}", tuple(c + X_(s * 0.12)), None, 0)
            spun(q, ("Secondary", "Glow", "Red")[i], (0, 0, 0), (s * 0.2, 0, 0), [(0, 0.17), (0.6, 0.14), (1, 0.05)], 10)
        for y in (3.0, 7.2):
            for z in (-6.4, -3.9):
                p.bolt(face((s * 2.31, y, z), Y, Z, X_(s)), 0, 0, 0, 0.15)
    for i in range(5):
        p.slab("Hardware", frame((-1.3 + i * 0.65 - 0.1, 3.6, -3.5), X, Y), box(0, 0, 0.22, 3.2, 0.05), 0.14, 0.04)
    spun(p, "Hardware", (1.9, 7.6, -5.9), (1.9, 8.8, -5.9), [(0, 0.5), (0.7, 0.5), (0.75, 0.66), (1, 0.62)], 12)
    spun(p, "Detail", (-1.2, 7.6, -5.0), (-1.2, 8.3, -5.0), [(0, 0.9), (0.4, 0.9), (0.5, 1.05), (1, 0.9)], 16)
    label(p, face((0, 7.97, -5.6), X, Z, Y), 2.2, 1.5, "Gold", 4, 2)
    # ---- the arm to the mech: the bearing and two forged struts down to the foundation
    lug(p, (-8, 0, 0), (-5.7, 0, 0), 2.3)
    p.slab("Hardware", frame((-5.75, -1.5, -0.9), Y, Z), box(0, 0, 3.0, 1.8, 0.4), 0.5, 0.1)
    for y in (-0.95, 0.95):
        p.horn("Secondary", [(-5.7, y, -0.2), (-4.4, y, -2.6), (-3.2, y, -5.2), (-1.9, y, -6.0)], [0.75, 0.62, 0.6, 0.55], 6, 0.6, Y)
        pipe(p, "Detail", [(-5.6, y * 1.6, -1.2), (-3.4, y * 1.6, -4.3), (-2.4, y * 1.6, -5.4)], 0.2, 8, 2)
    pipe(p, "Red", [(-5.6, 0, -0.6), (-4.0, 0, -2.2), (-2.6, 0.2, -4.2), (-2.0, 1.4, -5.0)], 0.16, 8, 4)
    for _ in (0,):
        chips(p, 40, 3, "Primary", 0.8)
        chips(p, 24, 5, "Secondary", 0.9)
    b.shine = dict(
        Primary=(0.15, 0.48),
        Secondary=(0.25, 0.55),
        Accent=(0.3, 0.42),
        Detail=(0.9, 0.28),
        Copper=(0.95, 0.28),
        Red=(0.2, 0.4),
        Gold=(0.2, 0.45),
        Ivory=(0.1, 0.45),
    )
    return b
