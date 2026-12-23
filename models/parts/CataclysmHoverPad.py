"""Cataclysm hover pad, "Hurricane Pad" (set: Hurricane). A hurricane as it looks from space, built as a lift rotor: five
thick spiral arms of blue-white plating, with dark steel vanes between them, turn around a still, open eye under a low wide
hub. Torn steel plates of a ship's deck circle it on a tilted orbit."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#c2e2fb",
    Secondary="#1c8fe0",
    Accent="#dd4a27",
    Hardware="#303a4c",
    Detail="#9aa7b4",
    Gold="#e3a62c",
    Ivory="#e6f4ff",
    Copper="#3d4d66",
    Red="#c3221c",
)
MESHES = {
    "Primary.Fan": [("rotor", ("Primary", "Ivory", "Detail"))],
    "Secondary.Fan": [("rotor", ("Secondary", "Hardware", "Copper"))],
    "Accent.HaloA": [("deck*", None)],
    "Accent": [("*", ("Accent", "Red", "Gold", "Primary", "Ivory", "Copper", "Secondary"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#8fe8ff"
PLAIN = 9000

ARMS, SWEEP, ROOT, TIP = 5, 2.35, 3.75, 9.55
# Each torn plate: where it is on the orbit, half its length and half its width, how it bends, and what is left on it.
DECKS = (
    (0.4, 2.35, 1.5, 0.55, "buoy"),
    (1.45, 1.45, 0.95, -0.35, ""),
    (2.35, 2.2, 1.3, -0.5, "rail"),
    (3.5, 1.65, 1.15, 0.45, "hatch"),
    (4.4, 2.5, 1.35, 0.6, ""),
    (5.5, 1.7, 1.05, -0.45, "bollard"),
)
# The orbit of the plates: its radius, the height of its middle and how far it is tipped.
ORBIT, HIGH, TILT = 7.7, 1.2, 0.17


def pol(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def arm(a0, s):
    """A point of an arm's middle line, and the angle it is at. s goes from the root to the tip."""
    a = a0 - SWEEP * s
    r = ROOT * (TIP / ROOT) ** s
    return pol(a, r, -0.15 - 1.75 * s), a


def lean(a, s):
    """The way across an arm: outwards, and pitched like the blade of a fan."""
    pitch = 0.78 - 0.34 * s
    return Vector((math.cos(a) * math.cos(pitch), math.sin(a) * math.cos(pitch), -math.sin(pitch)))


def width(s):
    return 0.55 + 2.15 * (1 - s) ** 0.8 * min(1, 0.55 + s * 3.5)


def torus(q, ch, at, u, v, R, r, n=24, a0=0, a1=TAU):
    f = frame(at, u, v)
    pipe(
        q, ch, [f @ Vector((math.cos(a0 + (a1 - a0) * i / n) * R, math.sin(a0 + (a1 - a0) * i / n) * R, 0)) for i in range(n + 1)], r, 10, 1
    )


def build():
    b = Remake("CataclysmHoverPad", (20, 20, 8), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    d = random.Random(9)
    zz = Vector(Z)

    # the hub: a low, wide gearbox drum in three steps, joined to the mech by a flat bolted flange
    wide = lambda ch, prof, n=40: p.turned(ch, (0, 0, 0), (0, 0, 1), prof, n)
    spun(p, "Hardware", (0, 0, 4.0), (0, 0, 3.15), [(0, 3.1), (0.25, 3.45), (0.75, 3.45), (1, 3.2)], 12)
    boltring(p, Vector((0, 0, 3.98)), X, -Vector(Y), 2.8, 10, 0.26)
    spun(p, "Copper", (0, 0, 3.25), (0, 0, 2.2), [(0, 3.6), (0.3, 3.9), (0.8, 3.9), (1, 3.7)], 12)
    hoop_ = ring(3.85, 4.12, 0.3, 0.07)
    p.turned("Gold", (0, 0, 2.55), (0, 0, 2.85), hoop_, 40)
    spun(p, "Hardware", (0, 0, 2.3), (0, 0, 0.35), [(0, 4.3), (0.12, 4.75), (0.88, 4.9), (1, 4.3)], 40)
    wide("Gold", [(2.0, 4.6), (2.0, 5.0), (2.35, 4.85), (2.35, 4.6), (2.0, 4.6)])
    wide("Primary", [(0.3, 4.6), (0.3, 5.1), (0.65, 5.1), (0.75, 4.6), (0.3, 4.6)])
    for i in range(16):
        a = TAU * i / 16
        e, t = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)
        p.slab("Primary" if i % 2 else "Detail", face(e * 4.8 + zz * 1.35, t, zz, e), box(-0.6, -0.62, 0.6, 0.62, 0.22), 0.28, 0.07)
        if i % 4 == 0:
            gauge(p, frame(e * 5.12 + zz * 1.35, t, zz), 0.55, "Gold")
        elif i % 2:
            p.vent(face(e * 5.04 + zz * 1.35, t, zz, e), 0.9, 0.85, 3)
        else:
            for x in (-0.36, 0.36):
                p.bolt(face(e * 5.06 + zz * 1.35, t, zz, e), x, 0.35, 0, 0.15)
                p.bolt(face(e * 5.06 + zz * 1.35, t, zz, e), x, -0.35, 0, 0.15)
    for k in range(6):
        a = TAU * k / 6 + 0.26
        braid(
            p,
            [pol(a, 3.7, 2.9), pol(a + 0.16, 4.75, 3.0), pol(a + 0.34, 5.15, 2.35), pol(a + 0.42, 4.95, 0.7)],
            0.19,
            "Gold" if k % 2 else "Secondary",
            "Hardware",
        )

    # the eyewall: a still ring of navy and brass, with tight swirled vanes on its inside
    wall = lambda ch, prof: p.turned(ch, (0, 0, 0), (0, 0, 1), prof, 40)
    wall(
        "Copper",
        [(-1.45, 2.95), (-1.45, 3.45), (-1.15, 3.6), (0.2, 3.6), (0.45, 3.4), (0.45, 2.95), (0.2, 2.85), (-1.15, 2.85), (-1.45, 2.95)],
    )
    wall("Gold", [(0.3, 3.3), (0.3, 3.72), (0.6, 3.6), (0.6, 3.3), (0.3, 3.3)])
    wall("Gold", [(-1.75, 2.8), (-1.75, 3.1), (-1.4, 3.18), (-1.4, 2.8), (-1.75, 2.8)])
    for i in range(20):
        a = TAU * i / 20
        p.bent("Primary", [pol(a, 3.0, -1.4), pol(a + 0.13, 2.65, -1.55), pol(a + 0.3, 2.3, -1.6)], [0.75, 0.55, 0.2], 0.14, Z, 0.05)
        p.rivet(frame(pol(a + 0.15, 3.6, -0.45), pol(a + 0.15 + math.pi / 2, 1, 0), zz), 0, 0, 0, 0.14)
    # the eye: open and calm. A bowl of thin rings, one inside the other, and a small bright stillness at its heart
    for k, (R, z) in enumerate(((2.25, -1.05), (1.65, -0.65), (1.05, -0.3))):
        wall(
            "Primary" if k % 2 == 0 else "Gold",
            [(z, R), (z - 0.18, R + 0.06), (z - 0.18, R + 0.28), (z + 0.2, R + 0.34), (z + 0.2, R), (z, R)],
        )
    eye = b.node("eye")
    spun(eye, "Glow", (0, 0, 0.3), (0, 0, 0.05), [(0, 2.3), (1, 2.1)], 36)
    heart = b.node("heart")
    heart.ball("Glow", (0, 0, -0.35), 0.62, 20)

    # the rotor: a bearing ring and the five arms of the storm
    q = b.node("rotor")
    q.turned(
        "Hardware",
        (0, 0, 0),
        (0, 0, 1),
        [(-1.25, 3.62), (-1.25, 4.15), (-1.0, 4.35), (-0.45, 4.35), (-0.25, 4.1), (-0.25, 3.62), (-1.25, 3.62)],
        40,
    )
    q.turned("Secondary", (0, 0, 0), (0, 0, 1), [(-1.55, 3.7), (-1.55, 3.98), (-1.2, 4.1), (-1.2, 3.7), (-1.55, 3.7)], 40)
    for i in range(20):
        a = TAU * i / 20 + 0.1
        q.bolt(frame(pol(a, 4.0, -0.27), X, Y), 0, 0, 0, 0.2)
    for k in range(ARMS):
        a0 = TAU * k / ARMS
        pts, angs, ws, wides = [], [], [], []
        for i in range(13):
            s = i / 12
            c, a = arm(a0, s)
            pts.append(c)
            angs.append(a)
            ws.append(width(s))
            wides.append(lean(a, s))
        q.bent("Primary", pts, ws, 0.85, wides, 0.22)
        # the outer wall of the arm: a deep blue rim with a white crest, which is what shows from the side
        edge = [c + w * (ws[i] * 0.5) for i, (c, w) in enumerate(zip(pts, wides))]
        tall = [2.0 - 1.55 * (i / 12) for i in range(13)]
        q.bent("Secondary", edge, tall, 0.5, [zz] * 13, 0.14)
        pipe(q, "Primary", [c + zz * (tall[i] * 0.5) for i, c in enumerate(edge)], lambda t: 0.27 * (1 - 0.7 * t), 8, 3)
        pipe(q, "Secondary", [c - zz * (tall[i] * 0.5) for i, c in enumerate(edge)], lambda t: 0.22 * (1 - 0.6 * t), 8, 3)
        for i in range(1, 11, 2):
            out = pol(angs[i], 1, 0)
            q.rivet(face(edge[i] + out * 0.27, pol(angs[i] + math.pi / 2, 1, 0), zz, out), 0, 0, 0, 0.24 - i * 0.01)
        inner = [c - w * (ws[i] * 0.36) - zz * 0.5 for i, (c, w) in enumerate(zip(pts, wides))]
        pipe(q, "Secondary", inner[1:-1], lambda t: 0.22 * (1 - 0.6 * t), 8, 3)
        # a dark steel vane fills the gap to the next arm, a step lower, with ribs across it
        vane = [arm(a0 + TAU / ARMS / 2, 0.66 * i / 8) for i in range(9)]
        q.bent(
            "Copper",
            [c + zz * 0.5 for c, _ in vane],
            [1.9 - 1.1 * i / 8 for i in range(9)],
            0.4,
            [lean(a, 0.08 * i) for i, (_, a) in enumerate(vane)],
            0.1,
        )
        for i in range(1, 8):
            c, a = vane[i]
            w = lean(a, 0.08 * i) * (0.95 - 0.65 * i / 8)
            for z in (-0.05, -0.57):
                pipe(q, "Hardware", [c - w + zz * (z + 0.8), c + w + zz * (z + 0.8)], 0.14, 6, 1)
        # cloud bands: swept slats that lie over each other along the arm, above and below
        for j in range(7):
            s = 0.07 + j * 0.122
            c, a = arm(a0, s)
            c2, a2 = arm(a0, s + 0.085)
            w, w2 = lean(a, s), lean(a2, s + 0.085)
            normal = (c2 - c).cross(w).normalized()
            if normal.z < 0:
                normal = -normal
            for side, ch in ((1, "Ivory" if j % 2 else "Secondary"), (-1, "Ivory" if j % 2 else "Secondary")):
                lift = normal * side * 0.55
                q.bent(
                    ch,
                    [c - w * width(s) * 0.34 + lift, c + lift * 1.15 + (c2 - c) * 0.45, c2 + w2 * width(s + 0.085) * 0.33 + lift],
                    [0.62 - j * 0.05] * 3,
                    0.14,
                    [(c2 - c).normalized()] * 3,
                    0.05,
                )
            for off in (-0.2, 0.18):
                at = c + w * width(s) * off - normal * 0.6
                q.rivet(frame(at, w, w.cross(-normal)), 0, 0, 0, 0.13)
        # the root is clamped to the ring, and the tip has a small fin that throws the spray
        c, a = arm(a0, 0.03)
        q.slab("Hardware", frame(c - zz * 0.45, pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)), box(-0.75, -1.0, 0.75, 1.0, 0.25), 1.2, 0.14)
        q.bolt(frame(c + zz * 0.76, X, Y), 0, 0, 0, 0.3)
        tip, a = arm(a0, 1.0)
        q.horn("Secondary", [tip, tip + pol(a - 1.35, 0.55, 0.05), tip + pol(a - 2.0, 0.95, 0.35)], [0.3, 0.2, 0.05], 8)

    # what the storm took with it: thin, torn and bent steel plates of a ship's deck, still riding round
    tip_ = Matrix.Rotation(TILT, 3, "X")
    for n, (a, long, half, bend, what) in enumerate(DECKS):
        at = tip_ @ pol(a, ORBIT, 0) + zz * HIGH
        q = b.node(f"deck{n}", at)
        along_ = (tip_ @ pol(a + math.pi / 2, 1, 0)).normalized()
        out = (tip_ @ pol(a, 1, 0)).normalized()
        up = (along_.cross(-out)).normalized()
        if up.z < 0:
            up = -up
        up = (up + out * d.uniform(-0.45, 0.45)).normalized()
        f = frame(Vector(), along_, up.cross(along_))

        def high(x, y):
            return bend * ((x / long) ** 2 - 0.35) + 0.12 * bend * x * y + 0.07 * math.sin(3.1 * x + n) * math.cos(2.3 * y)

        # the edge is torn: every cut across the plate ends somewhere else
        stations = []
        for i in range(10):
            x = -long + 2 * long * i / 9
            jag = (0.55 if i in (0, 9) else 1.0) * half
            stations.append((x, -jag * d.uniform(0.55, 1.15), jag * d.uniform(0.55, 1.15)))
        sheet_ = []
        for x, lo, hi in stations:
            ys = [lo + (hi - lo) * k / 5 for k in range(6)]
            sheet_.append([(x, y, high(x, y)) for y in ys] + [(x, y, high(x, y) - 0.13) for y in reversed(ys)])
        q.loft("Detail" if n % 3 else "Accent", f, sheet_)
        # what is left of the paint, a stiffener underneath and a torn flap that is bent up
        for y in (-0.35 * half, 0.3 * half):
            pipe(q, "Hardware", [f @ Vector((x, y, high(x, y) - 0.24)) for x, _, _ in stations[1:-1]], 0.13, 6, 1)
        q.bent(
            "Accent" if n % 3 else "Ivory",
            [f @ Vector((x, half * 0.05, high(x, 0) + 0.04)) for x, _, _ in stations[2:7]],
            [0.5, 0.62, 0.45, 0.55, 0.2],
            0.07,
            f.to_3x3() @ Vector((0, 1, 0)),
            0.02,
        )
        x, lo, hi = stations[7]
        q.horn(
            "Detail",
            [
                f @ Vector((x, hi * 0.8, high(x, hi))),
                f @ Vector((x + 0.3, hi + 0.35, high(x, hi) + 0.35)),
                f @ Vector((x + 0.75, hi + 0.3, high(x, hi) + 0.95)),
            ],
            [0.34, 0.2, 0.03],
            4,
            0.3,
            f.to_3x3() @ Vector((1, 0, 0)),
        )
        for i in range(1, 9):
            x, lo, hi = stations[i]
            for y, size in ((lo * 0.75, 0.11 + 0.07 * (i % 3)), (hi * 0.75, 0.2 - 0.05 * (i % 3))):
                q.rivet(f, x, y, high(x, y), size)
        g = lambda x, y, h: f @ Vector((x, y, h))
        if what == "buoy":
            c = g(0.1, 0.0, 0.55)
            torus(q, "Gold", c, g(1, 0, 0) - g(0, 0, 0), g(0, 1, 0) - g(0, 0, 0), 0.78, 0.25)
            for i in range(4):
                u = TAU * i / 4 + 0.4
                torus(q, "Ivory", c, g(1, 0, 0) - g(0, 0, 0), g(0, 1, 0) - g(0, 0, 0), 0.78, 0.29, 4, u - 0.24, u + 0.24)
        if what == "rail":
            posts = [(-1.6, 0.85), (-0.55, 0.95), (0.5, 0.75), (1.35, 0.95)]
            for x, y in posts:
                spun(q, "Detail", g(x, y, 0.0), g(x, y, 1.5), [(0, 0.19), (0.12, 0.11), (0.9, 0.11), (0.93, 0.17), (1, 0.12)], 8)
            for h in (0.9, 1.42):
                pipe(q, "Gold", [g(x, y, h) for x, y in posts] + ([g(1.9, 0.3, h - 0.35)] if h > 1 else []), 0.1, 8, 3)
        if what == "hatch":
            c = g(0.1, 0.0, 0.3)
            spun(q, "Gold", c, c + up * 0.3, [(0, 0.95), (0.6, 0.95), (1, 0.82)], 20)
            spun(q, "Hardware", c + up * 0.25, c + up * 0.38, [(0, 0.66), (1, 0.6)], 20)
            torus(q, "Accent", c + up * 0.55, along_, up.cross(along_), 0.45, 0.09)
            for u in (0, math.pi / 2):
                e = (f.to_3x3() @ Vector((math.cos(u), math.sin(u), 0))) * 0.45
                pipe(q, "Accent", [c + up * 0.55 - e, c + up * 0.55 + e], 0.08, 6, 1)
        if what == "bollard":
            for x in (-0.55, 0.55):
                spun(q, "Hardware", g(x, 0.1, 0.25), g(x, 0.1, 1.25), [(0, 0.42), (0.2, 0.3), (0.7, 0.3), (0.82, 0.45), (1, 0.38)], 14)
            pipe(
                q,
                "Gold",
                [
                    g(-0.55, -0.3, 0.6),
                    g(0.0, 0.45, 0.7),
                    g(0.55, -0.3, 0.85),
                    g(0.55, 0.45, 0.9),
                    g(-0.55, 0.5, 0.55),
                    g(-1.7, -0.1, 0.4),
                    g(-2.1, -0.4, -0.6),
                ],
                0.15,
                8,
                5,
            )

    b.spots["arms"] = [ARMS, SWEEP, ROOT, TIP]
    b.shine = dict(
        Primary=(0.15, 0.58),
        Secondary=(0.45, 0.22),
        Accent=(0.3, 0.45),
        Hardware=(0.6, 0.4),
        Detail=(0.65, 0.48),
        Gold=(0.55, 0.5),
        Ivory=(0.1, 0.6),
        Copper=(0.55, 0.35),
    )

    # Blender numbers a mesh whose name a loose piece still holds, such as "Accent.006". The game reads the name, so take it off.
    finish = b.finish

    def named():
        objects, removed = finish()
        for o in objects:
            stem, _, last = o.name.rpartition(".")
            if last.isdigit():
                o.name = o.data.name = stem
        return objects, removed

    b.finish = named
    return b
