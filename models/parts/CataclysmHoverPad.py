"""Cataclysm hover pad, "Hurricane Pad" (set: Hurricane). A hurricane as it looks from space, built as a lift rotor: five
separate arms of blue-white water, bent down into claws, turn around a still, open eye under a flat steel gearbox. Torn
grey plates of a ship's deck circle it on a tilted orbit."""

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
    Copper="#474e58",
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

ARMS, SWEEP, ROOT, TIP = 5, 1.5, 3.75, 9.6
# Each torn plate: where it is on the orbit, half its length and half its width, how it bends, and what is left on it.
DECKS = (
    (0.3, 2.9, 1.9, 0.5, "rail"),
    (1.55, 2.5, 1.6, -0.35, "hatch"),
    (2.8, 3.0, 1.8, -0.45, ""),
    (4.1, 2.4, 1.7, 0.45, "bollard"),
    (5.3, 2.8, 1.75, 0.55, "rail"),
)
# The orbit of the plates: its radius, the height of its middle and how far it is tipped.
ORBIT, HIGH, TILT = 7.3, 1.75, 0.13


def pol(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def height(s):
    """The arm rises a little over its shoulder and then hooks down, so that the side view is five claws of water."""
    return 0.1 + 1.5 * s - 5.0 * s**2.4


def arm(a0, s):
    """A point of an arm's middle line, and the angle it is at. s goes from the root to the tip."""
    a = a0 - SWEEP * s
    r = ROOT * (TIP / ROOT) ** s
    return pol(a, r, height(s)), a


def lean(a, s):
    """The way across an arm: outwards, and pitched like the blade of a fan."""
    pitch = 0.62 - 0.2 * s
    return Vector((math.cos(a) * math.cos(pitch), math.sin(a) * math.cos(pitch), -math.sin(pitch)))


def width(s):
    return 0.35 + 2.1 * (1 - s) ** 0.9 * min(1, 0.6 + s * 3)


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

    # the hub: a flat dark steel gearbox with one thin yellow band, on a narrow bolted neck
    wide = lambda ch, prof, n=40: p.turned(ch, (0, 0, 0), (0, 0, 1), prof, n)
    spun(p, "Hardware", (0, 0, 4.0), (0, 0, 3.35), [(0, 2.5), (0.25, 2.8), (0.75, 2.8), (1, 2.5)], 12)
    boltring(p, Vector((0, 0, 3.98)), X, -Vector(Y), 2.2, 10, 0.22)
    spun(p, "Copper", (0, 0, 3.4), (0, 0, 1.5), [(0, 1.9), (0.15, 1.6), (0.8, 1.6), (1, 2.3)], 12)
    for k in range(8):
        e = pol(TAU * k / 8, 1, 0)
        p.slab("Hardware", frame(e * 2.0 + zz * 2.45, e, zz), box(-0.45, -0.8, 0.4, 0.8, 0.3), 0.3, 0.06)
    spun(p, "Hardware", (0, 0, 1.65), (0, 0, 0.55), [(0, 3.5), (0.2, 4.15), (0.8, 4.3), (1, 3.9)], 40)
    wide("Gold", [(1.0, 4.2), (1.0, 4.42), (1.22, 4.42), (1.22, 4.2), (1.0, 4.2)])
    for i in range(10):
        a = TAU * i / 10 + 0.15
        e, t = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)
        p.slab("Copper", face(e * 4.25 + zz * 0.85, t, zz, e), box(-0.85, -0.3, 0.85, 0.3, 0.1), 0.25, 0.05)
        for x in (-0.55, 0.55):
            p.bolt(face(e * 4.44 + zz * 0.85, t, zz, e), x, 0, 0, 0.14)
        p.bolt(frame(pol(a + 0.3, 3.4, 1.68), X, Y), 0, 0, 0, 0.24)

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
        q.bent("Primary", pts, ws, 0.6, wides, 0.18)
        # a deep blue rim of this arm alone, with a white crest
        edge = [c + w * (ws[i] * 0.5) for i, (c, w) in enumerate(zip(pts, wides))]
        tall = [1.15 - 0.85 * (i / 12) for i in range(13)]
        q.bent("Secondary", edge, tall, 0.38, [zz] * 13, 0.1)
        pipe(q, "Ivory", [c + zz * (tall[i] * 0.5) for i, c in enumerate(edge)], lambda t: 0.2 * (1 - 0.6 * t), 8, 3)
        for i in range(1, 11, 2):
            out = pol(angs[i], 1, 0)
            q.rivet(face(edge[i] + out * 0.22, pol(angs[i] + math.pi / 2, 1, 0), zz, out), 0, 0, 0, 0.22 - i * 0.01)
        inner = [c - w * (ws[i] * 0.46) for i, (c, w) in enumerate(zip(pts, wides))]
        pipe(q, "Secondary", inner, lambda t: 0.26 * (1 - 0.6 * t), 8, 3)
        # a raised blue spine of water along the back of the arm
        pipe(q, "Secondary", [c + zz * (0.42 - 0.2 * i / 12) for i, c in enumerate(pts)], lambda t: 0.3 * (1 - 0.7 * t), 8, 3)
        # cloud bands: swept slats that lie over each other along the arm, above and below
        for j in range(6):
            s = 0.09 + j * 0.135
            c, a = arm(a0, s)
            c2, a2 = arm(a0, s + 0.085)
            w, w2 = lean(a, s), lean(a2, s + 0.085)
            normal = (c2 - c).cross(w).normalized()
            if normal.z < 0:
                normal = -normal
            for side, ch in ((1, "Ivory" if j % 2 else "Secondary"), (-1, "Ivory" if j % 2 else "Secondary")):
                lift = normal * side * 0.4
                q.bent(
                    ch,
                    [c - w * width(s) * 0.34 + lift, c + lift * 1.15 + (c2 - c) * 0.45, c2 + w2 * width(s + 0.085) * 0.33 + lift],
                    [0.62 - j * 0.05] * 3,
                    0.14,
                    [(c2 - c).normalized()] * 3,
                    0.05,
                )
            for off in (-0.2, 0.18):
                at = c + w * width(s) * off - normal * 0.45
                q.rivet(frame(at, w, w.cross(-normal)), 0, 0, 0, 0.13)
        # the root is clamped to the ring, and the tip has a small fin that throws the spray
        c, a = arm(a0, 0.03)
        q.slab("Hardware", frame(c - zz * 0.55, pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)), box(-0.75, -0.9, 0.75, 0.9, 0.25), 1.0, 0.14)
        q.bolt(frame(c + zz * 0.76, X, Y), 0, 0, 0, 0.3)
        tip, a = arm(a0, 1.0)
        q.horn("Ivory", [tip, tip + pol(a - 1.1, 0.35, -0.3), tip + pol(a - 1.9, 0.45, -0.65)], [0.28, 0.18, 0.03], 8)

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
            sheet_.append([(x, y, high(x, y)) for y in ys] + [(x, y, high(x, y) - 0.09) for y in reversed(ys)])
        q.loft("Copper", f, sheet_)
        # what is left of the paint, a stiffener underneath and a torn flap that is bent up
        for y in (-0.35 * half, 0.3 * half):
            pipe(q, "Hardware", [f @ Vector((x, y, high(x, y) - 0.24)) for x, _, _ in stations[1:-1]], 0.13, 6, 1)
        for x in (-0.45 * long, 0.2 * long):
            pipe(q, "Hardware", [f @ Vector((x, y * half, high(x, y * half) + 0.05)) for y in (-0.5, -0.15, 0.2, 0.5)], 0.08, 6, 1)
        x, lo, hi = stations[7]
        q.horn(
            "Copper",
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
        if what == "rail":
            posts = [(-1.9, 1.1), (-0.65, 1.2), (0.6, 1.0), (1.7, 1.2)]
            for x, y in posts:
                spun(q, "Detail", g(x, y, 0.0), g(x, y, 1.5), [(0, 0.19), (0.12, 0.11), (0.9, 0.11), (0.93, 0.17), (1, 0.12)], 8)
            for h in (0.9, 1.42):
                pipe(q, "Detail", [g(x, y, h) for x, y in posts] + ([g(1.9, 0.3, h - 0.35)] if h > 1 else []), 0.1, 8, 3)
        if what == "hatch":
            c = g(0.1, 0.0, 0.3)
            spun(q, "Copper", c, c + up * 0.3, [(0, 0.95), (0.6, 0.95), (1, 0.82)], 20)
            spun(q, "Hardware", c + up * 0.25, c + up * 0.38, [(0, 0.66), (1, 0.6)], 20)
            torus(q, "Detail", c + up * 0.55, along_, up.cross(along_), 0.45, 0.09)
            for u in (0, math.pi / 2):
                e = (f.to_3x3() @ Vector((math.cos(u), math.sin(u), 0))) * 0.45
                pipe(q, "Detail", [c + up * 0.55 - e, c + up * 0.55 + e], 0.08, 6, 1)
        if what == "bollard":
            for x in (-0.55, 0.55):
                spun(q, "Hardware", g(x, 0.1, 0.25), g(x, 0.1, 1.25), [(0, 0.42), (0.2, 0.3), (0.7, 0.3), (0.82, 0.45), (1, 0.38)], 14)
            pipe(
                q,
                "Detail",
                [g(-0.55, -0.3, 0.6), g(0.0, 0.45, 0.7), g(0.55, -0.3, 0.85), g(0.55, 0.45, 0.9), g(-1.2, 0.2, 0.3)],
                0.13,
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
