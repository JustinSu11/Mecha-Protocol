"""God missile, "Seraph's Arrow". (Seraph). An arrow of light held between six wings of armor feathers. y forward, the mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "God"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (3.6, 12, 0)
PAINTS = dict(
    Primary="#dedcd6", Secondary="#1d3f9a", Accent="#e0a93a", Hardware="#232632", Detail="#b9bfca", Gold="#f2c455", Ivory="#fbf8ee"
)
# The great feathers of light breathe in the game, each side with a glow mesh of its own. So the other paints share meshes.
MESHES = {
    "Glow.HaloA": [("lightUp", None)],
    "Glow.HaloB": [("lightDown", None)],
    "Primary": [("*", ("Primary", "Ivory", "Detail"))],
    "Secondary": [("*", ("Secondary", "Hardware"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Glow": [("*", ("Glow",))],
}
# A gold glow starts pinker than it looks, because Neon by day shifts it to yellow.
GLOW = "#ffa880"
# Root height, root side, angle from the front and length of the feather of light behind each wing.
FEATHERS = ((1.8, 1.4, 70, 5.8), (1.6, 1.4, 97, 5.5), (0.0, 1.4, 123, 6.5), (-0.8, 1.2, 143, 9.3), (-1.8, 0.7, 160, 9.6))
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def _light(at):
    deep, gold, pale = (0.86, 0.5, 0.08), (1.0, 0.74, 0.22), (1.0, 0.95, 0.66)
    if abs(at.x - 3.6) < 2.2 and abs(at.z) < 2.2:
        # The crystal: light that runs forward in bands.
        run = math.sin(at.y * 1.9 + math.atan2(at.z, at.x - 3.6) * 2.0)
        return [deep, gold, pale], 0.55 + 0.5 * run
    # A feather of light: a pale quill, and barbs that are lighter and darker on the way out.
    far = math.hypot(at.y + 0.5, at.z)
    quill = 0.45 if abs(at.x + 1.35) > 0.04 else 0.0
    return [deep, gold, pale], 0.48 - far / 30.0 + quill + 0.16 * math.sin(far * 5.0)


SHADES = {"Glow": lit(GLOW, _light)}


def build():

    b = Remake("GodMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    rr = random.Random(5)
    V3 = lambda x, y, z: Vector((x, y, z))
    AX = 3.6

    def lathe(q, ch, prof, sides=24, x=AX, turn=0.0):
        q.loft(
            ch,
            F,
            [[(x + math.cos(TAU * i / sides + turn) * r, y, math.sin(TAU * i / sides + turn) * r) for i in range(sides)] for y, r in prof],
            True,
        )

    def rng(q, ch, y0, y1, r0, r1, sides=32, c=0.08, x=AX):
        hoop(q, ch, y0, y1, r0, r1, c, sides, Matrix.Translation((x, 0, 0)))

    # ---- the head: a leaf blade of gold, broad from the side, with a narrow one across it
    def leaf(q, ch, outline, th, way):
        """A blade with a ridge down its middle. outline = (y, half width). way = the direction of its width."""
        w = Vector(way)
        n = Vector((0, 1, 0)).cross(w).normalized()
        o = V3(AX, 0, 0)
        rings = [
            [
                tuple(o + yv(y) + w * h),
                tuple(o + yv(y) + w * h * 0.45 + n * th * k),
                tuple(o + yv(y) + n * th * 1.25 * k),
                tuple(o + yv(y) - w * h * 0.45 + n * th * k),
                tuple(o + yv(y) - w * h),
                tuple(o + yv(y) - w * h * 0.45 - n * th * k),
                tuple(o + yv(y) - n * th * 1.25 * k),
                tuple(o + yv(y) + w * h * 0.45 - n * th * k),
            ]
            for y, h, k in outline
        ]
        q.loft(ch, F, rings)

    leaf(
        p,
        "Gold",
        [(6.2, 0.45, 0.7), (6.9, 1.45, 1), (7.9, 2.0, 1), (9.2, 1.7, 0.9), (10.6, 0.95, 0.65), (12.0, 0.03, 0.06)],
        0.36,
        (0, 0, 1),
    )
    leaf(p, "Accent", [(6.3, 0.4, 0.6), (7.2, 1.05, 0.9), (8.2, 1.15, 0.8), (9.6, 0.6, 0.6), (10.8, 0.05, 0.06)], 0.26, (1, 0, 0))
    for s in (1, -1):
        pipe(p, "Ivory", [(AX + s * 0.52, y, z) for y, z in ((6.6, 0), (8.0, 0), (9.6, 0), (11.0, 0))], 0.12, 6, 2)
        for u in (1, -1):
            pipe(p, "Ivory", [(AX + s * 0.34, y, u * z) for y, z in ((6.9, 1.28), (7.9, 1.78), (9.2, 1.5), (10.5, 0.84))], 0.09, 5, 2)
            p.horn("Gold", [(AX, 7.4, u * 1.8), (AX, 6.2, u * 2.35), (AX, 4.9, u * 2.3)], [0.3, 0.2, 0.02], 4)
        p.ball("Secondary", (AX + s * 0.62, 7.7, 0), 0.36, 10)
        spun(p, "Gold", (AX + s * 0.38, 7.7, 0), (AX + s * 0.66, 7.7, 0), [(0, 0.62), (0.7, 0.56), (1, 0.44)], 12)
    # the neck: the seeker, a socket of gold with a blue band
    lathe(p, "Gold", [(4.6, 0.72), (4.8, 1.12), (5.3, 1.15), (5.45, 0.85), (5.9, 0.8), (6.1, 1.0), (6.5, 0.66), (6.8, 0.4)])
    rng(p, "Secondary", 4.95, 5.2, 1.0, 1.22)
    rng(p, "Gold", 5.5, 5.8, 0.75, 1.02)
    for i in range(8):
        e, t = E2(TAU * (i + 0.5) / 8)
        p.bolt(face(e * 1.13 + V3(AX, 5.08, 0) + e * 0.08, t, yv(1), e), 0, 0, 0, 0.11)
    # ---- the shaft: four lengths of crystal with a rod of blue steel inside, gold collars with bolts between them
    c_ = b.node("crystal")
    segs = ((-8.3, -5.4), (-4.7, -2.0), (2.0, 4.4))
    lathe(p, "Secondary", [(-9.6, 0.3), (5.0, 0.3)], 8)
    for y0, y1 in segs:
        lathe(c_, "Glow", [(y0 - 0.2, 0.5), (y0 + 0.25, 0.86), (y1 - 0.25, 0.86), (y1 + 0.2, 0.5)], 6)
        for i in range(3):
            a = TAU * i / 3 + 0.5
            pipe(p, "Gold", [(AX + math.cos(a) * 0.9, y, math.sin(a) * 0.9) for y in (y0, (y0 + y1) / 2, y1)], 0.085, 5, 1)
        rng(p, "Accent", (y0 + y1) / 2 - 0.1, (y0 + y1) / 2 + 0.1, 0.84, 1.04, 6 * 3)
    for y, w in ((-9.0, 0.7), (-5.35, 0.65), (-1.95, 0.55), (1.45, 0.55), (4.4, 0.3)):
        lathe(p, "Gold", [(y, 0.7), (y + 0.1, 1.08), (y + w - 0.1, 1.08), (y + w, 0.7)], 12)
        rng(p, "Ivory", y + w * 0.34, y + w * 0.66, 1.0, 1.16, 24)
        for i in range(6):
            e, t = E2(TAU * (i + 0.25) / 6)
            p.bolt(face(e * 1.07 + V3(AX, y + 0.1 + 0.02, 0), t, yv(1), e), 0, 0.06, 0, 0.09)
    # the heart: a great crystal in the middle of the shaft, in a cage of gold, with a star inside
    h_ = b.node("heart")
    lathe(h_, "Glow", [(-1.45, 0.4), (-0.75, 1.2), (0.0, 1.42), (0.75, 1.2), (1.45, 0.4)], 8)
    for i in range(4):
        a = TAU * i / 4 + math.pi / 4
        e = V3(math.cos(a), 0, math.sin(a))
        pipe(p, "Gold", [V3(AX, y, 0) + e * r for y, r in ((-1.5, 1.0), (-0.8, 1.55), (0, 1.74), (0.8, 1.55), (1.5, 1.0))], 0.15, 7, 2)
        p.ball("Secondary", V3(AX, 0, 0) + e * 1.82, 0.25, 8)

    # ---- the tail: four vanes like great flight feathers, a nozzle and a nock
    def vane(ang):
        e, t = E2(ang)
        o = V3(AX, 0, 0)

        def plate(ch, pts, th):
            p.loft(ch, F, [[tuple(o + e * r + yv(y) + t * th * s) for y, r in pts] for s in (-0.5, 0.5)])

        plate("Gold", [(-6.6, 0.8), (-8.2, 1.9), (-9.7, 2.75), (-11.9, 3.0), (-11.2, 2.3), (-11.7, 2.1), (-10.8, 1.5), (-11.1, 0.8)], 0.16)
        plate("Secondary", [(-7.6, 1.1), (-9.4, 2.25), (-10.7, 2.45), (-10.1, 1.75), (-10.3, 1.1)], 0.26)
        plate("Ivory", [(-8.4, 1.25), (-9.5, 1.95), (-10.0, 1.95), (-9.6, 1.25)], 0.34)
        pipe(p, "Ivory", [o + e * r + yv(y) for y, r in ((-6.6, 0.85), (-8.2, 1.95), (-9.7, 2.8), (-11.9, 3.05))], 0.11, 5, 1)
        for y in (-8.0, -9.3, -10.4):
            pipe(p, "Ivory", [o + e * 0.9 + yv(y), o + e * 1.9 + yv(y - 0.9)], 0.06, 4, 1)

    for i in range(4):
        vane(math.pi / 4 + i * math.pi / 2)
    lathe(p, "Hardware", [(-10.8, 0.55), (-10.4, 0.8), (-9.5, 0.75)], 16)
    rng(p, "Gold", -11.0, -10.7, 0.5, 0.86, 24)
    lathe(p, "Gold", [(-12.0, 0.12), (-11.5, 0.45), (-11.0, 0.3), (-10.6, 0.4)], 10)
    # ---- the mount: a ring of gold around the heart, on a neck from the bearing on the mech
    lug(p, (-7.6, 0, 0), (-5.3, 0, 0), 2.5)

    def yring(y, R0, R1, th, ch, n=40):
        hoop(p, ch, y - th / 2, y + th / 2, R0, R1, 0.1, n, Matrix.Translation((AX, 0, 0)))

    for yy in (-1.75, 1.75):
        yring(yy, 1.85, 2.25, 0.45, "Gold")
    for i in range(4):
        e, t = E2(TAU * i / 4 + math.pi / 4)
        pipe(p, "Ivory", [V3(AX, y, 0) + e * r for y, r in ((-1.75, 2.1), (0, 2.45), (1.75, 2.1))], 0.2, 7, 3)
    for i in range(16):
        e, t = E2(TAU * (i + 0.5) / 16)
        c = V3(AX, 0, 0) + e * 2.05
        for s in (1, -1):
            p.bolt(face(c + yv(s * 2.02), t, (0, 0, 1) if abs(e.z) < 0.5 else X, yv(s)), 0, 0, 0, 0.12)
    for i in range(4):  # four guides hold the heart's cage
        e, t = E2(TAU * i / 4 + math.pi / 2)
        spun(p, "Detail", V3(AX, 0, 0) + e * 2.45, V3(AX, 0, 0) + e * 1.9, [(0, 0.2), (0.5, 0.2), (0.55, 0.32), (1, 0.28)], 10)
    # the neck: a gold spine with two struts, a turning collar and cables
    spun(p, "Ivory", (-5.4, 0, 0), (-3.4, 0, 0), [(0, 2.0), (0.3, 2.2), (0.7, 1.6), (1, 1.4)], 24)
    spun(p, "Gold", (-4.9, 0, 0), (-4.4, 0, 0), ring(1.7, 2.45, 0.5, 0.12), 28)
    p.slab("Hardware", frame((-3.5, -0.9, 0), X, Z), box(0, -1.6, 2.4, 1.6, 0.5), 1.8, 0.18)
    p.slab("Primary", frame((-3.2, -1.15, 0), X, Z), box(0, -1.15, 1.9, 1.15, 0.4), 0.3, 0.1)
    p.slab("Primary", frame((-3.2, 0.9, 0), X, Z), box(0, -1.15, 1.9, 1.15, 0.4), 0.3, 0.1)
    for z in (1, -1):
        pipe(p, "Gold", [(-3.4, 0, z * 1.5), (-1.6, 0, z * 2.6), (0.6, 0, z * 2.7), (1.6, 0, z * 2.25)], 0.36, 9, 3)
        p.piston((-4.0, 0.4, z * 1.8), (-1.3, 0, z * 3.3), 0.28, 0.45)
        braid(p, [(-4.6, 1.2, z * 1.4), (-2.8, 2.0, z * 1.9), (0.2, 1.9, z * 1.8), (1.9, 0.5, z * 1.85)], 0.17, "Accent")

    # ---- six wings of armor feathers. Each: a spar with hinge, piston and bolts, five broad feathers, two loose blades past the tip
    def wing(q, root, ang, L, lean, x0, flip, wide=1.0):
        """ang: the way the wing points in the y, z plane (0 = forward, 90 = up). flip: to which side its feathers hang."""
        a = math.radians(ang)
        u = V3(0, math.cos(a), math.sin(a))
        v = V3(0, -math.sin(a), math.cos(a)) * flip
        o = V3(*root)
        P = lambda s, w, dx=0.0: o + u * s + v * w + X_(x0 + lean * s / L + dx)

        def blade(base_s, base_w, turn, ln, w, dx, ch="Primary"):
            th = math.radians(turn)
            d = u * math.cos(th) + v * math.sin(th)
            n = -u * math.sin(th) + v * math.cos(th)
            bs = P(base_s, base_w, dx)

            def pl(pts, t0, t1, c):
                q.loft(c, F, [[tuple(bs + d * (ln * i) + n * (w * j) + X_(t)) for i, j in pts] for t in (t0, t1)])

            shape = [(0, -0.34), (0.2, -0.52), (0.68, -0.5), (0.9, -0.3), (1.04, 0.06), (0.82, 0.34), (0.6, 0.5), (0.2, 0.5), (0, 0.3)]
            pl(shape, -0.1, 0.1, ch)
            for s in (-1, 1):  # gold edge and quill on both faces
                pipe(q, "Gold", [bs + d * (ln * i) + n * (w * j) + X_(s * 0.1) for i, j in shape[1:] + shape[:1]], 0.07, 5, 1)
                pipe(
                    q,
                    "Accent",
                    [bs + d * (ln * i) + n * (w * j) + X_(s * 0.15) for i, j in ((0.02, 0), (0.4, 0.02), (0.55, 0.03))],
                    0.11,
                    5,
                    1,
                )
                pts = [(0.5, -0.42), (0.78, -0.34), (0.99, 0.02), (0.86, 0.12), (0.66, -0.1), (0.42, -0.2)]
                pl(pts, s * 0.1, s * 0.16, "Secondary")
                q.rivet(frame(bs + d * (ln * 0.14) + X_(s * 0.11), u if s > 0 else v, v if s > 0 else u), 0, 0, 0, 0.14, True)

        # four big feathers, the outer ones over the inner, and two short coverts over their roots
        for i, (at, turn, ln, w) in enumerate(
            ((0.10, 58, 0.50, 0.27), (0.25, 40, 0.60, 0.28), (0.40, 23, 0.66, 0.27), (0.54, 5, 0.56, 0.23))
        ):
            blade(L * at, 0.1, turn, L * ln, L * w * wide, -0.3 + 0.2 * i)
        for i in range(2):
            blade(L * (0.14 + 0.22 * i), -0.05, 32 - 12 * i, L * 0.3, L * 0.16 * wide, 0.55 - 0.08 * i, "Ivory")
        # the spar: armor over a gold arm, with a hinge drum at the root
        sp = [P(0, 0, 0.3), P(L * 0.2, -0.42, 0.5), P(L * 0.45, -0.45, 0.6), P(L * 0.7, -0.12, 0.55)]
        q.horn("Gold", sp, [0.52, 0.46, 0.34, 0.12], 7)
        q.horn("Primary", [sp[0] - v * 0.28, sp[1] - v * 0.36, sp[2] - v * 0.28], [0.34, 0.34, 0.18], 5)
        for s_ in (0.16, 0.34, 0.54):
            c = P(L * s_, -0.44, 0.5 + s_ * 0.15)
            d = u
            spun(q, "Secondary", c - d * 0.14, c + d * 0.14, [(0, 0.38), (0.25, 0.5), (0.75, 0.5), (1, 0.38)], 10)
        h = P(0, 0, 0)
        spun(
            q,
            "Hardware",
            h - X_(0.65),
            h + X_(0.75),
            [(0, 0.5), (0.08, 0.86), (0.3, 0.86), (0.34, 0.62), (0.66, 0.62), (0.7, 0.86), (0.92, 0.86), (1, 0.5)],
            16,
        )
        spun(q, "Secondary", h + X_(0.75), h + X_(1.0), [(0, 0.48), (1, 0.34)], 8)
        boltring(q, h + X_(0.76), Y, Z, 0.66, 6, 0.1)
        q.piston(o - u * 0.2 - v * 1.0 + X_(x0 + 0.2), P(L * 0.3, -0.3, 0.55), 0.2, 0.45)
        # loose blades that float past the tip
        for s_, w_, turn, ln in ((1.14, -L * 0.02, 2, 0.24), (0.98, L * 0.44, 18, 0.22)):
            blade(L * s_, w_, turn, L * ln, L * 0.062, lean * 0.05)

    up = b.node("wingsUp", (1.0, -0.5, 0))
    dn = b.node("wingsDown", (1.0, -0.5, 0))

    def W(q, s):
        o = q.__dict__.get("_o")
        at = Vector((1.0, -0.5, 0))
        R = lambda x, y, z: (x - at.x, y - at.y, z - at.z)
        wing(q, R(0, 1.8, s * 1.9), s * 92, 4.55, 0.9, 1.4, s, 1.1)  # the forward wing of the pair leans to the arrow
        wing(q, R(0, -0.6, s * 1.75), s * 143, 8.0, -1.6, -0.6, s, 0.92)  # the rear one is long and leans toward the mech

    W(up, 1)
    W(dn, -1)
    for q in (up, dn):
        for bm in q.mesh.values():
            for v in bm.verts:
                v.co.z *= 0.84
    wing(p, (0, -2.0, 0.6), 171, 7.1, 1.6, 0.9, 1, 0.75)
    wing(p, (0, -2.0, -0.6), -171, 7.1, -2.4, -1.1, -1, 0.75)
    # ---- the feathers of light: thin glowing blades that stand out behind the wings
    for q, s in ((b.node("lightUp"), 1), (b.node("lightDown"), -1)):
        for y, z, a, long in FEATHERS:
            a = math.radians(a)
            d = V3(0, math.cos(a), s * math.sin(a))
            side = V3(0, -math.sin(a), s * math.cos(a)) * s
            o = V3(-1.35, y, s * z)
            shape = (
                [(0.06, 0.1)]
                + [
                    (0.1 + 0.08 * n, (0.3 + 0.55 * math.sin(math.pi * min(1, 0.08 + 0.078 * n))) * (1.0 if n % 2 else 0.78))
                    for n in range(11)
                ]
                + [(1.0, 0.02)]
            )
            q.loft(
                "Glow",
                F,
                [
                    [tuple(o + d * (long * i) + side * (w * k) + X_(t)) for k, t in ((1.0, 0.0), (0.12, 0.09), (-0.8, 0.0), (0.12, -0.09))]
                    for i, w in shape
                ],
            )
            pipe(q, "Glow", [o + d * (long * i) + side * 0.05 + X_(0.1) for i in (0.0, 0.4, 0.92)], lambda t: 0.12 * (1 - t) + 0.02, 5, 1)
    b.shine = dict(
        Primary=(0.15, 0.34),
        Secondary=(0.6, 0.25),
        Accent=(0.85, 0.28),
        Hardware=(0.6, 0.4),
        Detail=(0.95, 0.22),
        Gold=(0.9, 0.22),
        Ivory=(0.1, 0.45),
    )
    b.spots["axis"] = [AX]
    b.spots["tips"] = [
        [1.0, -0.5 + 0.4 + math.cos(math.radians(a)) * L * 1.1, s * (z + math.sin(math.radians(a)) * L) * 0.84]
        for s in (1, -1)
        for a, L, z in ((92, 4.55, 1.9), (143, 8.0, 1.75))
    ] + [[1.0, -2.0 - 7.6, s * 1.9] for s in (1, -1)]
    return b
