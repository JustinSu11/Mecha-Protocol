"""God seeker, "Fathom". A deep-sea lantern. A glass and gold jellyfish bell sits around a slim gun like a lampshade, mouth to the rear, and paper prayer ribbons and glass tentacles trail back along it. The mech is at -x, the muzzle at +y"""

from kit.specials import *  # noqa: F403

GRADE = "God"
PAINTS = dict(
    Primary="#e6e1d0",
    Secondary="#0b5866",
    Accent="#c98e24",
    Hardware="#0d2229",
    Detail="#e9c56a",
    Ivory="#d9d0b4",
    Foam="#4fb3ab",
    Red="#d0503a",
    Copper="#a8ffe0",
)
MESHES = meshes({"Secondary.HaloA": [("ribbons", None)], "Secondary.HaloB": [("floats", None)]})
GLOW = "#48d28a"
# How many triangles the model has that every mech carries. The whole one shows up close.
PLAIN = 9000


def jelly(point, _facing):
    """The light in the bell rises in bands."""
    band = 0.5 + 0.5 * math.sin(point.y * 3.4 + 3 * noise.noise(point * 1.6))
    much = 0.5 + 0.5 * band
    return (0.3 + 0.7 * band * band, much, much)


SHADES = {"Glow": jelly}


def build():

    b = Remake("GodSeeker", (8, 20, 8), PAINTS, MESHES)
    p = b.main
    p.bevel = 0
    V3 = Vector
    CX = 0.25
    rr = random.Random(4)
    AXm = Matrix.Translation((CX, 0, 0))

    def radial(a):
        return V3((math.cos(a), 0, math.sin(a)))

    def tang(a):
        return V3((-math.sin(a), 0, math.cos(a)))

    def cyl(a, y, r):
        return V3((CX, y, 0)) + radial(a) * r

    def ringy(q, ch, y, r, w, h, sides=40):
        tube(
            q,
            ch,
            [(y - w / 2, r - h), (y - w / 2, r - h * 0.25), (y - w / 4, r), (y + w / 4, r), (y + w / 2, r - h * 0.25), (y + w / 2, r - h)],
            sides,
            AXm,
        )

    # ---- the gun: a slim white barrel with gold collars and deep sea sleeves, right through the bell
    tube(p, "Primary", [(-7.4, 0.3), (-7.4, 0.86), (1.0, 0.8), (1.0, 0.66), (9.2, 0.5), (9.2, 0.28)], 24, AXm)
    for y0, y1, r in ((-5.6, -3.6, 0.98), (-0.2, 1.2, 0.96), (5.0, 7.3, 0.78)):
        ringy(p, "Secondary", (y0 + y1) / 2, r, y1 - y0, 0.3, 16)
        for y in (y0, y1):
            ringy(p, "Accent", y, r + 0.14, 0.24, 0.35, 24)
        for i in range(8):
            a = TAU * i / 8
            p.slab(
                "Detail",
                face(cyl(a, (y0 + y1) / 2, r - 0.05), Y, tang(a), radial(a)),
                [(-0.55, 0), (0, -0.12), (0.55, 0), (0, 0.12)],
                0.12,
                0.03,
            )
    for k in range(8):
        y = 7.55 + k * 0.2
        ringy(p, "Accent" if k % 2 else "Secondary", y, 0.72 - 0.012 * k + (0.06 if k % 2 else 0), 0.14, 0.25, 20)
    # the mouth of the gun: a gold lotus of slim petals
    ringy(p, "Accent", 9.2, 0.72, 0.35, 0.4, 24)
    for i in range(6):
        a = TAU * i / 6
        p.bent("Accent", [cyl(a, 9.15, 0.62), cyl(a, 9.55, 0.78), cyl(a, 10.0, 0.52)], [0.44, 0.34, 0.03], 0.1, tang(a), 0.02)
        p.bent("Primary", [cyl(a + TAU / 12, 9.1, 0.6), cyl(a + TAU / 12, 9.45, 0.66)], [0.36, 0.08], 0.09, tang(a + TAU / 12), 0.02)
    spun(p, "Glow", (CX, 9.18, 0), (CX, 9.36, 0), [(0, 0.34), (1, 0.26)], 14)
    # ---- the darts: eight gold needles racked around the barrel ahead of the bell, each with a paper tag
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        R = 1.42
        pipe(p, "Accent", [cyl(a, 4.9, R), cyl(a, 8.0, R)], 0.11, 6, 1)
        spun(p, "Detail", cyl(a, 7.95, R), cyl(a, 9.3, R), [(0, 0.11), (0.18, 0.26), (0.35, 0.16), (1, 0.006)], 6)
        spun(p, "Glow", cyl(a, 7.75, R), cyl(a, 7.96, R), [(0, 0.1), (0.5, 0.16), (1, 0.1)], 8)
        spun(p, "Secondary", cyl(a, 4.75, R), cyl(a, 5.0, R), [(0, 0.13), (1, 0.13)], 8)
        for s in (1, -1):
            p.slab("Detail", frame(cyl(a, 4.95, R), Y, tang(a) * s), [(0, 0), (0.75, 0), (0.2, 0.26), (-0.1, 0.26)], 0.05, 0.01)
        tag = [cyl(a, 4.8, R + 0.05), cyl(a, 4.35, R + 0.3) + tang(a) * 0.08, cyl(a, 3.8, R + 0.34) - tang(a) * 0.04]
    for y, r in ((5.45, 1.62),):
        ringy(p, "Accent", y, r, 0.2, 0.2, 48)
        for i in range(4):
            a = TAU * i / 4
            pipe(p, "Secondary", [cyl(a, y, 0.6), cyl(a, y, r - 0.1)], 0.09, 6, 1)
    # the paper tags of the darts hang from the back ring
    tags = b.node("tags", (CX, 0, 0), None, 0)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        o = radial(a) * 1.62 + yv(5.45)
        t = tang(a)
        pipe(tags, "Accent", [o, o + radial(a) * 0.2 + yv(-0.3)], 0.03, 4, 1)
        tags.bent(
            "Ivory",
            [o + radial(a) * 0.2 + yv(-0.2), o + radial(a) * 0.75 + yv(-0.55) + t * 0.08, o + radial(a) * 1.05 + yv(-1.2) - t * 0.05],
            [0.36, 0.46, 0.44],
            0.07,
            t,
            0.01,
        )
        tags.slab(
            "Red",
            face(o + radial(a) * 0.8 + yv(-0.62) + t * 0.1, (radial(a) * 0.5 - yv(1)).normalized(), t, radial(a)),
            box(-0.14, -0.11, 0.14, 0.11, 0.04),
            0.05,
            0.01,
        )
    # ---- the lantern's foot at the back: a stepped deep sea drum, a six cornered cap with curled corners, a pearl
    ringy(p, "Secondary", -7.25, 1.5, 1.3, 0.9, 6)
    ringy(p, "Accent", -6.55, 1.72, 0.26, 0.6, 6)
    ringy(p, "Accent", -7.95, 1.72, 0.26, 0.6, 6)
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        p.slab("Glow", face(cyl(a, -7.25, 1.3), Y, tang(a), radial(a)), [(-0.34, 0), (0, -0.28), (0.34, 0), (0, 0.28)], 0.1, 0.02)
        a = TAU * i / 6
        pipe(p, "Accent", [cyl(a, -7.9, 1.55), cyl(a, -8.5, 1.5), cyl(a, -8.75, 2.0), cyl(a, -8.45, 2.3)], lambda t: 0.17 - 0.09 * t, 6, 6)
        p.ball("Detail", tuple(cyl(a, -8.4, 2.32)), 0.15, 8)
    spun(p, "Primary", (CX, -8.0, 0), (CX, -9.1, 0), [(0, 1.55), (0.3, 1.3), (0.6, 0.7), (1, 0.42)], 6)
    spun(p, "Accent", (CX, -9.05, 0), (CX, -10.0, 0), [(0, 0.5), (0.15, 0.32), (0.3, 0.3), (0.55, 0.55), (0.75, 0.5), (1, 0.02)], 16)
    # ---- the lug to the mech
    lug(p, (-3.58, -4.6, 0), (CX - 0.7, -4.6, 0), 1.5)
    ringy(p, "Accent", -4.6, 1.3, 0.7, 0.5, 24)
    # ---- the bell
    bell = b.node("bell", (CX, 1.4, 0), None, 0)
    TAB = [
        (0, 0.45, 4.6),
        (0.1, 1.3, 4.45),
        (0.22, 2.1, 4.05),
        (0.36, 2.72, 3.4),
        (0.52, 3.05, 2.55),
        (0.68, 3.06, 1.65),
        (0.82, 2.84, 0.9),
        (0.92, 2.95, 0.42),
        (1.0, 3.5, 0.0),
    ]

    def prof(u):  # u from the crown (0) to the rim (1)
        for (u0, r0, y0), (u1, r1, y1) in zip(TAB, TAB[1:]):
            if u <= u1:
                k = (u - u0) / (u1 - u0)
                return r0 + (r1 - r0) * k, y0 + (y1 - y0) * k
        return TAB[-1][1], TAB[-1][2]

    def bp(a, u, dr=0.0):
        r, y = prof(u)
        r = max(r + dr, 0.9)
        return radial(a) * r + yv(y - 1.4)

    b.spots["profile"] = [[max(prof(i / 24)[0], 0.9), prof(i / 24)[1]] for i in range(25)]
    NR = 12
    for i in range(NR):
        a = TAU * i / NR
        pipe(bell, "Accent", [bp(a, k / 12) for k in range(13)], lambda t: 0.1 + 0.07 * t, 7, 2)
        pipe(bell, "Primary", [bp(a + TAU / NR / 2, 0.22 + 0.78 * k / 10) for k in range(11)], lambda t: 0.045 + 0.03 * t, 5, 2)
        for u in (0.5,):
            c = bp(a, u, 0.1)
            n = (bp(a, u, 0.5) - c).normalized()
            spun(bell, "Primary", c - n * 0.08, c + n * 0.16, [(0, 0.24), (0.6, 0.22), (1, 0.13)], 10)
            bell.ball("Glow", tuple(c + n * 0.17), 0.09, 8)
        # the lappets of the rim: white scallops with a gold edge and a pearl
        am = a + TAU / NR / 2
        pts = [bp(am, 0.98, 0.0), bp(am, 1.0, 0.1) + yv(-0.45), bp(am, 1.0, 0.0) + yv(-0.95)]
        bell.bent("Secondary", pts, [1.6, 1.2, 0.26], 0.14, tang(am), 0.03)
        for s in (1, -1):
            pipe(bell, "Accent", [pts[0] + tang(am) * s * 0.82, pts[1] + tang(am) * s * 0.62, pts[2] + tang(am) * s * 0.1], 0.075, 5, 4)
        bell.ball("Accent", tuple(bp(am, 0.99, 0.2)), 0.2, 10)
        bell.ball("Glow", tuple(bp(am, 0.99, 0.24)), 0.13, 8)
    for u, th in ((0.99, 0.17),):
        bell.loop("Accent", [bp(TAU * k / 48, u, 0.02) for k in range(48)], th, 6)
    bell.loop("Secondary", [bp(TAU * k / 48, 0.9, 0.04) for k in range(48)], 0.13, 6)

    # pearl enamel plates over the crown and a deep sea skirt at the lip, so the bell shows its shape without light
    def shellband(ch, u0, u1, a0, a1, dr, th, n=6, m=7):
        rings = []
        for i in range(m + 1):
            a = a0 + (a1 - a0) * i / m
            rings.append(
                [tuple(bp(a, u0 + (u1 - u0) * k / n, dr)) for k in range(n + 1)]
                + [tuple(bp(a, u0 + (u1 - u0) * k / n, dr - th)) for k in range(n, -1, -1)]
            )
        bell.loft(ch, F, rings)

    for i in range(NR):
        a = TAU * i / NR
        am = a + TAU / NR / 2
        shellband("Primary", 0.05, 0.3 if i % 2 else 0.37, a + 0.03, a + TAU / NR - 0.03, 0.06, 0.14)
        edge = 0.3 if i % 2 else 0.37
        pipe(
            bell,
            "Accent",
            [bp(a + 0.03 + (TAU / NR - 0.06) * k / 8, edge + 0.06 * math.sin(math.pi * k / 8), 0.1) for k in range(9)],
            0.08,
            5,
            1,
        )
        shellband("Secondary", 0.83, 0.98, a + 0.02, a + TAU / NR - 0.02, 0.03, 0.14, 4, 5)
        pipe(
            bell,
            "Accent",
            [bp(a + 0.02 + (TAU / NR - 0.04) * k / 8, 0.83 - 0.09 * math.sin(math.pi * k / 8), 0.09) for k in range(9)],
            0.07,
            5,
            1,
        )
    # the crown: a gold cap round the barrel with small leaves
    r0, y0 = prof(0.1)
    tube(
        bell,
        "Accent",
        [(prof(0)[1] - 1.55, 0.62), (prof(0)[1] - 1.55, r0 + 0.15), (prof(0)[1] - 1.2, 0.95), (prof(0)[1] - 1.0, 0.7)],
        24,
        Matrix(),
    )
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        bell.bent("Detail", [bp(a, 0.08, 0.1), bp(a, 0.17, 0.2), bp(a, 0.25, 0.1)], [0.34, 0.3, 0.03], 0.08, tang(a), 0.02)
    # inside: the four glowing rings of a moon jelly, the canals, and a lamp heart around the barrel
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        e, t = radial(a), tang(a)
        c = e * 1.8 + yv(0.95)
        u1 = (e * 0.55 + yv(0.83)).normalized()
        path = lambda s, rad: [
            c + t * math.cos(q) * rad + u1 * math.sin(q) * rad * 0.95
            for q in [-0.9 + s * (math.pi + 1.8) * i / 18 - 0.0 for i in range(19)]
        ]
        pipe(bell, "Glow", path(1, 0.9), lambda v: 0.14 + 0.18 * math.sin(v * math.pi), 8, 2)
        pipe(bell, "Foam", path(1, 0.48), 0.09, 6, 2)
    for i in range(8):
        a = TAU * i / 8
        pipe(bell, "Glow", [bp(a, 0.14 + 0.84 * k / 9, -0.2) + tang(a) * 0.1 * math.sin(k * 1.7) for k in range(10)], 0.045, 4, 2)
    spun(bell, "Glow", (0, -1.6, 0), (0, 1.2, 0), [(0, 0.8), (0.2, 1.0), (0.5, 0.84), (0.8, 1.0), (1, 0.8)], 16)
    for i in range(8):
        a = TAU * i / 8
        pipe(
            bell,
            "Accent",
            [
                radial(a) * 1.0 + yv(-1.75),
                radial(a) * 1.38 + yv(-0.9),
                radial(a) * 1.2 + yv(-0.1),
                radial(a) * 1.38 + yv(0.6),
                radial(a) * 0.95 + yv(1.4),
            ],
            0.075,
            5,
            4,
        )
    for y in (-1.75, 1.4):
        tube(bell, "Accent", [(y - 0.12, 0.8), (y - 0.12, 1.1), (y + 0.12, 1.1), (y + 0.12, 0.8)], 24, Matrix())
    # the folded frills: four ruffled arms that hang out of the mouth
    for k in range(4):
        a = TAU * k / 4
        for s, ch in ((1, "Foam"), (-1, "Primary")):
            rings = []
            for i in range(29):
                u = i / 28
                y = 0.1 - 4.6 * u
                rin = 0.9 + 0.2 * u
                w = (1.15 * math.sin(math.pi * min(1, u * 0.85 + 0.12))) * (1 - 0.35 * u)
                wav = 0.34 * math.sin(u * 22 + s + k)
                ang = a + s * (0.12 + 0.1 * u)
                p0 = radial(ang) * rin + yv(y - 1.4)
                p1 = radial(ang + s * wav * 0.45) * (rin + w) + yv(y - 1.4 + 0.25 * math.cos(u * 22 + s + k))
                n = tang(ang) * 0.035
                rings.append([tuple(p0 + n), tuple(p1 + n), tuple(p1 - n), tuple(p0 - n)])
            bell.loft(ch, F, rings)
            pipe(bell, "Accent", [V3(r[1]) for r in rings], lambda v: 0.06 - 0.035 * v, 4, 1)
    # ---- what trails back: paper prayer ribbons with gold seals, and glass tentacles strung with beads
    rib = b.node("ribbons", (CX, 0, 0), None, 0)

    def trail(a, u, r0, r1, L, ph, amp):
        y = 1.0 - L * u
        r = r0 + (r1 - r0) * u - 0.55 * math.sin(u * math.pi)
        return radial(a + amp * math.sin(u * 7 + ph) * u) * (r + 0.18 * math.sin(u * 11 + ph) * u) + yv(y)

    for k, deg in enumerate((15, 66, 112, 248, 294, 345)):
        a = math.radians(deg)
        L = (9.4, 7.8, 8.8, 8.2, 9.2, 7.6)[k]
        n = 22
        pts = [trail(a, i / n, 3.0, 3.25, L, k * 1.7, 0.13) for i in range(n + 1)]
        wide = [
            (tang(a) * math.cos(0.5 * math.sin(i * 0.45 + k)) + radial(a) * math.sin(0.5 * math.sin(i * 0.45 + k))) for i in range(n + 1)
        ]
        rib.bent("Ivory", pts, [0.56 - 0.1 * (i / n) for i in range(n + 1)], 0.06, wide, 0.01)
        for s in (1, -1):
            pipe(rib, "Accent", [pts[i] + wide[i] * s * (0.28 - 0.05 * i / n) for i in range(n + 1)], 0.035, 4, 1)
        for i in (4, 9, 14):
            f = face(pts[i] + radial(a) * 0.06, (pts[i + 1] - pts[i]).normalized(), wide[i], radial(a))
            rib.slab("Accent", f, [(-0.3, 0), (0, -0.22), (0.3, 0), (0, 0.22)], 0.05, 0.01)
            rib.slab("Red" if i == 9 else "Secondary", f, box(-0.11, -0.08, 0.11, 0.08, 0.03), 0.09, 0.01)
        for s in (1, -1):  # a cut swallow tail
            d = (pts[-1] - pts[-2]).normalized()
            o = pts[-1] + wide[-1] * s * 0.17
            rib.bent("Ivory", [o - d * 0.1, o + d * 0.65 + wide[-1] * s * 0.12], [0.28, 0.02], 0.06, wide[-1], 0.01)
    for k, deg in enumerate((40, 90, 134, 226, 270, 320)):
        a = math.radians(deg)
        L = (7.6, 9.2, 6.8, 7.2, 8.8, 8.0)[k]
        P_ = pipe(rib, "Foam", [trail(a, i / 12, 2.75, 2.4, L, k * 2.3 + 1, 0.22) for i in range(13)], lambda t: 0.11 - 0.05 * t, 6, 3)
        for j, i in enumerate(range(4, len(P_) - 2, 5)):
            rib.ball("Accent" if j % 2 else "Foam", tuple(P_[i]), 0.2 - 0.012 * j, 8)
        e = P_[-1]
        d = (P_[-1] - P_[-2]).normalized()
        spun(rib, "Accent", e - d * 0.1, e + d * 0.2, [(0, 0.1), (1, 0.2)], 8)
        spun(rib, "Copper", e + d * 0.18, e + d * 0.75, [(0, 0.18), (0.4, 0.27), (1, 0.02)], 8)
    # ---- the searching head: a sense lantern on a stalk, as a jellyfish carries at its rim
    EX, EY, EZ = 2.4, 5.0, 2.2
    pipe(p, "Secondary", [cyl(0.73, 3.4, 0.7), cyl(0.73, 3.9, 2.0), V3((EX, EY - 1.0, EZ))], 0.2, 8, 6)
    spun(p, "Accent", (EX, EY - 1.15, EZ), (EX, EY - 0.8, EZ), [(0, 0.25), (0.5, 0.4), (1, 0.3)], 12)
    h = b.node("eye", (EX, EY, EZ), None, 0)
    tube(h, "Primary", [(-0.75, 0.15), (-0.65, 0.6), (-0.3, 0.88), (0.25, 0.96), (0.42, 0.86), (0.42, 0.72), (0.1, 0.68), (-0.4, 0.15)], 24)
    tube(h, "Accent", [(0.3, 0.9), (0.3, 1.06), (0.56, 1.02), (0.56, 0.84)], 24)
    for i in range(6):
        a = TAU * i / 6
        e = radial(a)
        h.horn("Accent", [e * 0.9 + yv(0.35), e * 1.06 + yv(0.75), e * 0.72 + yv(1.02)], [0.1, 0.08, 0.015], 5)
        h.ball("Accent", tuple(e * 0.72 + yv(-0.52)), 0.11, 8)
    h.ball("Glow", (0, 0.42, 0), 0.6, 20)
    tube(h, "Secondary", [(0.9, 0.24), (0.9, 0.36), (1.05, 0.36), (1.05, 0.24)], 20)
    spun(h, "Accent", (0, -0.95, 0), (0, -0.6, 0), [(0, 0.08), (0.3, 0.24), (1, 0.34)], 10)
    b.spots["eye"] = [EX, EY, EZ]
    # ---- what hovers around: a broken gold ring ahead of the bell, and glass floats in rope nets
    halo = b.node("halo", (CX, 6.35, 0), None, 0)
    for k in range(3):
        a0 = TAU * k / 3 + 0.28
        a1 = a0 + TAU / 3 - 0.56
        arc(halo, "Accent", along((0, 0, 0), (0, 1, 0)), 3.2, 3.45, a0, a1, -0.12, 0.12, 0.05, 20, 0.5)
        for i in range(5):
            a = a0 + (a1 - a0) * (i + 0.5) / 5
            u = V3((math.cos(a), 0, math.sin(a)))
        for a in (a0, (a0 + a1) / 2, a1):
            M = along((0, 0, 0), (0, 1, 0))
            u = M @ V3((math.cos(a), math.sin(a), 0))
            halo.ball("Primary", tuple(u * 3.32), 0.22, 10)
            spun(halo, "Detail", u * 3.4, u * (3.72 if a == (a0 + a1) / 2 else 3.65), [(0, 0.12), (0.35, 0.17), (1, 0.005)], 8)
            halo.ball("Glow", tuple(u * 3.33 + yv(0.22)), 0.1, 8)
    fl = b.node("floats", (CX, 0, 0), None, 0)
    for k, (a, y, r, R) in enumerate(
        (
            (0.55, -6.4, 0.62, 3.05),
            (2.0, -8.3, 0.45, 3.0),
            (4.35, -6.9, 0.55, 3.1),
            (5.6, -8.7, 0.4, 2.9),
            (5.35, 4.9, 0.5, 3.2),
        )
    ):
        c = radial(a) * R + yv(y)
        fl.ball("Foam", tuple(c), r * 0.9, 14)
        fl.ball("Copper", tuple(c + radial(a) * r * 0.72), r * 0.34, 8)
        for j in range(4):
            t = TAU * j / 4 + 0.4
            u = V3((math.cos(t), 0, math.sin(t)))
            fl.loop(
                "Accent", [c + (u * math.cos(q) + yv(math.sin(q))) * r * 0.95 for q in [TAU * i / 16 for i in range(16)]], 0.035, 4
            ) if j < 2 else None
        fl.loop("Accent", [c + V3((math.cos(TAU * i / 16), 0, math.sin(TAU * i / 16))) * r * 0.96 for i in range(16)], 0.05, 4)
        spun(fl, "Accent", c + yv(r * 0.82), c + yv(r * 1.25), [(0, r * 0.42), (0.5, r * 0.3), (1, r * 0.16)], 10)
        spun(fl, "Accent", c - yv(r * 0.85), c - yv(r * 1.1), [(0, r * 0.3), (1, r * 0.1)], 8)
        pipe(
            fl,
            "Ivory",
            [c - yv(r * 1.05), c - yv(r * 1.6) + radial(a) * 0.1, c - yv(r * 2.3)],
            lambda t: 0.05 + 0.1 * max(0, t - 0.6),
            5,
            4,
        )
    b.shine = dict(
        Primary=(0.2, 0.22),
        Secondary=(0.7, 0.26),
        Accent=(0.92, 0.24),
        Hardware=(0.5, 0.4),
        Detail=(0.85, 0.22),
        Ivory=(0, 0.75),
        Foam=(0.3, 0.15),
        Red=(0.2, 0.35),
    )
    return b
