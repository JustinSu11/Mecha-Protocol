"""Cataclysm hover pad, "Hurricane Pad" (set: Hurricane). A hurricane as it looks from space, built as a lift rotor: five
spiral arms of white plating with sea water running along them turn around a still, open eye. What the storm tore off a ship's
deck circles above it."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#e8eff2",
    Secondary="#1786cc",
    Accent="#dd4a27",
    Hardware="#14263d",
    Detail="#aab8c2",
    Gold="#e3a62c",
    Ivory="#c8dbe6",
    Copper="#2a5f8f",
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
# Each torn plate: where it hangs (angle, radius, height), how it tips, and what is left on it.
DECKS = ((0.5, 7.5, 2.1, 0.22, "buoy"), (2.0, 7.6, 1.5, -0.3, "rail"), (3.55, 7.4, 2.3, 0.18, "hatch"), (5.05, 7.5, 1.6, -0.2, "bollard"))


def pol(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def arm(a0, s):
    """A point of an arm's middle line, and the angle it is at. s goes from the root to the tip."""
    a = a0 - SWEEP * s
    r = ROOT * (TIP / ROOT) ** s
    return pol(a, r, -0.6 - 1.3 * s), a


def lean(a, s):
    """The way across an arm: outwards, and pitched like the blade of a fan."""
    pitch = 0.78 - 0.34 * s
    return Vector((math.cos(a) * math.cos(pitch), math.sin(a) * math.cos(pitch), -math.sin(pitch)))


def width(s):
    return 0.6 + 3.05 * (1 - s) ** 0.8 * min(1, 0.55 + s * 3.5)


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

    # the mount: a bolted deck flange on three curved davits that reach down to the eyewall
    spun(p, "Hardware", (0, 0, 4.0), (0, 0, 3.2), [(0, 2.5), (0.2, 2.8), (0.8, 2.8), (1, 2.5)], 12)
    boltring(p, Vector((0, 0, 3.98)), X, -Vector(Y), 2.2, 8, 0.26)
    spun(p, "Accent", (0, 0, 3.3), (0, 0, 2.5), [(0, 1.9), (0.5, 2.1), (1, 1.5)], 24)
    spun(p, "Gold", (0, 0, 2.6), (0, 0, 0.6), [(0, 1.0), (0.2, 1.3), (0.35, 1.0), (0.7, 1.0), (0.85, 1.3), (1, 1.1)], 20)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        way = [pol(a, 1.9, 3.1), pol(a, 3.4, 2.85), pol(a, 3.65, 1.6), pol(a, 3.15, 0.35)]
        p.horn("Primary", way, [0.55, 0.5, 0.42, 0.34], 8, 0.7)
        for point in (way[1], way[2]):
            lug(p, point - pol(a + math.pi / 2, 0.55, 0), point + pol(a + math.pi / 2, 0.55, 0), 0.34)
        braid(
            p, [pol(a + 0.5, 1.4, 2.7), pol(a + 0.75, 2.6, 2.3), pol(a + 0.9, 3.0, 1.2), pol(a + 0.8, 3.05, 0.4)], 0.17, "Gold", "Hardware"
        )
        gauge(p, frame(pol(a + TAU / 6, 1.35, 1.7), pol(a + TAU / 6 + math.pi / 2, 1, 0), zz), 0.62, "Gold")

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
        q.bent("Primary", pts, ws, 0.3, wides, 0.12)
        # the water: a fat blue channel along the outer edge, and a second, thinner one inside
        edge = [c + w * (ws[i] * 0.5 - 0.05) for i, (c, w) in enumerate(zip(pts, wides))]
        pipe(q, "Secondary", edge, lambda t: 0.36 * (1 - 0.7 * t), 10, 3)
        inner = [c - w * (ws[i] * 0.36) - zz * 0.2 for i, (c, w) in enumerate(zip(pts, wides))]
        pipe(q, "Secondary", inner[1:-1], lambda t: 0.19 * (1 - 0.6 * t), 8, 3)
        # cloud bands: swept slats that lie over each other along the arm, above and below
        for j in range(7):
            s = 0.07 + j * 0.122
            c, a = arm(a0, s)
            c2, a2 = arm(a0, s + 0.085)
            w, w2 = lean(a, s), lean(a2, s + 0.085)
            normal = (c2 - c).cross(w).normalized()
            if normal.z < 0:
                normal = -normal
            for side, ch in ((1, "Ivory"), (-1, "Ivory" if j % 2 else "Secondary")):
                lift = normal * side * 0.26
                q.bent(
                    ch,
                    [c - w * width(s) * 0.34 + lift, c + lift * 1.15 + (c2 - c) * 0.45, c2 + w2 * width(s + 0.085) * 0.33 + lift],
                    [0.62 - j * 0.05] * 3,
                    0.14,
                    [(c2 - c).normalized()] * 3,
                    0.05,
                )
            for off in (-0.2, 0.18):
                at = c + w * width(s) * off - normal * 0.34
                q.rivet(frame(at, w, w.cross(-normal)), 0, 0, 0, 0.13)
        # the root is clamped to the ring, and the tip has a small fin that throws the spray
        c, a = arm(a0, 0.03)
        q.slab("Hardware", frame(c - zz * 0.45, pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)), box(-0.75, -1.0, 0.75, 1.0, 0.25), 0.9, 0.14)
        q.bolt(frame(c + zz * 0.46, X, Y), 0, 0, 0, 0.3)
        tip, a = arm(a0, 1.0)
        q.horn("Secondary", [tip, tip + pol(a - 1.35, 0.55, 0.05), tip + pol(a - 2.0, 0.95, 0.35)], [0.3, 0.2, 0.05], 8)

    # what the storm took with it: torn pieces of a ship's deck, still riding round
    for n, (a, r, z, tip_, what) in enumerate(DECKS):
        at = pol(a, r, z)
        q = b.node(f"deck{n}", at)
        out, along_ = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)
        up = (zz + out * tip_).normalized()
        f = frame(Vector(), along_, up.cross(along_))
        jag = [
            (-1.9, -0.9),
            (-1.0, -1.25),
            (-0.5, -0.85),
            (0.5, -1.3),
            (1.75, -1.0),
            (1.45, -0.2),
            (2.0, 0.35),
            (1.3, 1.2),
            (0.3, 0.85),
            (-0.3, 1.3),
            (-1.6, 1.05),
            (-1.35, 0.25),
            (-2.05, -0.15),
        ]
        q.slab("Accent" if n % 2 == 0 else "Primary", f, jag, 0.34, 0.08)
        q.slab(
            "Secondary" if n % 2 == 0 else "Accent",
            f @ Matrix.Translation((0, 0, -0.16)),
            [(x * 0.86, y * 0.86) for x, y in jag],
            0.18,
            0.05,
        )
        for x in (-1.0, 0.1, 1.0):  # the beams under the deck, sheared off at different lengths
            q.slab(
                "Detail",
                f @ Matrix.Translation((x, d.uniform(-0.2, 0.2), -0.55)),
                box(-0.13, -1.3, 0.13, 1.25 + d.uniform(-0.3, 0.3), 0.04),
                0.45,
                0.05,
            )
        for i in range(9):  # tread bars
            x, y = -1.25 + (i % 3) * 1.0 + (i // 3) * 0.2, -0.6 + (i // 3) * 0.6
            q.slab(
                "Detail",
                f @ Matrix.Translation((x, y, 0.33)) @ Matrix.Rotation(0.6 if i % 2 else -0.6, 4, "Z"),
                box(-0.32, -0.07, 0.32, 0.07, 0.03),
                0.09,
                0.02,
            )
        for x, y in ((-1.5, -0.7), (1.4, -0.75), (1.0, 0.8), (-1.2, 0.8)):
            q.rivet(f, x, y, 0.34, 0.14)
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
                spun(q, "Detail", g(x, y, 0.3), g(x, y, 1.5), [(0, 0.19), (0.12, 0.11), (0.9, 0.11), (0.93, 0.17), (1, 0.12)], 8)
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

        for bm in q.mesh.values():  # all of the plate, a quarter larger
            for v in bm.verts:
                v.co *= 1.24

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
    return b
