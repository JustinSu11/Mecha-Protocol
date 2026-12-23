"""Warlord missile, "Ultimatum". (Blood Throne): the missile lies in an armored launch coffin, half open, chained shut at the front under a seal of wax that never cools. The mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Warlord"
# Where the shots leave: the tip of the gun, nose or nozzle.
MUZZLE = (0.5, 11.8, 0)
PAINTS = dict(
    Primary="#1c1a1f",
    Secondary="#6d0f18",
    Accent="#b08a42",
    Hardware="#0f0e11",
    Detail="#77747a",
    Gold="#d2a548",
    Red="#b01522",
    Ivory="#e6dcc3",
    Copper="#8a5a32",
)
MESHES = meshes()
GLOW = "#e0303a"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def _wax(co, _normal):
    """The stamp burns bright. The wax around it has a dark skin with glowing veins."""
    if co.x > 4.66 and math.hypot(co.y - 4.9, co.z) < 1.75:
        return 1.0
    a = math.sin(2.3 * co.y + 1.6 * math.sin(2.1 * co.z)) + math.sin(2.7 * co.z + 1.4 * math.sin(1.7 * co.y + co.x))
    if abs(a) < 0.3 and math.hypot(co.y - 4.9, co.z) > 1.5:
        return 0.5
    return 0.09 if a > 0 else 0.14


SHADES = {"Glow": _wax}


def build():

    b = Remake("WarlordMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(7)
    V3 = lambda x, y, z: Vector((x, y, z))
    MX = 0.5

    def lerp_(tab, y):
        if y <= tab[0][0]:
            return tab[0][1]
        for (a, u), (c, v) in zip(tab, tab[1:]):
            if y <= c:
                return u + (v - u) * (y - a) / (c - a)
        return tab[-1][1]

    H = lambda y: lerp_([(-8.6, 2.6), (-7.0, 2.9), (2.2, 4.45), (7.2, 2.9)], y)

    def prism(q, ch, outline, y0, y1):
        q.loft(ch, F, [[(x, y0, z) for x, z in outline(y0)], [(x, y1, z) for x, z in outline(y1)]], True)

    def octa(y, k=0.0, xf=3.7):
        h = H(y) + k
        return [
            (xf + k, 0.52 * h),
            (2.45 + k * 0.5, h),
            (-2.4 - k * 0.5, h),
            (-3.6 - k, 0.55 * h),
            (-3.6 - k, -0.55 * h),
            (-2.4 - k * 0.5, -h),
            (2.45 + k * 0.5, -h),
            (xf + k, -0.52 * h),
        ]

    def hole(r):
        return [(MX + math.cos(a) * r, math.sin(a) * r) for a in [math.atan2(z, x - MX) for x, z in octa(0)]]

    def frame_band(q, ch, y0, y1, k, r=2.1):  # a band around the whole coffin, with a hole for the missile
        A = [(x, y0, z) for x, z in octa(y0, k)]
        B = [(x, y1, z) for x, z in octa(y1, k)]
        C = [(x, y1, z) for x, z in hole(r)]
        D = [(x, y0, z) for x, z in hole(r)]
        q.loft(ch, F, [A, B, C, D], False)

    def knob(q, ch, c, r):
        c = Vector(c)
        spun(
            q, ch, c - Vector((0, 0, r)), c + Vector((0, 0, r)), [(0, r * 0.3), (0.2, r * 0.85), (0.5, r), (0.8, r * 0.85), (1, r * 0.3)], 8
        )

    def nail(x, y, z, n, s=0.14):
        n = Vector(n).normalized()
        u = n.orthogonal().normalized()
        p.rivet(frame((x, y, z), u, n.cross(u)), 0, 0, 0, s, True)

    # ---- the back of the coffin: a black steel trough, open to the outer side, with a red lining
    def trough(y):
        h = H(y)
        return [
            (0, h),
            (-2.4, h),
            (-3.6, 0.55 * h),
            (-3.6, -0.55 * h),
            (-2.4, -h),
            (0, -h),
            (0, -h + 0.55),
            (-2.15, -h + 0.55),
            (-3.05, -0.5 * h),
            (-3.05, 0.5 * h),
            (-2.15, h - 0.55),
            (0, h - 0.55),
        ]

    for y0, y1 in ((-7.0, -3.0), (-3.0, 2.6), (2.6, 3.0)):
        prism(p, "Primary", trough, y0, y1)

    def lining(y):
        h = H(y)
        return [
            (-0.35, h - 0.5),
            (-2.15, h - 0.5),
            (-3.0, 0.48 * h),
            (-3.0, -0.48 * h),
            (-2.15, -h + 0.5),
            (-0.35, -h + 0.5),
            (-0.35, -h + 0.7),
            (-2.0, -h + 0.7),
            (-2.8, -0.45 * h),
            (-2.8, 0.45 * h),
            (-2.0, h - 0.7),
            (-0.35, h - 0.7),
        ]

    prism(p, "Secondary", lining, -7.0, 2.6)
    prism(p, "Secondary", lining, 2.6, 2.95)
    # pointed arches in the lining, and quilted studs
    for y in (-6.0, -3.0, -0.2, 2.1):
        h = H(y)
        for s in (1, -1):
            p.horn(
                "Accent",
                [(-0.2, y - 0.0, s * (h - 0.75)), (-1.95, y, s * (h - 0.78)), (-2.72, y, s * 0.46 * h), (-2.75, y, s * 0.12 * h)],
                [0.17, 0.2, 0.18, 0.1],
                6,
            )
        spun(p, "Gold", (-2.95, y, 0), (-2.5, y, 0), [(0, 0.45), (0.4, 0.4), (1, 0.1)], 8)
        for z in (-0.3, 0.3):
            nail(-2.8, y + 1.4, z * h, (1, 0, 0), 0.17)
    # the edges of the trough: brass rails with nails
    for s in (1, -1):
        pipe(p, "Accent", [(0.0, y, s * H(y)) for y in (-7.0, -3, 2.6, 3.0)], 0.3, 8, 1)
        for i in range(10):
            y = -6.6 + i * 1.0
            nail(0.26, y, s * H(y), (1, 0, 0), 0.13)
    # the outside of the back: a spine, ribs and raised plates
    for y in (-5.8, -3.6, -1.4, 0.9):
        h = H(y)
        p.slab(
            "Hardware", frame((-3.62, y - 0.35, 0), (0, 0, 1), (0, 1, 0)), box(-0.55 * h - 0.25, 0, 0.55 * h + 0.25, 0.7, 0.2), 0.35, 0.1
        )
        for s in (1, -1):
            p.horn(
                "Hardware", [(-3.75, y, s * 0.52 * h), (-2.5, y, s * (h + 0.08)), (-0.1, y, s * (h + 0.1))], [0.36, 0.34, 0.3], 4, 0.7, Y
            )
    for y0, y1 in ((-6.8, -6.3), (-5.3, -4.1), (-3.1, -1.9), (-0.9, 0.4), (1.4, 2.8)):
        p.slab(
            "Secondary",
            frame((-3.6, (y0 + y1) / 2, 0), (0, -1, 0), (0, 0, 1)),
            box(-(y1 - y0) / 2, -0.4 * H(y0), (y1 - y0) / 2, 0.4 * H(y0), 0.3),
            0.2,
            0.08,
        )
        for z in (-0.3, 0.3):
            for y in (y0 + 0.25, y1 - 0.25):
                nail(-3.82, y, z * H(y0), (-1, 0, 0), 0.14)
    # ---- the rear end: a collar with a hole that the tail of the missile stands out of
    frame_band(p, "Primary", -8.6, -6.8, 0, 2.0)
    frame_band(p, "Accent", -7.15, -6.7, 0.22, 2.0)
    frame_band(p, "Accent", -8.75, -8.3, 0.22, 2.0)
    frame_band(p, "Hardware", -9.0, -8.7, -0.25, 1.9)
    tube(p, "Gold", [(-9.3, 1.75), (-9.3, 2.1), (-8.95, 2.25), (-8.95, 1.75)], 32, Matrix.Translation((MX, 0, 0)))
    for y in (-8.55, -6.9):
        pts = octa(y, 0.24)
        for i in range(8):
            x, z = pts[i]
            x2, z2 = pts[(i + 1) % 8]
            for k in (0.25, 0.75):
                nail(x + (x2 - x) * k, y, z + (z2 - z) * k, (z2 - z, 0, x - x2), 0.15)
            spun(p, "Gold", (x, y - 0.3, z), (x, y + 0.3, z), [(0, 0.26), (0.2, 0.36), (0.8, 0.36), (1, 0.26)], 8)
    f = face((3.72, -7.75, 0), Y, Z, X)
    p.slab("Secondary", f, [(-0.45, -1.1), (0.45, -1.1), (0.5, 0.4), (0, 1.25), (-0.5, 0.4)], 0.18, 0.06)
    for z in (-0.8, -0.3, 0.2):
        p.slab("Hardware", frame((3.86, -8.1, z), Y, Z), box(0, 0, 0.7, 0.18, 0.05), 0.14, 0.03)
    # ---- the front: a closed collar of black steel that the missile's nose comes out of
    frame_band(p, "Primary", 2.95, 6.7, 0, 1.95)
    frame_band(p, "Accent", 2.8, 3.4, 0.2)
    frame_band(p, "Accent", 6.45, 7.05, 0.2)
    frame_band(p, "Hardware", 7.0, 7.3, -0.3, 1.9)
    tube(p, "Gold", [(7.25, 1.75), (7.25, 2.2), (7.6, 2.05), (7.6, 1.75)], 32, Matrix.Translation((MX, 0, 0)))
    for i in range(12):
        a = TAU * i / 12
        p.horn(
            "Accent",
            [
                (MX + math.cos(a) * 2.1, 7.35, math.sin(a) * 2.1),
                (MX + math.cos(a) * 2.35, 8.0, math.sin(a) * 2.35),
                (MX + math.cos(a) * 2.05, 8.6, math.sin(a) * 2.05),
            ],
            [0.22, 0.15, 0.02],
            4,
        )
    for y in (3.1, 6.75):
        pts = octa(y, 0.24)
        for i in range(8):
            x, z = pts[i]
            x2, z2 = pts[(i + 1) % 8]
            for k in (0.18, 0.5, 0.82):
                nail(x + (x2 - x) * k, y, z + (z2 - z) * k, (z2 - z, 0, x - x2), 0.15)
            spun(p, "Gold", (x, y - 0.34, z), (x, y + 0.34, z), [(0, 0.26), (0.2, 0.36), (0.8, 0.36), (1, 0.26)], 8)

    # ---- the two lids, swung half open
    def lid(s, ang, y0, y1, name):
        def sec(y):
            h = H(y)
            base = Vector((-0.1, h + 0.05))
            out = [(0, 0), (2.55, 0.0), (3.8, -0.48 * h), (3.95, -0.82 * h)]
            inn = [(3.45, -0.8 * h), (3.3, -0.55 * h), (2.3, -0.48), (0, -0.48)]
            R = Matrix.Rotation(ang, 2)
            return [(base.x + (R @ Vector(v)).x, s * (base.y + (R @ Vector(v)).y)) for v in out + inn]

        def at(y, x, z):
            h = H(y)
            v = Matrix.Rotation(ang, 2) @ Vector((x, z))
            return V3(-0.1 + v.x, y, s * (h + 0.05 + v.y))

        prism(p, "Primary", sec, y0, y1)
        for y in (y0 + 0.2, y1 - 0.2):  # brass ribs around each end of the lid
            h = H(y)
            pipe(p, "Accent", [at(y, 0, 0.06), at(y, 2.6, 0.06), at(y, 3.86, -0.48 * h), at(y, 4.0, -0.84 * h)], 0.24, 6, 1)
            for x, z in ((0.6, 0.28), (1.6, 0.28), (3.3, -0.2 * h)):
                knob(p, "Gold", at(y, x, z), 0.17)
        mid = (y0 + y1) / 2
        h = H(mid)
        pipe(
            p,
            "Accent",
            [at(y0, 3.95, -0.84 * h), at(y1, 3.95, -0.84 * H(y1))] if False else [at(y0, 3.75, -0.84 * H(y0)), at(y1, 3.75, -0.84 * H(y1))],
            0.26,
            7,
            1,
        )
        # outside: a gothic panel with a pointed arch
        L = (y1 - y0) / 2 - 0.6
        for dx, ch, w, th in ((1.25, "Secondary", L, 0.1),):
            q_ = [at(mid - w, 0.5, 0.08), at(mid + w, 0.5, 0.08), at(mid + w, 1.6, 0.08), at(mid, 2.4, 0.08), at(mid - w, 1.6, 0.08)]
            n = (at(mid, 1, 1) - at(mid, 1, 0)).normalized()
            p.loft(ch, F, [[tuple(v - n * 0.05) for v in q_], [tuple(v + n * 0.14) for v in q_]], True)
            pipe(p, "Gold", [v + n * 0.16 for v in q_ + q_[:1]], 0.1, 6, 1)
        # inside: the red lining with brass tracery and teeth along the lip
        for k in (-0.55, 0, 0.55):
            y = mid + k * (y1 - y0) / 2
            h = H(y)
            pipe(p, "Secondary", [at(y, 0.2, -0.52), at(y, 2.2, -0.52), at(y, 3.15, -0.55 * h), at(y, 3.3, -0.78 * h)], 0.33, 6, 1)
            p.horn("Detail", [at(y, 3.55, -0.8 * h), at(y, 3.5, -0.96 * h), at(y, 3.2, -1.06 * h)], [0.2, 0.13, 0.02], 5)
        for y in (y0 + 0.9, y1 - 0.9):
            h = H(y)
            p.piston((-0.6, y, s * (h - 0.25)), at(y, 1.7, -0.5), 0.27, 0.5)
            spun(p, "Gold", at(y - 0.45, 0, 0), at(y + 0.45, 0, 0), [(0, 0.3), (0.15, 0.42), (0.85, 0.42), (1, 0.3)], 12)

    for s in (1, -1):
        for y0, y1 in ((-6.7, -2.9), (-1.7, 2.6)):
            lid(s, math.radians(30), y0, y1, "lid")

    # ---- gothic buttresses and pinnacles on the back, above and below
    def spire(x, y, z0, s, tall, w):
        R = lambda z, r: [(x + r * cx, y + r * cy, s * z) for cx, cy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        p.loft("Primary", F, [R(z0, w), R(z0 + tall * 0.5, w * 0.85)], True)
        p.loft("Accent", F, [R(z0 + tall * 0.46, w * 1.3), R(z0 + tall * 0.58, w * 1.3)], True)
        p.loft("Hardware", F, [R(z0 + tall * 0.58, w * 0.95), R(z0 + tall, 0.03)], True)
        knob(p, "Gold", (x, y, s * (z0 + tall)), 0.2)
        for dx, dy in ((-1, 0), (1, 0), (0, 1), (0, -1)):
            p.horn(
                "Accent",
                [
                    (x + dx * w, y + dy * w, s * (z0 + tall * 0.58)),
                    (x + dx * w * 1.25, y + dy * w * 1.25, s * (z0 + tall * 0.7)),
                    (x + dx * w * 1.05, y + dy * w * 1.05, s * (z0 + tall * 0.85)),
                ],
                [0.13, 0.09, 0.02],
                4,
            )

    for s in (1, -1):
        for y, tall in ((-7.8, 2.9), (-4.9, 2.2), (-2.3, 3.4), (1.2, 2.5)):
            h = H(y)
            spire(-2.3, y, h - 0.15, s, min(tall, 6.75 - h + 0.1), 0.46)
            p.horn(
                "Primary",
                [(-2.4, y, s * (h + 1.15)), (-3.5, y, s * (h + 0.5)), (-4.15, y, s * h * 0.72), (-4.0, y, s * h * 0.36)],
                [0.24, 0.3, 0.34, 0.34],
                4,
                0.8,
                Y,
            )
            spun(p, "Gold", (-4.0, y, s * h * 0.42), (-3.55, y, s * h * 0.34), [(0, 0.42), (0.5, 0.45), (1, 0.3)], 8)
        pipe(p, "Accent", [(-2.3, y, s * (H(y) + 0.25)) for y in (-7.8, -4.9, -2.3, 1.2, 3.0)], 0.17, 7, 1)
        # a pointed gable over the front collar
        fr = frame((-0.3, 4.9, s * H(4.9)), Y, (0, 0, s))
        w = [(-2.0, -0.25), (2.0, -0.25), (1.7, 0.5), (0, 1.9), (-1.7, 0.5)]
        if Vector(Y).cross(V3(0, 0, s)).x < 0:
            fr = frame((-0.3, 4.9, s * H(4.9)), (0, -1, 0), (0, 0, s))
        fr.translation = V3(-0.45, 4.9, s * H(4.9))
        p.slab("Primary", fr, w, 0.9, 0.18)
        pipe(
            p,
            "Gold",
            [V3(0.5, 4.9 + u, s * (H(4.9) + v)) for u, v in ((-1.9, 0.0), (-1.65, 0.55), (0, 1.85), (1.65, 0.55), (1.9, 0.0))],
            0.16,
            7,
            1,
        )
        knob(p, "Gold", (0, 4.9, s * (H(4.9) + 2.05)), 0.3)
    # ---- cradles that hold the missile
    for y in (-5.8, -3.4, 0.2, 2.4):
        for s in (1, -1):
            p.horn(
                "Accent",
                [(-3.0, y, s * 2.1), (-1.5, y, s * 1.75), (MX - 0.2, y, s * 1.66), (MX + 0.9, y, s * 1.3)],
                [0.36, 0.3, 0.24, 0.18],
                6,
            )
        spun(p, "Hardware", (-3.1, y, 0), (MX - 1.35, y, 0), [(0, 0.65), (0.3, 0.45), (0.8, 0.45), (1, 0.6)], 8)

    # ---- the missile: bone white with a red tip and brass rings
    def lathe(ch, prof, sides=32):
        p.loft(
            ch, F, [[(MX + math.cos(TAU * i / sides) * r, y, math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True
        )

    lathe("Ivory", [(-10.4, 1.05), (-9.8, 1.42), (7.4, 1.5), (8.7, 1.45)])
    lathe("Red", [(8.65, 1.47), (9.6, 1.25), (10.6, 0.85), (11.4, 0.42), (11.75, 0.12)])
    lathe("Gold", [(11.65, 0.16), (11.9, 0.14), (12.0, 0.02)], 10)
    lathe("Hardware", [(-11.5, 0.95), (-11.2, 0.75), (-10.35, 1.1)], 20)
    for y, ch, w in (
        (-10.0, "Accent", 0.4),
        (-6.2, "Red", 0.9),
        (-3.4, "Accent", 0.22),
        (-0.9, "Red", 0.3),
        (-0.4, "Accent", 0.18),
        (2.2, "Accent", 0.5),
        (8.5, "Gold", 0.35),
    ):
        tube(
            p,
            ch,
            [(y, 1.3), (y, 1.52), (y + 0.06, 1.6), (y + w - 0.06, 1.6), (y + w, 1.52), (y + w, 1.3)],
            32,
            Matrix.Translation((MX, 0, 0)),
        )
    for y in (-6.9, -4.8, 1.2, 3.2):
        for i in range(16):
            e, t = E2(TAU * (i + 0.5) / 16)
            p.rivet(face(e * 1.5 + V3(MX, y, 0), yv(1), t, e), 0, 0, 0, 0.09)
    for y0, y1 in ((-5.8, -4.6), (-2.9, -1.3), (0.6, 1.9)):  # hatches and script plates on the side that shows
        fr = face((MX + 1.47, (y0 + y1) / 2, 0), Y, Z, X)
        p.slab("Ivory", fr, box(-(y1 - y0) / 2, -0.55, (y1 - y0) / 2, 0.55, 0.25), 0.14, 0.05)
        for u in (-1, 1):
            for v in (-1, 1):
                p.rivet(fr, u * ((y1 - y0) / 2 - 0.2), v * 0.36, 0.14, 0.09)
        for i in range(3):
            p.slab(
                "Secondary",
                frame((MX + 1.61, y0 + 0.25, 0.2 - i * 0.25), Y, Z),
                box(0, 0, (y1 - y0 - 0.5) * (1, 0.7, 0.85)[i], 0.09),
                0.04,
                0.01,
            )
    for i in range(4):
        e, t = E2(math.pi / 4 + i * math.pi / 2)
        o = V3(MX, 0, 0)
        fr = frame(o + e * 1.3 - t * 0.1, yv(1), e) if yv(1).cross(e).dot(t) > 0 else frame(o + e * 1.3 + t * 0.1, yv(1), e)
        p.slab("Ivory", fr, [(-10.2, 0), (-6.2, 0), (-10.3, 2.95), (-11.9, 2.95), (-11.1, 1.3)], 0.2, 0.06)
        pipe(p, "Red", [o + e * 1.35 + yv(-6.1), o + e * 4.25 + yv(-10.3), o + e * 4.25 + yv(-11.9)], 0.17, 7, 1)
    for i in range(4):
        e, t = E2(math.pi / 4 + i * math.pi / 2)
        o = V3(MX, 0, 0)
        fr = frame(o + e * 1.35 - t * 0.08, yv(1), e) if yv(1).cross(e).dot(t) > 0 else frame(o + e * 1.35 + t * 0.08, yv(1), e)
        p.slab("Red", fr, [(7.55, 0), (10.0, 0), (8.3, 1.35), (7.55, 1.35)], 0.16, 0.05)
        pipe(p, "Gold", [o + e * 1.4 + yv(10.1), o + e * 2.75 + yv(8.3), o + e * 2.75 + yv(7.55)], 0.09, 6, 1)

    # ---- the chains: two loops crossed around the front collar
    def surf(th, y, k):
        d = Vector((math.cos(th), math.sin(th)))
        pts = octa(y, k)
        for i in range(8):
            a, c = Vector(pts[i]), Vector(pts[(i + 1) % 8])
            e = c - a
            den = d.x * e.y - d.y * e.x
            if abs(den) < 1e-6:
                continue
            t = (a.x * e.y - a.y * e.x) / den
            u = (a.x * d.y - a.y * d.x) / den
            if t > 0 and -1e-6 <= u <= 1 + 1e-6:
                return V3(d.x * t, y, d.y * t)
        return V3(d.x * 4, y, d.y * 4)

    def chain(q, pts, ch="Detail", size=0.55, wire=0.15):
        P = _curve([Vector(v) for v in pts], 3)
        total = sum((c - a).length for a, c in zip(P, P[1:]))
        n = int(total / (size * 1.25))
        step = total / n
        acc = 0
        i = 0
        k = 0
        while k < n and i < len(P) - 1:
            L = (P[i + 1] - P[i]).length
            if acc + L < step * (k + 0.5):
                acc += L
                i += 1
                continue
            d = (P[i + 1] - P[i]).normalized()
            m = P[i] + d * (step * (k + 0.5) - acc)
            side = m - V3(0, m.y, 0)
            u = d.cross(side).normalized()
            w = u.cross(d)
            v = u if k % 2 == 0 else w
            q.loop(ch, [m + d * (math.cos(t) * size) + v * (math.sin(t) * size * 0.62) for t in [TAU * j / 10 for j in range(7)]], wire, 4)
            k += 1

    from kit.kit import _curve

    for s in (1, -1):
        for dk in (0,):
            pts = [surf(TAU * i / 32, 4.9 + s * 1.75 * math.sin(TAU * i / 32), 0.42 + (0.22 if s > 0 else 0)) for i in range(33)]
            chain(p, pts, "Detail", 0.66, 0.23)
    # two more chains that hang from the collar to the rear, over the lids' hinges
    for s in (1, -1):
        chain(p, [(-2.9, 3.0, s * (H(3.0) + 0.2)), (-3.4, 1.0, s * (H(1) - 0.5)), (-4.0, -2.8, s * (H(-3) * 0.62))], "Detail", 0.42, 0.12)
    # ---- the wax: a great seal where the chains cross, and smaller ones above and below, all run down the steel
    w_ = b.node("wax")

    def blob(q, at, u, v, R, th, seed, ch="Glow", n=44):
        at, u, v = Vector(at), Vector(u).normalized(), Vector(v).normalized()
        w = u.cross(v)
        d = random.Random(seed)
        ph = [d.uniform(0, 6) for _ in range(3)]

        def rad(a):
            return R * (1 + 0.09 * math.sin(3 * a + ph[0]) + 0.06 * math.sin(7 * a + ph[1]) + 0.04 * math.sin(13 * a + ph[2]))

        q.loft(
            ch,
            F,
            [
                [tuple(at + (u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)) * rad(TAU * i / n) * k + w * z) for i in range(n)]
                for k, z in (
                    (0.92, -th * 0.2),
                    (1.0, th * 0.25),
                    (0.95, th * 0.7),
                    (0.82, th),
                    (0.72, th * 0.8),
                    (0.55, th * 0.86),
                    (0.38, th * 0.9),
                    (0.2, th * 0.86),
                    (0.03, th * 0.9),
                )
            ],
            True,
        )

    def run(q, pts, r, bulb, ch="Glow"):
        P = pipe(q, ch, pts, lambda t: r * (1 - 0.45 * t + 0.12 * math.sin(t * 19)), 8, 4)
        e = P[-1]
        spun(q, ch, e + V3(0, 0, bulb * 1.4), e - V3(0, 0, bulb), [(0, r * 0.4), (0.45, bulb * 0.8), (0.72, bulb), (1, bulb * 0.15)], 10)
        return list(e - V3(0, 0, bulb))

    SX = 3.7 + 0.62
    blob(w_, (SX - 0.1, 4.9, 0), Y, Z, 1.95, 0.7, 3)
    tips = []
    # the stamp: a ring, a crown and a sword, pressed up from the wax
    s_ = b.node("sigil")
    at = lambda u, v: V3(SX + 0.66, 4.9 + u * 0.86, v * 0.86)
    pipe(s_, "Glow", [at(math.cos(TAU * i / 36) * 1.34, math.sin(TAU * i / 36) * 1.34) for i in range(37)], 0.13, 7, 1)
    pipe(
        s_,
        "Glow",
        [
            at(u, v)
            for u, v in ((-0.85, 0.15), (-0.9, 1.05), (-0.42, 0.55), (0, 1.25), (0.42, 0.55), (0.9, 1.05), (0.85, 0.15), (-0.85, 0.15))
        ],
        0.14,
        7,
        1,
    )
    pipe(s_, "Glow", [at(0, 0.15), at(0, -1.3)], 0.2, 7, 1)
    pipe(s_, "Glow", [at(-0.65, -0.3), at(0.65, -0.3)], 0.14, 7, 1)
    for u in (-0.95, 0.95):
        knob(s_, "Glow", at(u, -0.75), 0.2)
    for i, (u, L, r, bulb) in enumerate(((-1.35, 1.9, 0.3, 0.3), (-0.5, 3.0, 0.38, 0.4), (0.4, 1.2, 0.28, 0.28), (1.25, 2.4, 0.32, 0.34))):
        y = 4.9 + u
        z0 = -1.25 - 0.3 * math.cos(u)
        h = H(y)
        tips.append(
            run(
                w_,
                [
                    (SX + 0.02, y, z0),
                    (3.86, y + 0.05, -0.52 * h),
                    (3.55, y + 0.06, -0.52 * h - L * 0.35),
                    (3.35, y + 0.02, max(-h - 0.5, -0.52 * h - L)),
                ],
                r,
                bulb,
            )
        )
    for s in (1, -1):
        z = s * (H(4.9) + 0.12)
        blob(w_, (1.6, 4.9 + s * 1.0, z), (1, 0, 0), (0, s, 0), 1.0, 0.42, 11 + s)
    tips.append(
        run(
            w_,
            [(1.9, 5.9, H(5.9) + 0.25), (2.75, 6.05, H(6.05) * 0.93), (3.85, 6.1, H(6.1) * 0.55), (3.95, 6.15, H(6.1) * 0.34)],
            0.28,
            0.3,
        )
    )
    tips.append(run(w_, [(1.4, 3.85, -H(3.85) - 0.3), (1.6, 3.9, -H(3.9) - 0.9), (1.62, 3.9, -H(3.9) - 1.35)], 0.36, 0.34))
    tips.append(run(w_, [(2.6, 4.35, -H(4.35) - 0.2), (2.7, 4.4, -H(4.35) - 0.7)], 0.26, 0.26))
    # wax that has run onto the lining and the rails below, and pools in the trough
    for y, L, r in ((-5.4, 0.9, 0.24), (-3.6, 1.3, 0.3), (1.6, 0.8, 0.26)):
        h = H(y)
        tips.append(run(w_, [(0.05, y - 0.7, -h + 0.25), (0.25, y, -h + 0.05), (0.34, y + 0.08, -h - 0.3), (0.34, y + 0.1, -h - L)], r, r))
    for y, R in ((-4.8, 0.9), (-1.9, 1.2), (1.6, 0.8)):
        blob(w_, (-1.0, y, -H(y) + 0.72), (1, 0, 0), (0, 1, 0), R, 0.2, int(y * 10) % 97)
    b.spots["tips"] = tips
    b.spots["seal"] = [SX + 0.6, 4.9, 0]
    # ---- the arm to the mech
    lug(p, (-8, -1.2, 0), (-5.6, -1.2, 0), 2.5)
    p.slab("Hardware", frame((-5.65, -1.2, 0), (0, 1, 0), (0, 0, 1)), box(-2.0, -1.7, 2.0, 1.7, 0.7), 0.9, 0.2)
    p.slab("Accent", frame((-4.75, -1.2, 0), (0, 1, 0), (0, 0, 1)), box(-2.6, -2.2, 2.6, 2.2, 0.9), 0.5, 0.14)
    p.slab("Primary", frame((-4.3, -1.2, 0), (0, 1, 0), (0, 0, 1)), box(-2.9, -1.5, 2.9, 1.5, 0.5), 0.75, 0.2)
    for y in (-2.9, 0.5):
        for z in (-1.6, 1.6):
            p.bolt(face((-4.75, y, z), Y, Z, (-1, 0, 0)), 0, 0, 0, 0.26)
        pipe(
            p,
            "Red",
            [(-5.5, y, 1.9 if y < 0 else -1.9), (-4.6, y * 1.5, 2.9 if y < 0 else -2.9), (-3.7, y * 2.0, 2.6 if y < 0 else -2.6)],
            0.17,
            8,
            4,
        )
    chips(p, 34, 3, "Primary", 0.7)
    b.shine = dict(
        Primary=(0.72, 0.34),
        Secondary=(0.3, 0.5),
        Accent=(0.92, 0.44),
        Detail=(0.85, 0.34),
        Gold=(0.95, 0.4),
        Red=(0.35, 0.35),
        Ivory=(0.12, 0.42),
        Hardware=(0.6, 0.45),
        Copper=(0.9, 0.35),
    )
    return b
