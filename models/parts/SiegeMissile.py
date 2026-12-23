"""Siege missile, "Ballista". Two torsion springs of steel rope in a riveted iron frame throw a heavy bolt missile. The mech is at -x"""

from kit.specials import *  # noqa: F403

GRADE = "Siege"
PAINTS = dict(
    Primary="#34302f",
    Secondary="#57504c",
    Accent="#e2661a",
    Hardware="#161517",
    Detail="#9fa3a6",
    Gold="#d9a23c",
    Copper="#c4772e",
    Red="#a8301c",
    Ivory="#cfc9b6",
)
MESHES = meshes({"Secondary.HaloA": [("drumR", None)], "Secondary.HaloB": [("drumL", None)]})
GLOW = "#ff7840"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def build():

    b = Remake("SiegeMissile", (16, 24, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(6)
    DX, DY = 4.75, 3.9
    V3 = lambda x, y, z: Vector((x, y, z))

    def rivrow(q, f, pts, s=0.13):
        for x, y, z in pts:
            q.rivet(f, x, y, z, s)

    # ---- the two springs: a bundle of twisted steel rope between two washers, with the arm stuck through its middle
    tips = []
    for sx, nm in ((1, "drumR"), (-1, "drumL")):
        q = b.node(nm, (sx * DX, DY, 0), None, 0.04)
        for layer, (n, R0, r) in enumerate(((15, 1.38, 0.235),)):
            for i in range(n):
                a0 = TAU * i / n + layer * 0.3
                pts = []
                for k in range(21):
                    u = k / 20
                    z = -5.0 + 10.0 * u
                    R = R0 * (1 + 0.24 * math.exp(-((z / 1.5) ** 2)) + 0.10 * (abs(z) / 5.0) ** 6)
                    an = a0 + sx * (u - 0.5) * 3.6
                    pts.append((math.cos(an) * R, math.sin(an) * R, z))
                pipe(q, "Ivory" if (i % 6) else "Detail", pts, r, 6, 1)
        f_ = b.node("forge" + nm[-1], (sx * DX, DY, 0))
        spun(f_, "Glow", (0, 0, -4.9), (0, 0, 4.9), [(0, 1.1), (0.3, 1.18), (0.5, 1.35), (0.7, 1.18), (1, 1.1)], 20)
        for z, y_ in ((-3.3, 0), (3.3, 0)):  # whippings of wire that hold the bundle
            coil(q, "Hardware", (0, 0, z - 0.42), (0, 0, z + 0.42), 1.66, 4, 0.12, 5, 16)
            for t in (-0.52, 0.52):
                spun(q, "Gold", (0, 0, z + t - 0.11), (0, 0, z + t + 0.11), [(0, 1.52), (0.2, 1.84), (0.8, 1.84), (1, 1.52)], 24)
        for s in (1, -1):  # the washer on each end: a toothed iron ring, and the lever bar that the rope is wound over
            z0 = s * 5.0
            spun(q, "Gold", (0, 0, z0), (0, 0, z0 + s * 0.45), [(0, 1.6), (0.2, 1.95), (0.8, 1.95), (1, 1.75)], 28)
            spun(q, "Hardware", (0, 0, z0 + s * 0.45), (0, 0, z0 + s * 0.95), [(0, 1.8), (0.3, 1.85), (1, 1.6)], 28)
            for i in range(18):
                a = TAU * i / 18
                e = V3(math.cos(a), math.sin(a), 0)
                t = V3(-math.sin(a), math.cos(a), 0)
                f = frame(e * 1.75 + V3(0, 0, z0 + s * 0.5 - 0.2), e, t)
                q.slab("Detail", f, [(0, -0.14), (0.42, -0.02), (0, 0.22)], 0.4, 0.04)
            q.slab(
                "Primary",
                frame((0, 0, z0 + s * 0.95 - 0.28), (0.707, sx * 0.707, 0), (-sx * 0.707, 0.707, 0)),
                box(-2.0, -0.42, 2.0, 0.42, 0.25),
                0.56,
                0.14,
            )
            for t in (-1.55, 1.55):
                spun(
                    q,
                    "Accent",
                    (t * 0.707, sx * t * 0.707, z0 + s * 1.1),
                    (t * 0.707, sx * t * 0.707, z0 + s * 1.55),
                    [(0, 0.34), (0.6, 0.32), (1, 0.18)],
                    8,
                )
            spun(q, "Detail", (0, 0, z0 + s * 1.2), (0, 0, z0 + s * 1.7), [(0, 0.5), (0.6, 0.5), (1, 0.3)], 6)
            g = q
        # the arm: short and thick, square oak-iron with bands, a bronze cap with the eye for the cable
        d = V3(sx * 2.55, -2.35, 0).normalized()
        side = V3(-d.y, d.x, 0) * sx
        root, tip = -d * 1.9, d * 3.55
        q.bent("Primary", [root, d * 0.4, d * 1.8, tip], [1.6, 1.85, 1.55, 1.1], 1.75, Z, 0.3)
        for t, w, h, ch in ((-1.6, 1.95, 2.1, "Gold"), (1.75, 2.0, 2.2, "Accent"), (2.55, 1.75, 2.0, "Hardware"), (3.2, 1.45, 1.8, "Gold")):
            fr = frame(d * t, Z, side) if Vector(Z).cross(side).dot(d) > 0 else frame(d * t, -Vector(Z), side)
            q.slab(ch, fr, box(-h / 2, -w / 2, h / 2, w / 2, 0.3), 0.42, 0.1)
            for s in (1, -1):
                q.bolt(face(d * (t + 0.2) + V3(0, 0, s * h / 2), d, side, V3(0, 0, s)), 0, 0, 0, 0.17)
        for s in (1, -1):
            q.bent(
                "Detail",
                [root * 0.8 + V3(0, 0, s * 0.93), d * 0.8 + V3(0, 0, s * 0.95), d * 3.3 + V3(0, 0, s * 0.68)],
                [0.45, 0.45, 0.35],
                0.16,
                side,
                0.04,
            )
        spun(q, "Gold", tip - d * 0.1, tip + d * 0.55, [(0, 0.62), (0.3, 0.72), (0.7, 0.55), (1, 0.3)], 14)
        hp = tip + d * 0.1
        spun(
            q,
            "Hardware",
            hp + V3(0, 0, -0.95),
            hp + V3(0, 0, 0.95),
            [(0, 0.2), (0.08, 0.36), (0.2, 0.24), (0.8, 0.24), (0.92, 0.36), (1, 0.2)],
            10,
        )
        tips.append(list(V3(sx * DX, DY, 0) + hp))
    b.spots["tips"] = tips
    b.round = (0, 1)
    b.spots["center"] = [[sx * DX, DY, 0] for sx in (1, -1)]
    # ---- the iron frame around the springs
    for s in (1, -1):
        zc = s * 5.55
        # the great beam: from end to end, with a hole for each washer
        outline = [
            (-7.1, -1.2),
            (-6.0, -2.25),
            (-3.2, -2.25),
            (-2.2, -1.45),
            (2.2, -1.45),
            (3.2, -2.25),
            (6.0, -2.25),
            (7.1, -1.2),
            (7.1, 1.2),
            (6.0, 2.25),
            (3.2, 2.25),
            (2.2, 1.6),
            (-2.2, 1.6),
            (-3.2, 2.25),
            (-6.0, 2.25),
            (-7.1, 1.2),
        ]
        f = frame((0, DY, s * 4.95 - 0.38), X, Y)
        p.slab("Primary", f, outline, 0.76, 0.2)
        for sx in (1, -1):
            tube_c = V3(sx * DX, DY, 0)
            # the seat of the washer, a thick collar with bolts
            spun(p, "Secondary", tube_c + V3(0, 0, s * 5.2), tube_c + V3(0, 0, s * 5.55), [(0, 2.25), (0.6, 2.2), (1, 2.0)], 32)
            for i in range(10):
                a = TAU * i / 10 + 0.2
                p.bolt(face(tube_c + V3(math.cos(a) * 2.08, math.sin(a) * 2.08, s * 5.5), X, Y, V3(0, 0, s)), 0, 0, 0, 0.15)
        # orange armor over the middle of the beam, chevrons and rivets
        p.slab(
            "Accent",
            frame((0, DY, s * 5.3 - 0.14), X, Y),
            [
                (-2.15, -1.2),
                (-0.7, -1.2),
                (0, -1.7),
                (0.7, -1.2),
                (2.15, -1.2),
                (2.15, 1.2),
                (0.7, 1.2),
                (0, 1.75),
                (-0.7, 1.2),
                (-2.15, 1.2),
            ],
            0.28 if s > 0 else 0.28,
            0.08,
        )
        stripes(p, frame((0, DY, s * 5.46 - 0.06), X, Y) if s > 0 else frame((0, DY, s * 5.46 + 0.06), (-1, 0, 0), Y), 3.4, 0.9, 8)
        for x in (-1.9, -0.95, 0, 0.95, 1.9):
            for y in (-0.85, 0.85):
                p.rivet(frame((x, DY + y, s * 5.44), X, Y if s > 0 else (0, -1, 0)), 0, 0, 0, 0.14)
        for sx in (1, -1):
            for y in (-1.2, 1.2):
                p.slab("Gold", frame((sx * 7.0 - 0.25, DY + y - 0.5, s * 4.95 - 0.5), X, Y), box(0, 0, 0.5, 1.0, 0.1), 1.0, 0.1)
    # posts before and behind each spring
    for sx in (1, -1):
        for dy, r in ((2.02, 0.5), (-1.98, 0.46)):
            x, y = sx * (DX - 0.05), DY + dy
            spun(
                p,
                "Secondary",
                (x, y, -4.9),
                (x, y, 4.9),
                [(0, r * 1.35), (0.04, r * 1.35), (0.07, r), (0.93, r), (0.96, r * 1.35), (1, r * 1.35)],
                8,
            )
            for z in (-4.2, -2.4, 2.4, 4.2):
                spun(p, "Hardware", (x, y, z - 0.22), (x, y, z + 0.22), ring(r * 0.8, r * 1.3, 0.44, 0.06), 12)
            spun(p, "Accent", (x, y, -1.0), (x, y, 1.0), [(0, r), (0.1, r * 1.22), (0.9, r * 1.22), (1, r)], 8)
        # a forged brace from the front post to the slider
        for s in (1, -1):
            p.horn(
                "Primary",
                [(sx * 4.4, DY + 2.0, s * 4.3), (sx * 2.6, DY + 2.9, s * 3.4), (sx * 1.3, DY + 3.0, -2.6 if s < 0 else 2.9)],
                [0.42, 0.36, 0.34],
                6,
            )
    # front bridge above the missile, with the sighting ring
    p.horn("Primary", [(-1.5, 7.0, 3.0), (-0.8, 6.9, 3.5), (0.8, 6.9, 3.5), (1.5, 7.0, 3.0)], [0.45, 0.5, 0.5, 0.45], 6)
    p.horn("Primary", [(0, 6.9, 3.5), (0, 5.4, 4.7), (0, 4.6, 5.2)], [0.45, 0.4, 0.5], 6)
    tube(p, "Gold", [(6.75, 0.55), (6.75, 0.85), (7.05, 0.85), (7.05, 0.55)], 24, Matrix.Translation((0, 0, 4.35)))
    for a in (0, 1.5708, 3.1416):
        pipe(
            p,
            "Detail",
            [(math.cos(a) * 0.55, 6.9, 4.35 + math.sin(a) * 0.55), (math.cos(a) * 0.12, 6.9, 4.35 + math.sin(a) * 0.12)],
            0.06,
            6,
            1,
        )
    pipe(p, "Hardware", [(0, 6.9, 3.55), (0, 6.9, 3.6)], 0.2, 8, 1)
    # ---- the slider: a deep iron trough with brass rails under the missile
    for s in (1, -1):
        x = s * 1.05
        p.slab("Primary", frame((x - 0.3, -11.6, -3.0), X, Y), box(0, 0, 0.6, 20.0, 0.15), 1.15, 0.14)
        pipe(p, "Gold", [(x, -11.4, -1.72), (x, 8.2, -1.72)], 0.2, 8, 1)
        for i in range(12):
            y = -10.8 + i * 1.62
            p.bolt(face((x + s * 0.3, y, -2.42), Y, Z, X_(s)), 0, 0, 0, 0.18)
        for y in (-8.0, -2.4, 3.4):
            p.slab(
                "Accent",
                frame((x + s * 0.3 - (0.14 if s < 0 else 0), y - 0.8, -2.95), Y, Z)
                if False
                else face((x + s * 0.3, y, -2.42), Y, Z, X_(s)),
                box(-0.8, -0.5, 0.8, 0.5, 0.2),
                0.14,
                0.04,
            )
            [p.rivet(face((x + s * 0.44, y, -2.42), Y, Z, X_(s)), u, v, 0, 0.09) for u in (-0.55, 0.55) for v in (-0.3, 0.3)]
    for i in range(9):
        y = -11.0 + i * 2.35
        p.slab("Hardware", frame((-1.1, y - 0.25, -2.95), X, Y), box(0, 0, 2.2, 0.5, 0.1), 0.45, 0.08)
    for y in (-9.6, -4.9, -0.2, 4.5):  # saddles that the missile rests in
        for s in (1, -1):
            p.horn("Detail", [(s * 1.05, y, -1.9), (s * 1.12, y, -1.2), (s * 0.95, y, -0.85)], [0.3, 0.26, 0.18], 6)
    p.slab(
        "Secondary",
        frame((0, 8.35, -2.4), X, Z) if False else frame((0, 8.9, -2.4), (-1, 0, 0), Z),
        box(-1.5, -0.8, 1.5, 0.55, 0.3),
        0.5,
        0.12,
    )
    stripes(p, frame((0, 8.95, -2.55), (-1, 0, 0), Z), 2.6, 0.45, 6)
    # struts down to the lower beam
    for y in (2.4, 5.4):
        for s in (1, -1):
            p.horn("Hardware", [(s * 1.0, y, -3.0), (s * 1.7, y + (DY - y) * 0.6, -4.6)], [0.36, 0.42], 8)
    for s in (1, -1):
        p.horn("Hardware", [(s * 1.05, -4.5, -3.0), (s * 1.3, -0.6, -4.4), (s * 1.6, 2.3, -5.0)], [0.34, 0.34, 0.4], 8)
    # ---- the trigger claw that holds the nock
    for s in (1, -1):
        p.horn("Detail", [(s * 0.9, -10.6, -1.6), (s * 0.95, -11.2, -0.4), (s * 0.5, -11.55, 0.35)], [0.34, 0.28, 0.12], 6)
        spun(p, "Gold", (s * 0.55, -10.7, -1.35), (s * 1.45, -10.7, -1.35), [(0, 0.34), (0.6, 0.34), (1, 0.2)], 8)
    p.horn("Red", [(1.35, -10.7, -1.35), (2.0, -10.0, -0.9), (2.2, -9.0, -0.6)], [0.16, 0.15, 0.14], 8)
    p.ball("Gold", (2.2, -8.9, -0.58), 0.28, 12)
    # ---- the ratchet winch at the back, under the slider
    WY, WZ = -8.4, -4.55
    spun(p, "Hardware", (-2.6, WY, WZ), (2.9, WY, WZ), [(0, 0.4), (1, 0.4)], 12)
    spun(p, "Secondary", (-1.35, WY, WZ), (1.35, WY, WZ), [(0, 1.3), (0.04, 1.45), (0.08, 0.8), (0.92, 0.8), (0.96, 1.45), (1, 1.3)], 24)
    coil(p, "Ivory", (-1.1, WY, WZ), (1.1, WY, WZ), 1.0, 8, 0.15, 5, 14)
    for s in (1, -1):
        x = s * 1.7
        p.slab("Primary", frame((x - 0.25, WY - 0.1, WZ), Y, Z), [(-1.1, -0.5), (1.1, -0.5), (0.6, 2.2), (-0.6, 2.2)], 0.5, 0.1)
        p.bolt(face((x + s * 0.25, WY - 0.1, WZ + 1.7), Y, Z, X_(s)), 0, 0, 0, 0.25)
        # the ratchet wheel with its pawl
        cx = s * 2.35
        spun(p, "Gold", (cx - 0.22, WY, WZ), (cx + 0.22, WY, WZ), [(0, 1.3), (0.2, 1.42), (0.8, 1.42), (1, 1.3)], 28)
        for i in range(14):
            a = TAU * i / 14
            e = V3(0, math.cos(a), math.sin(a))
            t = V3(0, -math.sin(a), math.cos(a))
            f = frame(V3(cx - 0.18, WY, WZ) + e * 1.36, e, t)
            p.slab("Gold", f, [(0, -0.2), (0.48, 0.18), (0, 0.22)] if True else [], 0.36, 0.04)
        spun(p, "Hardware", (cx, WY, WZ), (cx + s * 0.5, WY, WZ), [(0, 0.8), (0.6, 0.75), (1, 0.5)], 16)
        for i in range(4):
            a = TAU * i / 4 + 0.5
            e = V3(0, math.cos(a), math.sin(a))
            pipe(p, "Detail", [V3(cx + s * 0.42, WY, WZ) + e * 0.4, V3(cx + s * 0.42, WY, WZ) + e * 2.0], 0.17, 7, 1)
            p.ball("Red", V3(cx + s * 0.42, WY, WZ) + e * 2.08, 0.27, 10)
        p.horn("Detail", [(cx, WY + 1.9, WZ + 1.3), (cx, WY + 1.2, WZ + 1.45), (cx, WY + 0.7, WZ + 1.25)], [0.3, 0.22, 0.06], 6)
        spun(p, "Hardware", (cx - 0.35, WY + 1.95, WZ + 1.3), (cx + 0.35, WY + 1.95, WZ + 1.3), [(0, 0.3), (1, 0.3)], 10)
    p.slab("Hardware", frame((-2.0, WY - 0.7, -3.35), X, Y), box(0, 0, 4.0, 2.4, 0.3), 0.45, 0.1)
    # brake shoes on the winch drum, hot
    hot = b.node("shoes")

    def shoe(q, c, ax_, r0, r1, a0, a1, h):
        f = along(Vector(c) - Vector(ax_) * h / 2, Vector(c) + Vector(ax_) * h / 2)
        arc(q, "Glow", f, r0, r1, a0, a1, 0, h, 0.08, 8)

    for s in (1, -1):
        c = (s * 2.35, WY, WZ)
        for a0 in (-2.6, 0.55):
            shoe(hot, c, X, 1.5, 1.86, a0, a0 + 1.45, 0.74)
        for a0 in (-2.65, 0.5):
            arc(p, "Hardware", along((s * 2.35 - 0.42, WY, WZ), (s * 2.35 + 0.42, WY, WZ)), 1.86, 2.12, a0, a0 + 1.55, 0, 0.84, 0.1, 8)
    # and on the four washers: two shoes each, in an iron jaw
    for sx in (1, -1):
        for s in (1, -1):
            for a0 in (0.0 if sx > 0 else math.pi,):
                for off in (-1.0, 0.25):
                    c = (sx * DX, DY, s * 5.85)
                    shoe(hot, c, (0, 0, 1), 1.96, 2.3, a0 + off, a0 + off + 0.85, 0.55)
                    arc(
                        p,
                        "Hardware",
                        along((c[0], c[1], c[2] - 0.34), (c[0], c[1], c[2] + 0.34)),
                        2.3,
                        2.52,
                        a0 + off - 0.05,
                        a0 + off + 0.9,
                        0,
                        0.68,
                        0.08,
                        6,
                    )
    # ---- counterweights: stacked iron plates hung from the rear on forged levers
    for s in (1, -1):
        x = s * 2.3
        p.horn("Primary", [(s * 1.1, -5.6, -2.9), (s * 2.0, -4.6, -3.4), (x, -3.8, -3.9)], [0.4, 0.36, 0.32], 6)
        spun(p, "Detail", (x, -3.8, -3.6), (x, -3.8, -4.5), [(0, 0.25), (1, 0.25)], 8)
        for i, (r, ch) in enumerate(((1.2, "Secondary"), (1.35, "Accent"), (1.35, "Secondary"), (1.1, "Secondary"))):
            z = -4.45 - i * 0.58
            spun(p, ch, (x, -3.8, z), (x, -3.8, z - 0.5), [(0, r * 0.85), (0.2, r), (0.8, r), (1, r * 0.85)], 8)
            spun(p, "Hardware", (x, -3.8, z - 0.48), (x, -3.8, z - 0.6), [(0, r * 0.6), (1, r * 0.6)], 8)
        spun(p, "Gold", (x, -3.8, -6.72), (x, -3.8, -6.98), [(0, 0.55), (1, 0.3)], 6)
        # a chain from the lever to the spring frame
        a, c = V3(x, -3.8, -3.7), V3(s * 3.9, 1.6, -5.0)
        for i in range(12):
            m = a.lerp(c, (i + 0.5) / 12)
            m.z -= 0.5 * math.sin((i + 0.5) / 12 * math.pi)
            d = (c - a).normalized()
            u = Vector(Z) if i % 2 else d.cross(Z).normalized()
            u = (u - d * u.dot(d)).normalized()
            p.loop("Detail", [m + d * (math.cos(t) * 0.34) + u * (math.sin(t) * 0.2) for t in [TAU * k / 8 for k in range(8)]], 0.085, 6)
    # ---- the arm to the mech
    lug(p, (-8, -2.6, -2.7), (-5.9, -2.6, -2.7), 2.0)
    for y in (-3.4, -1.8):
        p.horn("Secondary", [(-5.95, y, -2.7), (-3.8, y, -3.0), (-1.3, y, -2.6)], [0.6, 0.55, 0.5], 6, 0.7, Y)
        p.horn("Primary", [(-5.95, y, -3.4), (-4.4, y + 3.0, -4.6), (-3.6, DY - 1.4, -5.0)], [0.45, 0.4, 0.4], 6)
    p.slab("Accent", frame((-5.4, -3.9, -3.9), Y, Z), box(0, 0, 2.6, 2.4, 0.5), 0.4, 0.1)
    pipe(p, "Red", [(-5.8, -2.6, -1.0), (-4.2, -3.4, -1.2), (-2.6, -6.0, -1.9), (-1.5, -7.6, -2.6)], 0.14, 7, 4)
    # a tension gauge and its plate on top of the frame, and a serial plate below
    gauge(p, frame((2.9, DY + 1.55, 5.75), X, Y), 0.55, "Gold")
    gauge(p, frame((-2.9, DY + 1.55, 5.75), X, Y), 0.55, "Gold", turn=2.0)
    label(p, frame((0, DY, -5.62), (-1, 0, 0), Y), 3.2, 1.9, "Gold", 4, 6)
    # ---- the missile: a fat bolt with a forged iron head and four fins
    q = p

    def lathe(ch, prof, sides=28):
        q.loft(ch, F, [[(math.cos(TAU * i / sides) * r, y, math.sin(TAU * i / sides) * r) for i in range(sides)] for y, r in prof], True)

    lathe("Secondary", [(-10.6, 0.65), (-10.2, 1.05), (-9.0, 1.2), (6.0, 1.3), (7.4, 1.22)])
    for y, ch, w, r in (
        (-10.7, "Hardware", 0.5, 0.92),
        (-9.1, "Gold", 0.35, 1.26),
        (-5.6, "Accent", 1.2, 1.3),
        (-4.1, "Hardware", 0.25, 1.34),
        (-1.0, "Hardware", 0.5, 1.36),
        (2.4, "Gold", 0.3, 1.36),
        (2.9, "Accent", 1.6, 1.34),
        (4.7, "Gold", 0.3, 1.36),
        (6.6, "Hardware", 0.9, 1.42),
    ):
        tube(q, ch, [(y, r - 0.25), (y, r), (y + 0.07, r + 0.08), (y + w - 0.07, r + 0.08), (y + w, r), (y + w, r - 0.25)], 28)
        if w > 0.4:
            for i in range(12):
                e, t = E2(TAU * (i + 0.5) / 12)
                q.rivet(face(e * (r + 0.07) + yv(y + w / 2), yv(1), t, e), 0, 0, 0, 0.11)
    for i in range(4):  # iron straps along the body
        e, t = E2(TAU * i / 4)
        f = face(e * 1.24 + yv(1.0), t, yv(1), e)
        q.slab("Detail", f, box(-0.24, -1.6, 0.24, 1.4, 0.1), 0.14, 0.04)
        for v in (-1.2, 0, 1.0):
            q.rivet(f, 0, v, 0.14, 0.1)
    # the head: a four-sided iron point with four barbs
    lathe("Primary", [(7.4, 1.5), (8.1, 1.62), (8.3, 1.45)], 16)
    q.loft(
        "Primary",
        F,
        [
            [(math.cos(TAU * (i + 0.5) / 4) * r, y, math.sin(TAU * (i + 0.5) / 4) * r) for i in range(4)]
            for y, r in ((8.2, 1.5), (9.0, 1.85), (11.2, 0.5), (12.0, 0.06))
        ],
        True,
    )
    for i in range(4):
        e, t = E2(TAU * i / 4)
        fr = frame(e * 0.2 + t * 0.11, yv(1), e) if yv(1).cross(e).dot(t) < 0 else frame(e * 0.2 - t * 0.11, yv(1), e)
        q.slab("Detail", fr, [(7.6, 0.6), (10.9, 0.15), (11.3, 0.35), (9.0, 1.75), (7.5, 2.25), (8.3, 1.35), (7.6, 1.2)], 0.22, 0.08)
        e2, t2 = E2(TAU * (i + 0.5) / 4)
        for y, r in ((8.9, 1.28), (9.6, 0.98)):
            q.bolt(face(e2 * r + yv(y), yv(1), t2, e2), 0, 0, 0, 0.17)
    g = b.node("heat")
    for i in range(4):
        e2, t2 = E2(TAU * (i + 0.5) / 4)
        g.loft(
            "Glow",
            F,
            [
                [tuple(e2 * (r + 0.02) + t2 * w + yv(y)) for w in (-hw, hw)] + [tuple(e2 * (r - 0.1) + t2 * w + yv(y)) for w in (hw, -hw)]
                for y, r, hw in ((9.15, 1.27, 0.03), (9.75, 0.93, 0.13), (10.6, 0.56, 0.03))
            ],
            True,
        )
    tube(g, "Glow", [(8.3, 1.3), (8.3, 1.56), (8.45, 1.56), (8.45, 1.3)], 4 * 6)
    # the fins: four broad ones at 45 degrees, iron edged
    for i in range(4):
        e, t = E2(math.pi / 4 + i * math.pi / 2)
        fr = frame(e * 1.0 - t * 0.1, yv(1), e) if yv(1).cross(e).dot(t) > 0 else frame(e * 1.0 + t * 0.1, yv(1), e)
        q.slab("Accent", fr, [(-10.4, 0), (-5.6, 0), (-8.6, 2.45), (-10.8, 2.45), (-10.1, 1.2)], 0.2, 0.06)
        pipe(q, "Hardware", [e * 1.05 + yv(-5.5), e * 3.45 + yv(-8.6), e * 3.45 + yv(-10.8)], 0.16, 7, 1)
        m = fr @ Matrix.Translation((0, 0, -0.04))
        q.slab("Gold", m, [(-9.6, 0.7), (-7.6, 0.7), (-8.9, 1.75), (-9.9, 1.75)], 0.28, 0.03)
        for x_, y_ in ((-9.8, 0.3), (-7.0, 0.35), (-8.9, 2.15)):
            q.bolt(fr, x_, y_, 0.2, 0.14)
    # the nock: the eye that the cable pulls
    lathe("Hardware", [(-11.6, 0.35), (-11.2, 0.6), (-10.6, 0.65)], 14)
    spun(q, "Gold", (-0.85, -11.15, 0), (0.85, -11.15, 0), [(0, 0.2), (0.1, 0.38), (0.22, 0.26), (0.78, 0.26), (0.9, 0.38), (1, 0.2)], 10)
    b.spots["nock"] = [0, -11.15, 0]
    b.spots["winch"] = [0, WY, WZ + 1.0]
    # the drawn cable: three strands laid around each other, from the arms to the nock and on to the winch
    nock, winch = Vector((0, -11.15, 0)), Vector((0, WY, WZ + 1.0))
    for a, c in ((Vector(tips[0]), nock), (Vector(tips[1]), nock), (nock - Vector((0, 0, 0.3)), winch)):
        d = (c - a).normalized()
        u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
        v = d.cross(u)
        for k in range(3):
            turn = [TAU * k / 3 + (c - a).length * i / 18 * 2.6 for i in range(19)]
            pipe(p, "Ivory", [a.lerp(c, i / 18) + (u * math.cos(t) + v * math.sin(t)) * 0.15 for i, t in enumerate(turn)], 0.15, 5, 1)
    b.spots["shoes"] = [[s * 2.35, WY, WZ - 1.6] for s in (1, -1)] + [
        [sx * DX + sx * 2.1, DY - 0.5, s * 5.85] for sx in (1, -1) for s in (1, -1)
    ]
    chips(p, 46, 3, "Primary", 0.9)
    chips(p, 30, 7, "Accent", 0.8)
    b.shine = dict(
        Primary=(0.65, 0.46),
        Secondary=(0.6, 0.42),
        Accent=(0.3, 0.45),
        Detail=(0.92, 0.26),
        Gold=(0.92, 0.28),
        Copper=(0.95, 0.28),
        Red=(0.25, 0.4),
        Ivory=(0.6, 0.36),
        Hardware=(0.55, 0.45),
    )
    return b
