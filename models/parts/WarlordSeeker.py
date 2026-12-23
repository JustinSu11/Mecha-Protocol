"""Warlord seeker, "Bounty Hunter". A whaler's harpoon gun on its swivel fork: a slim barrel with a black barbed harpoon, two chain reels, spare harpoons, wanted posters and trophy tags, and a gimbal compass as its eye. Mech at -x, muzzle +y"""

from kit.specials import *  # noqa: F403

GRADE = "Warlord"
LEFT = True  # on the left of a mech it is a model of its own, the mirror image of this one
PAINTS = dict(
    Primary="#2e2b92",
    Secondary="#c9d2e2",
    Accent="#1c1a4a",
    Hardware="#131318",
    Detail="#565a66",
    Gold="#d9a03a",
    Ivory="#e6d6ac",
    Red="#8c1f2c",
    Copper="#ffae1e",
)
MESHES = meshes({"Accent.LampA": [("needle", None)], "Primary.LampB": [("reelA", None)]})
GLOW = "#5a5cff"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("WarlordSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    V3 = Vector
    rr = random.Random(7)
    D = math.radians
    Zv = V3((0, 0, 1))
    Xv = V3((1, 0, 0))
    Yv = V3((0, 1, 0))
    BZ = 0.85
    AX = Matrix.Translation((0, 0, BZ))

    def rbox(q, ch, x0, x1, y0, y1, z0, z1, c=0.14):
        q.slab(ch, frame((x0, y0, z0), Y, Z), box(0, 0, y1 - y0, z1 - z0, c), x1 - x0, min(0.08, (x1 - x0) * 0.3))

    def riv(at, n, r=0.085, q=p):
        q.rivet(along(V3(at), V3(at) + V3(n)), 0, 0, 0, r, True)

    def ringx(q, ch, c, R, r, axis=X, n=18, sides=6):
        a = V3(axis).normalized()
        u = a.orthogonal().normalized()
        v = a.cross(u)
        q.loop(ch, [V3(c) + (u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)) * R for i in range(n)], r, sides)

    def chain(q, pts, L=0.46, r=0.085, ch="Detail"):
        from kit.kit import _curve

        P = _curve([V3(x) for x in pts], 10)
        d = [0]
        for a, c in zip(P, P[1:]):
            d.append(d[-1] + (c - a).length)
        n = max(1, int(d[-1] / (L * 0.72)))
        for k in range(n):
            s = (k + 0.5) * d[-1] / n
            i = max(0, min(len(P) - 2, next((j for j in range(len(d) - 1) if d[j + 1] >= s), len(P) - 2)))
            t = (P[i + 1] - P[i]).normalized()
            c = P[i] + t * (s - d[i])
            u = t.orthogonal().normalized()
            w = u if k % 2 else t.cross(u)
            q.loop(ch, [c + t * (math.cos(TAU * j / 10) * L * 0.62) + w * (math.sin(TAU * j / 10) * L * 0.34) for j in range(10)], r, 5)

    def harpoon(q, a, c, r=0.2, head=1.0):
        """A toggle harpoon from its butt a to its point c: a shank with a ring, a broad barbed head, a second pair of barbs."""
        a, c = V3(a), V3(c)
        d = (c - a).normalized()
        L = (c - a).length
        u = Zv - d * d.dot(Zv)
        u.normalize()
        s = d.cross(u)
        spun(q, "Hardware", a, c - d * 1.3 * head, [(0, r * 0.8), (0.02, r * 1.3), (0.05, r), (1, r * 0.85)], 10)
        ringx(q, "Detail", a - d * r * 1.6, r * 1.5, r * 0.45, tuple(s), 12, 5)
        for k in (0.12, 0.62):
            spun(q, "Gold", a + d * L * k, a + d * (L * k + 0.25), [(0, r), (0.3, r * 1.45), (0.7, r * 1.45), (1, r)], 10)
        h = c - d * 1.6 * head
        H = 1.6 * head
        w = 0.66 * head
        for v in (u, s):
            q.slab(
                "Hardware",
                frame(h, d, v),
                [
                    (0, -r * 0.7),
                    (H * 0.2, -w * 0.34),
                    (-H * 0.28, -w),
                    (H * 0.5, -w * 0.66),
                    (H, 0),
                    (H * 0.5, w * 0.66),
                    (-H * 0.28, w),
                    (H * 0.2, w * 0.34),
                    (0, r * 0.7),
                ],
                0.09 * head + 0.03,
                0.025,
                both=True,
            ) if v is u else q.slab(
                "Hardware",
                frame(h + d * 0.1, d, v),
                [
                    (0, -r * 0.6),
                    (-H * 0.12, -w * 0.5),
                    (H * 0.48, -w * 0.34),
                    (H * 0.86, 0),
                    (H * 0.48, w * 0.34),
                    (-H * 0.12, w * 0.5),
                    (0, r * 0.6),
                ],
                0.08,
                0.022,
                both=True,
            )
        for v in (u, s):
            for k in (-1, 1):
                pipe(
                    q, "Secondary", [h - d * H * 0.28 + v * w * k, h + d * H * 0.5 + v * w * 0.66 * k, h + d * H], 0.05 * head + 0.012, 5, 1
                )

    # ---- the barrel: octagonal at the breech, ringed, a flared muzzle
    spun(p, "Primary", (0, -2.2, BZ), (0, 2.2, BZ), [(0, 1.0), (0.1, 1.04), (0.8, 0.86), (1, 0.84)], 8)
    spun(p, "Hardware", (0, 2.2, BZ), (0, 5.9, BZ), [(0, 0.76), (1, 0.62)], 24)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        pipe(
            p,
            "Primary",
            [V3((math.cos(a) * 0.76, 2.3, BZ + math.sin(a) * 0.76)), V3((math.cos(a) * 0.64, 5.8, BZ + math.sin(a) * 0.64))],
            0.12,
            6,
            1,
        )
    for y, r, w, ch in (
        (2.0, 1.05, 0.45, "Gold"),
        (3.45, 0.92, 0.26, "Detail"),
        (4.4, 0.9, 0.26, "Detail"),
        (5.15, 0.86, 0.3, "Gold"),
        (5.85, 0.9, 0.3, "Hardware"),
    ):
        hoop(p, ch, y, y + w, 0.55, r, 0.07, 28, AX)
        for i in range(10):
            a = TAU * i / 10 + 0.3
            riv((math.cos(a) * r, y + w / 2, BZ + math.sin(a) * r), (math.cos(a), 0, math.sin(a)), 0.065)
    tube(p, "Gold", [(6.15, 0.36), (6.15, 0.68), (6.5, 0.72), (6.8, 0.92), (7.0, 0.9), (7.0, 0.62), (6.7, 0.42)], 32, AX)
    tube(p, "Hardware", [(5.9, 0.34), (5.9, 0.4), (6.95, 0.4), (6.95, 0.34)], 20, AX)
    # the harpoon in it: black, barbed, its head well out of the muzzle
    harpoon(p, (0, 4.6, BZ), (0, 10.0, BZ), 0.3, 1.75)
    ringx(p, "Gold", (0, 7.3, BZ), 0.38, 0.11, Y, 14, 6)
    spun(p, "Gold", (0, 7.55, BZ), (0, 7.9, BZ), [(0, 0.34), (0.5, 0.46), (1, 0.3)], 12)
    # indigo light in slits along the breech
    for i, a in enumerate((D(45), D(0), D(-45), D(135), D(225))):
        for y in (-1.5, -0.6, 0.3, 1.2):
            r = 1.02 - (y + 2.2) * 0.04
            n = V3((math.cos(a), 0, math.sin(a)))
            o = V3((0, y, BZ)) + n * r * 0.92
            f = face(o, Y, (-n.z, 0, n.x), n)
            p.slab("Gold", f, box(-0.3, -0.2, 0.3, 0.2, 0.09), 0.08, 0.02)
            p.slab("Glow", f @ Matrix.Translation((0, 0, 0.06)), box(-0.21, -0.09, 0.21, 0.09, 0.06), 0.06, 0.015)
    # the breech block with its lock: hammer, nipple, trigger rod, a brass grip ring at the back
    spun(p, "Hardware", (0, -5.6, BZ), (0, -2.2, BZ), [(0, 0.7), (0.06, 1.2), (0.14, 1.3), (0.86, 1.3), (0.93, 1.18), (1, 1.05)], 8)
    for y in (-5.2, -2.75):
        hoop(p, "Gold", y, y + 0.42, 1.0, 1.44, 0.1, 8, AX)
    for y in (-4.5, -3.5):
        for i in range(8):
            a = TAU * i / 8 + TAU / 16
            riv((math.cos(a) * 1.24, y, BZ + math.sin(a) * 1.24), (math.cos(a), 0, math.sin(a)), 0.11)
    p.horn("Gold", [(0, -3.9, BZ + 1.25), (0, -4.3, BZ + 1.95), (0, -4.95, BZ + 2.2), (0, -5.3, BZ + 1.95)], [0.36, 0.26, 0.2, 0.09], 8)
    spun(p, "Detail", (0, -3.3, BZ + 1.2), (0, -3.3, BZ + 1.75), [(0, 0.3), (0.4, 0.3), (0.5, 0.18), (1, 0.14)], 10)
    pipe(p, "Detail", [(0.5, -4.9, BZ - 1.1), (0.5, -6.2, BZ - 1.55), (0.3, -6.6, BZ - 1.2)], 0.11, 6, 3)
    spun(p, "Gold", (0, -5.6, BZ), (0, -6.2, BZ), [(0, 0.8), (0.4, 0.5), (1, 0.42)], 16)
    ringx(p, "Gold", (0, -6.75, BZ), 0.62, 0.17, X, 20, 8)
    # a small open sight near the muzzle and a leaf sight at the breech
    for y, h in ((-2.3, 0.55), (5.3, 0.45)):
        pipe(p, "Gold", [(0, y, BZ + 0.8), (0, y, BZ + 0.9 + h)], 0.09, 6, 1)
        ringx(p, "Gold", (0, y, BZ + 1.15 + h), 0.25, 0.06, Y, 12, 5)
    # ---- the swivel fork and the bearing to the mech
    spun(p, "Hardware", (-1.9, -1.9, -1.2), (0.0, -1.9, -1.2), [(0, 0.7), (1, 0.6)], 16)
    for s in (-1, 1):
        p.bent(
            "Detail",
            [(s * 0.3, -1.9, -1.5), (s * 1.1, -1.9, -0.7), (s * 1.3, -1.9, 0.3), (s * 1.3, -1.9, BZ + 0.05)],
            [0.9, 0.8, 0.7, 0.75],
            0.28,
            (0, 1, 0),
            0.06,
        )
        spun(p, "Gold", (s * 1.2, -1.9, BZ), (s * 1.7, -1.9, BZ), [(0, 0.5), (0.55, 0.5), (0.6, 0.32), (1, 0.26)], 16)
        p.bolt(frame((s * 1.7, -1.9, BZ), (0, s, 0), Z), 0, 0, 0, 0.18, "Detail")
    lug(p, (-3.6, -1.9, -0.6), (-1.55, -1.9, -0.6), 1.4)

    # ---- two chain reels, with their chains: one under the breech, one at the tail
    def reel(name, c, R, w):
        c = V3(c)
        q = b.node(name, tuple(c), None, 0.03)
        for s in (-1, 1):
            x = s * w / 2
            ringx(q, "Gold", (x, 0, 0), R, 0.13, X, 28, 7)
            ringx(q, "Primary", (x, 0, 0), R * 0.82, 0.14, X, 24, 6)
            for i in range(6):
                a = TAU * i / 6 + (0 if s > 0 else 0.3)
                e = V3((0, math.cos(a), math.sin(a)))
                q.bent(
                    "Primary",
                    [(x, 0, 0), V3((x, 0, 0)) + e * R * 0.5, V3((x, 0, 0)) + e * R * 0.95],
                    [0.3, 0.2, 0.32],
                    0.14,
                    tuple(Xv.cross(e)),
                    0.03,
                )
                riv((x + s * 0.1, e.y * R * 0.82, e.z * R * 0.82), (s, 0, 0), 0.09, q)
            spun(q, "Gold", (x - s * 0.1, 0, 0), (x + s * 0.28, 0, 0), [(0, R * 0.3), (0.6, R * 0.3), (0.7, R * 0.17), (1, R * 0.12)], 8)
        spun(q, "Hardware", (-w / 2, 0, 0), (w / 2, 0, 0), [(0, R * 0.56), (1, R * 0.56)], 14)
        n = 6
        for k in range(n):
            x = -w / 2 + 0.2 + (w - 0.4) * k / (n - 1)
            for ring_, rad_ in ((0, R * 0.66), (1, R * 0.82)):
                if ring_ and k % 2:
                    continue
                m = int(TAU * rad_ / 0.4)
                for i in range(m):
                    a = TAU * i / m + k * 0.2
                    e = V3((0, math.cos(a), math.sin(a)))
                    t = V3((0, -math.sin(a), math.cos(a)))
                    w_ = e if i % 2 else Xv
                    o = V3((x, 0, 0)) + e * rad_
                    q.loop(
                        "Detail", [o + t * (math.cos(TAU * j / 8) * 0.28) + w_ * (math.sin(TAU * j / 8) * 0.15) for j in range(8)], 0.055, 4
                    )
        for s in (-1, 1):
            pipe(p, "Detail", [c + V3((s * (w / 2 + 0.3), 0, 0)), c + V3((s * (w / 2 + 0.3), 0.2, 1.2 if c.z < 0 else 0.8))], 0.16, 6, 1)

    R1, R2 = (0, -4.3, -2.2), (0, -8.2, -0.6)
    reel("reelA", R1, 1.55, 1.7)
    reel("reelB", R2, 1.45, 1.5)
    rbox(p, "Hardware", -0.45, 0.45, -8.4, -2.0, -0.55, -0.15, 0.1)
    p.bent("Primary", [(0, -8.2, -0.5), (0, -7.0, 0.2), (0, -5.6, BZ)], [0.7, 0.6, 0.7], 0.24, (1, 0, 0), 0.05)
    chain(p, [(0, -8.2, 0.75), (0.2, -7.2, -0.2), (0.3, -6.0, -0.95), (0, -4.6, -0.75)])
    chain(p, [(0, -3.6, -3.5), (0.1, -1.0, -2.3), (0.15, 2.4, -0.95), (0.1, 5.2, -0.35), (0, 6.6, -0.25), (0, 7.3, BZ - 0.42)], 0.5, 0.09)
    for y in (2.6, 5.2):
        pipe(p, "Gold", [(0, y, BZ - 0.7), (0, y, -0.75 if y < 3 else -0.6)], 0.11, 6, 1)
        ringx(p, "Gold", (0.05, y, -0.95 if y < 3 else -0.55), 0.34, 0.08, Y, 12, 5)
    # ---- the compass on the outer side, in two gimbal rings: the eye
    C = V3((2.6, -1.35, 0.55))
    CR = 1.55

    def cx(q, ch, x0, x1, prof, n=44):
        spun(q, ch, (x0, C.y, C.z), (x1, C.y, C.z), prof, n)

    cx(
        p,
        "Gold",
        1.75,
        C.x + 0.42,
        [
            (0, 0.6),
            (0.12, CR * 0.72),
            (0.45, CR - 0.05),
            (0.55, CR + 0.06),
            (0.95, CR + 0.1),
            (1, CR - 0.02),
            (1, CR - 0.2),
            (0.4, CR - 0.24),
        ],
    )
    cx(p, "Accent", C.x - 0.1, C.x + 0.17, [(0, CR - 0.2), (1, CR - 0.22)], 14)
    for i in range(32):
        a = TAU * i / 32
        e = V3((0, math.cos(a), math.sin(a)))
        long = 0.34 if i % 8 == 0 else 0.24 if i % 4 == 0 else 0.13
        pipe(
            p,
            "Ivory",
            [V3((C.x + 0.19, C.y, C.z)) + e * (CR - 0.3), V3((C.x + 0.19, C.y, C.z)) + e * (CR - 0.3 - long)],
            0.04 if i % 4 else 0.06,
            4,
            1,
        )
    for i in range(8):
        a = TAU * i / 8
        e = V3((0, math.cos(a), math.sin(a)))
        t = V3((0, -math.sin(a), math.cos(a)))
        o = V3((C.x + 0.17, C.y, C.z))
        L = 0.92 if i % 2 == 0 else 0.62
        p.slab("Detail" if i % 2 == 0 else "Primary", frame(o, e, t), [(0, -0.16), (L, 0), (0, 0.16)], 0.05 + 0.02 * (i % 2 == 0), 0.012)
    tube_ = Matrix.Translation((0, 0, 0))
    ringx(p, "Glow", (C.x + 0.2, C.y, C.z), 0.42, 0.035, X, 30, 5)
    for i in range(12):
        a = TAU * i / 12 + 0.26
        riv((C.x + 0.45, C.y + math.cos(a) * (CR - 0.06), C.z + math.sin(a) * (CR - 0.06)), (1, 0, 0), 0.09)
    # the gimbals: an inner ring pivoting front and back, an outer ring pivoting top and bottom, on a bracket from the fork
    ringx(p, "Detail", (C.x + 0.1, C.y, C.z), CR + 0.34, 0.12, X, 40, 8)
    ringx(p, "Gold", (C.x + 0.1, C.y, C.z), CR + 0.76, 0.17, X, 44, 8)
    for s in (-1, 1):
        spun(p, "Gold", (C.x + 0.1, C.y + s * (CR + 0.02), C.z), (C.x + 0.1, C.y + s * (CR + 0.42), C.z), [(0, 0.2), (1, 0.2)], 10)
        p.ball("Gold", (C.x + 0.1, C.y + s * (CR + 0.34), C.z), 0.24, 10)
        spun(
            p,
            "Gold",
            (C.x + 0.1, C.y, C.z + s * (CR + 0.3)),
            (C.x + 0.1, C.y, C.z + s * (CR + 0.86)),
            [(0, 0.2), (0.7, 0.2), (0.75, 0.32), (1, 0.26)],
            10,
        )
    pipe(p, "Hardware", [(1.3, -1.9, BZ), (2.0, -1.5, BZ - 0.9), (C.x + 0.1, C.y, C.z - CR - 0.75)], 0.22, 8, 4)
    b.spots["compass"] = [C.x + 0.42, C.y, C.z, CR - 0.25]
    nd = b.node("needle", (C.x + 0.36, C.y, C.z), None, 0.01)
    nd.slab("Copper", frame((0, 0, 0), Y, Z), [(0, -0.36), (0.45, -0.22), (1.34, 0), (0.45, 0.22), (0, 0.36)], 0.12, 0.03)
    nd.slab("Secondary", frame((0, 0, 0), Y, Z), [(-1.0, 0), (-0.55, -0.14), (0, -0.26), (0, 0.26), (-0.55, 0.14)], 0.1, 0.025)
    spun(nd, "Gold", (-0.05, 0, 0), (0.3, 0, 0), [(0, 0.3), (0.5, 0.3), (0.7, 0.2), (1, 0.06)], 14)
    # ---- spare harpoons strapped along the flank, under the compass side and over the top
    for x, z, y0, y1 in ((1.75, -1.85, -6.4, 7.0), (1.35, -2.75, -5.6, 6.0)):
        harpoon(p, (x, y0, z), (x, y1, z), 0.16, 0.8)
    for y in (-0.1, 3.6):
        rbox(p, "Red", 1.05, 2.05, y - 0.16, y + 0.16, -3.1, -1.55, 0.28)
        p.bolt(frame((2.05, y, -1.85), Y, Z), 0, 0, 0, 0.14, "Gold")
        p.bolt(frame((2.05, y, -2.75), Y, Z), 0, 0, 0, 0.14, "Gold")
        pipe(p, "Hardware", [(1.2, y, -1.6), (0.55, y, -0.9), (0, y, BZ - 0.7)], 0.13, 6, 3)
    harpoon(p, (-0.95, -5.0, BZ + 1.5), (-0.95, 3.6, BZ + 1.5), 0.14, 0.7)
    for y in (-2.45, 1.4):
        pipe(p, "Detail", [(-0.95, y, BZ + 1.5), (-0.5, y, BZ + 0.8)], 0.15, 6, 1)
        ringx(p, "Gold", (-0.95, y, BZ + 1.5), 0.25, 0.09, Y, 12, 5)
    # ---- wanted posters riveted on plates in a row under the barrel
    pipe(p, "Gold", [(0.75, 0.5, BZ - 0.95), (0.75, 6.2, BZ - 0.95)], 0.11, 8, 1)
    for y in (0.8, 3.0, 5.6):
        pipe(p, "Gold", [(0.75, y, BZ - 0.95), (0.15, y, BZ - 0.6)], 0.09, 6, 1)
    for i in range(4):
        y = 1.35 + i * 1.42
        tilt = (-0.15, 0.18, -0.09, 0.2)[i]
        f = face((0.82, y, BZ - 1.85 + (0.06, -0.14, 0.08, -0.1)[i]), Y, Z, X) @ Matrix.Rotation(tilt, 4, "Z")
        p.slab("Detail", f, box(-0.66, -0.84, 0.66, 0.84, 0.1), 0.1, 0.025)
        p.slab(
            "Ivory",
            f @ Matrix.Translation((0, -0.03, 0.09)),
            [(-0.56, -0.72), (-0.2, -0.68), (0.1, -0.74), (0.56, -0.7), (0.54, 0.72), (-0.56, 0.74)],
            0.07,
            0.012,
        )
        g = f @ Matrix.Translation((0, 0, 0.15))
        p.slab("Hardware", g, box(-0.42, 0.42, 0.42, 0.62), 0.05, 0.01)
        head = [(math.cos(TAU * j / 10) * 0.2, 0.1 + math.sin(TAU * j / 10) * 0.22) for j in range(10)]
        p.slab("Hardware", g, head, 0.05, 0.01)
        p.slab("Hardware", g, [(-0.38, -0.34), (0.38, -0.34), (0.3, -0.14), (0, -0.08), (-0.3, -0.14)], 0.05, 0.01)
        if i % 2 == 0:
            p.slab("Hardware", g, [(-0.34, 0.26), (0.34, 0.26), (0.18, 0.36), (-0.18, 0.36)], 0.06, 0.01)
        p.slab("Red", g, box(-0.44, -0.52, 0.44, -0.42), 0.05, 0.01)
        p.slab("Hardware", g, box(-0.3, -0.66, 0.3, -0.6), 0.05, 0.01)
        if i == 0:
            for s in (-1, 1):
                p.slab(
                    "Red",
                    g @ Matrix.Translation((0, 0, 0.05)) @ Matrix.Rotation(s * 0.8, 4, "Z"),
                    box(-0.66, -0.07, 0.66, 0.07),
                    0.06,
                    0.012,
                )
        for s in (-1, 1):
            p.bolt(f, s * 0.42, 0.76, 0.16, 0.1, "Gold")
            pipe(p, "Detail", [(0.76, y + s * 0.42, BZ - 0.95), (0.86, y + s * 0.42, BZ - 1.1)], 0.06, 5, 1)
    # ---- the trophy tags on their chain, hanging from the muzzle end
    tg = b.node("tags", (0, 6.15, BZ - 0.95), None, 0.02)
    ringx(tg, "Gold", (0, 0, 0), 0.24, 0.08, Y, 12, 5)
    chain(tg, [(0, 0, -0.2), (0.15, 0.25, -1.0), (0.1, 0.1, -1.9)], 0.36, 0.06, "Gold")
    for k, (dy, dz, ch) in enumerate(((-0.35, -2.5, "Secondary"), (0.3, -2.75, "Gold"), (0.7, -2.25, "Secondary"), (-0.75, -1.95, "Gold"))):
        x = 0.2 + 0.06 * k
        pipe(tg, "Detail", [(0.1, 0.1, -1.6 if dy < 0.5 else -1.3), (x, dy, dz + 0.42)], 0.035, 4, 1)
        tg.slab(
            ch,
            frame((x, dy, dz), Y, Z),
            [(-0.26, -0.38), (0.26, -0.38), (0.32, 0.22), (0.1, 0.44), (-0.1, 0.44), (-0.32, 0.22)],
            0.09,
            0.025,
        )
        tg.slab("Hardware", frame((x + 0.08, dy, dz), Y, Z), box(-0.14, -0.2, 0.14, -0.13), 0.04, 0.008)
        tg.slab("Hardware", frame((x + 0.08, dy, dz), Y, Z), box(-0.14, -0.02, 0.14, 0.05), 0.04, 0.008)
    # ---- two amber ship lamps
    lm = b.node("lamps", (0, 0, 0), None, 0.0)
    for c in (V3((0.0, -6.9, BZ + 1.82)), V3((2.3, 6.7, -2.0))):
        lm.turned("Copper", c - Zv * 0.42, c + Zv * 0.42, [(0, 0.3), (0.3, 0.42), (0.7, 0.42), (1, 0.3)], 14)
        spun(p, "Gold", c + Zv * 0.4, c + Zv * 0.95, [(0, 0.56), (0.2, 0.58), (0.5, 0.3), (0.7, 0.34), (1, 0.1)], 14)
        spun(p, "Gold", c - Zv * 0.75, c - Zv * 0.4, [(0, 0.3), (0.4, 0.52), (1, 0.52)], 14)
        ringx(p, "Gold", c + Zv * 1.05, 0.18, 0.05, X, 10, 4)
        for i in range(6):
            a = TAU * i / 6
            o = V3((math.cos(a) * 0.48, math.sin(a) * 0.48, 0))
            pipe(p, "Hardware", [c + o - Zv * 0.45, c + o + Zv * 0.45], 0.055, 5, 1)
        ringx(p, "Hardware", c, 0.49, 0.05, Z, 16, 4)
    pipe(p, "Detail", [(0, -6.9, BZ + 1.25), (0, -6.0, BZ + 0.9), (0, -5.3, BZ + 0.8)], 0.14, 6, 3)
    pipe(p, "Detail", [(2.3, 6.7, -2.75), (1.6, 6.4, -2.85), (1.35, 5.4, -2.75)], 0.12, 6, 3)
    b.spots["lamps"] = [[0, -6.9, BZ + 1.82], [2.3, 6.7, -2.0]]
    b.spots["reels"] = [list(R1), list(R2)]
    b.round = (1, 2)
    b.shine = dict(
        Primary=(0.55, 0.34),
        Secondary=(0.9, 0.24),
        Accent=(0.4, 0.5),
        Hardware=(0.6, 0.34),
        Detail=(0.85, 0.34),
        Gold=(0.9, 0.28),
        Red=(0.15, 0.5),
        Ivory=(0, 0.6),
    )
    return b
