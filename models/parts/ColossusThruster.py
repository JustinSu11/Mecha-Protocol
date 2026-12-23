"""Colossus thruster, "Volcano Vent" (set: Volcano). A volcano laid on its side and clamped in iron: basalt columns in three
steps, lava in every crack between them and in three rivers, a crust of sulfur round the one crater, and the lava lake that
pushes the mech. The mech is at +y, the eruption goes to -y."""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(
    Primary="#646276",
    Secondary="#9c6a50",
    Accent="#cc3320",
    Hardware="#1f1b1d",
    Detail="#a9a39b",
    Gold="#d9b21f",
    Rock="#453c42",
)
MESHES = {
    "Primary": [("*", ("Primary", "Rock"))],
    "Secondary.Slide": [("crust", None)],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ff5a1e"
PLAIN = 9000

# The three lava rivers: the angle each one runs at. The columns leave room for them.
RIVERS = (0.95, 3.35, 5.25)
LAKE_Y = -6.3
# The radius of the rock cone under the columns, from the foot (y = 7.2) to the lip.
CONE = [(7.2, 4.6), (6.0, 4.7), (1.0, 3.55), (-3.0, 2.7), (-8.0, 1.95)]


def around(a, r, y):
    return across(a)[0] * r + yv(y)


def apart(a, b):
    """How far two angles are apart."""
    return abs((a - b + math.pi) % TAU - math.pi)


def column(q, ch, d, a, y0, r0, y1, r1, w, cap="Secondary"):
    """One basalt column: a six sided prism from the base to its broken end, with a paler top that sits a little crooked."""
    p0, p1 = around(a, r0, y0), around(a, r1, y1)
    f = along(p0, p1, across(a)[0])
    length = (p1 - p0).length
    turn = d.uniform(-0.18, 0.18)
    tilt = (d.uniform(-0.3, 0.3), d.uniform(-0.3, 0.3))

    def ring(z, k, lean=0.0):
        pts = []
        for i in range(6):
            t = TAU * i / 6 + turn
            x, y = math.cos(t) * w * k, math.sin(t) * w * k
            pts.append((x, y, z + lean * (x * tilt[0] + y * tilt[1])))
        return pts

    split = length * d.uniform(0.45, 0.65)
    q.loft(
        ch,
        f,
        [
            ring(0, 0.7),
            ring(0.35, 0.92),
            ring(split - 0.09, 1.0),
            ring(split, 0.86),
            ring(split + 0.09, 0.99),
            ring(length - 0.45, 0.97),
            ring(length - 0.3, 0.86, 1),
        ],
    )
    # the broken end
    q.loft(cap, f, [ring(length - 0.33, 0.88, 1), ring(length - 0.05, 0.9, 1), ring(length + 0.08, 0.68, 1)])


def build():
    b = Remake("ColossusThruster", (12, 20, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    d = random.Random(8)

    # the mount against the mech: a forged flange with gussets and a stub axle into the mountain
    spun(p, "Hardware", yv(10), yv(9.0), [(0, 4.0), (0.15, 4.4), (0.85, 4.4), (1, 4.1)], 8)
    boltring(p, yv(9.98), X, Z, 3.6, 8, 0.34, 0.39)
    hoop(p, "Accent", 9.72, 10.0, 1.6, 2.5, 0.08, 12)
    for i in range(6):
        e, t = across(TAU * i / 6 + 0.26)
        p.slab("Detail", frame(e * 0.5 + yv(9.95) + t * 0.2, e, -t), box(0, 0, 1.25, 0.4, 0.1), 0.05, 0.02)
    spun(p, "Gold", yv(10), yv(9.8), [(0, 0.65), (1, 0.65)], 6)
    spun(p, "Accent", yv(9.2), yv(8.1), [(0, 3.3), (0.3, 3.55), (0.75, 3.5), (1, 3.1)], 32)
    spun(p, "Hardware", yv(8.3), yv(6.6), [(0, 2.9), (1, 3.7)], 28)

    # the mountain's rock under the columns, a dark cone with a broken foot
    tube(p, "Rock", [(7.2, 1.5), *CONE, (-8.7, 1.8), (LAKE_Y - 1.4, 2.0), (LAKE_Y, 1.7), (LAKE_Y, 0.1)], 40)

    # three steps of columns. Base, flank and the jagged rim of the crater
    def step(n, phase, y0, r0, y1, r1, w, jag, ch, room):
        for i in range(n):
            a = TAU * i / n + phase + d.uniform(-0.03, 0.03)
            if min(apart(a, r) for r in RIVERS) < room:
                continue
            column(
                p,
                ch if i % 5 else "Secondary",
                d,
                a,
                y0 + d.uniform(-0.3, 0.3),
                r0,
                y1 + d.uniform(-jag, jag),
                r1 + d.uniform(-0.12, 0.12),
                w * d.uniform(0.9, 1.08),
            )

    step(17, 0.05, 7.3, 4.82, 2.3, 4.05, 0.98, 0.9, "Primary", 0.25)
    step(13, 0.28, 3.6, 3.85, -2.9, 2.95, 0.86, 1.0, "Primary", 0.3)
    step(10, 0.1, -1.6, 2.95, -8.9, 2.45, 0.8, 0.9, "Primary", 0.25)
    for i in range(22):  # short stubs that close the foot and break the steps
        a = TAU * i / 22 + 0.13
        if min(apart(a, r) for r in RIVERS) < 0.22:
            continue
        column(p, "Primary", d, a, 7.4, 4.5, 5.0 + d.uniform(-0.9, 0.6), 5.1, 0.55)

    # the crater: one raised wall of broken rock with a jagged edge, notched where the lava spills over
    n = 28
    jag = [d.uniform(-0.45, 0.45) for _ in range(n)]
    rings = [[] for _ in range(8)]
    for i in range(n):
        a = TAU * i / n
        notch = max(0, 1 - min(apart(a, r) for r in RIVERS) / 0.36)
        top = -9.55 - jag[i] * 0.75 + 1.1 * notch
        rib = 0.42 if i % 2 else -0.12  # gullies that the rain of ash has cut into the cone
        shape = (
            (2.3, -6.0),
            (3.2 + rib * 0.6, -6.0 + jag[i]),
            (3.15 + rib + d.uniform(-0.25, 0.25), -7.3 + d.uniform(-0.35, 0.35)),
            (3.55 + rib + d.uniform(-0.3, 0.3), -8.5 + d.uniform(-0.3, 0.3)),
            (3.95 + jag[i] * 0.45 - 0.5 * notch, top + 0.3),
            (3.25 + jag[i] * 0.3, top),
            (2.6, top + 0.3),
            (2.05, -8.0),
        )
        for ring_, (r, y) in zip(rings, shape):
            ring_.append(tuple(around(a + d.uniform(-0.04, 0.04), r, y)))
    p.loft("Rock", FLAT, rings + rings[:1], False)
    for i in range(0, n, 2):  # short basalt columns that stick out of the crater's flank
        a = TAU * (i + 1) / n
        if min(apart(a, r) for r in RIVERS) < 0.3:
            continue
        column(p, "Primary", d, a, -5.6, 3.15, -8.3 + d.uniform(-0.6, 0.5), 3.85, 0.42)
    for i in range(n):  # sulfur that has crusted on the edge of the crater
        a = TAU * i / n
        if min(apart(a, r) for r in RIVERS) < 0.32 or i % 4 == 3:
            continue
        top = -9.55 - jag[i] * 0.75
        for _ in range(2):
            p.boulder(
                "Gold",
                around(a + d.uniform(-0.07, 0.07), 3.05 + d.uniform(-0.35, 0.45), top + d.uniform(-0.05, 0.2)),
                (d.uniform(0.18, 0.36), 0.14, d.uniform(0.15, 0.28)),
            )
    vents = []
    for a, y, r in ((2.15, -5.2, 3.5), (4.3, -1.0, 4.1), (0.15, 2.9, 5.05)):
        e, t = across(a)
        base = around(a, r - 0.9, y)
        top = base + e * 1.25 - yv(0.55)
        spun(p, "Rock", base, top, [(0, 0.95), (0.6, 0.6), (0.9, 0.48), (1, 0.55), (0.98, 0.32), (0.7, 0.28)], 9)
        for i in range(7):
            u = TAU * i / 7
            side = (t * math.cos(u) + yv(math.sin(u))) * 0.62
            p.boulder("Gold", base + e * 0.85 - yv(0.4) + side, (0.19, 0.19, 0.19))
        vents.append(list(top))
    b.spots["vents"] = vents

    # the iron clamps: two bolted bands, and tie rods with turnbuckles that pull them against the flange
    for y, r, w in ((4.3, 5.25, 1.9), (-3.4, 3.55, 1.6)):
        hoop(p, "Accent", y - w / 2, y + w / 2, r - 0.45, r + 0.45, 0.18, 12)
        for edge in (y - w / 2, y + w / 2):
            hoop(p, "Hardware", edge - 0.16, edge + 0.16, r - 0.45, r + 0.6, 0.08, 12)
        hoop(p, "Hardware", y - 0.14, y + 0.14, r, r + 0.56, 0.06, 12)
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            e, t = across(a)
            flat_ = (r + 0.45) * math.cos(math.pi / 12)
            if i % 4 != 1:
                for s in (-0.55, 0.55):
                    p.bolt(face(e * flat_ + t * s + yv(y - w * 0.26), t, yv(1), e), 0, 0, 0, 0.19)
                    p.bolt(face(e * flat_ + t * s + yv(y + w * 0.26), t, yv(1), e), 0, 0, 0, 0.19)
            else:  # the two ears of a joint, pulled together by a fat bolt
                for s in (-0.45, 0.45):
                    p.slab(
                        "Accent",
                        face(e * (flat_ - 0.1) + t * s + yv(y), yv(1), e, t),
                        [(-w * 0.45, 0), (w * 0.45, 0), (w * 0.28, 0.66), (-w * 0.28, 0.66)],
                        0.3,
                        0.05,
                    )
                pin = e * (flat_ + 0.28) + yv(y)
                spun(
                    p,
                    "Detail",
                    pin - t * 0.95,
                    pin + t * 0.95,
                    [(0, 0.24), (0.12, 0.36), (0.2, 0.19), (0.8, 0.19), (0.88, 0.36), (1, 0.24)],
                    6,
                )
    for i in range(4):
        a = TAU * i / 4 + 2.05
        e, t = across(a)
        way = [around(a, 4.35, 8.7), around(a, 5.75, 5.0), around(a, 4.05, -3.4)]
        for u, v in zip(way, way[1:]):
            spun(p, "Hardware", u, v, [(0, 0.24), (1, 0.24)], 8)
            m, way_ = u.lerp(v, 0.5), (v - u).normalized()
            spun(p, "Gold", m - way_ * 0.75, m + way_ * 0.75, [(0, 0.3), (0.12, 0.46), (0.3, 0.34), (0.7, 0.34), (0.88, 0.46), (1, 0.3)], 6)
        for q_ in way:
            p.ball("Detail", q_, 0.38, 10)

    # inside the crater: the glowing throat and the lake, with plates of cooled crust that float on it
    wall = b.node("throat")
    tube(wall, "Glow", [(LAKE_Y - 0.1, 1.75), (LAKE_Y - 0.1, 1.9), (-9.0, 2.55), (-9.0, 2.4)], 44)
    lake = b.node("lake")
    spun(lake, "Glow", yv(LAKE_Y - 0.08), yv(LAKE_Y - 0.25), [(0, 1.9), (1, 1.75)], 40)
    crust = b.node("crust")
    for a, r, size in ((0.4, 1.25, 0.55), (1.9, 0.75, 0.42), (2.9, 1.4, 0.45), (4.1, 1.1, 0.6), (5.5, 1.35, 0.42)):
        c = around(a, r, LAKE_Y - 0.34)
        pts = [
            (math.cos(TAU * i / 6 + a) * size * d.uniform(0.7, 1.15), math.sin(TAU * i / 6 + a) * size * d.uniform(0.7, 1.15))
            for i in range(6)
        ]
        crust.slab("Rock", face(c, X, Z, (0, -1, 0)), pts, 0.28, 0.1)

    # lava under the columns: it shows in every crack
    shell_ = b.node("seams")
    tube(shell_, "Glow", [(y, r + 0.1) for y, r in CONE] + [(y, r) for y, r in reversed(CONE)], 40)

    # and three rivers that spill over the lip and run down the flanks, between banks of clinker
    for k, a0 in enumerate(RIVERS):
        flow = b.node(f"river{k}")
        path = [
            (-6.6, 1.95, 0.0),
            (-8.4, 2.4, 0.0),
            (-8.9, 3.15, 0.01),
            (-8.3, 3.85, 0.04),
            (-6.0, 3.65, -0.11),
            (-3.6, 3.45, 0.09),
            (-1.0, 3.95, -0.08),
            (1.8, 4.55, 0.1),
            (4.0, 5.0, -0.04),
            (6.2, 5.1, 0.05),
        ]
        pts = [around(a0 + s, r, y) for y, r, s in path]
        widths = [0.5, 0.7, 0.75, 0.8, 0.55, 0.95, 0.65, 1.15, 1.6, 0.8]
        flow.bent("Glow", pts, widths, 0.32, [across(a0 + s)[1] for _, _, s in path], 0.14)
        for y, r, s in path[3:]:
            for side in (-1, 1):
                e, t = across(a0 + s)
                p.boulder(
                    "Rock",
                    e * (r + 0.02) + t * side * 0.72 + yv(y + d.uniform(-0.5, 0.5)),
                    (d.uniform(0.3, 0.55), d.uniform(0.4, 0.85), d.uniform(0.3, 0.5)),
                )
        for y, s in ((-4.9, 0.02), (0.4, -0.03)):  # a plate of crust that rides on the river
            e, t = across(a0 + s)
            p.boulder("Rock", e * (3.1 if y < 0 else 4.4) + t * 0.2 * (1 if y < 0 else -1) + yv(y), (0.36, 0.55, 0.3))

    b.spots["lake"] = [0, LAKE_Y, 0]
    b.spots["rivers"] = list(RIVERS)
    b.shine = dict(
        Primary=(0.25, 0.55),
        Secondary=(0.2, 0.65),
        Accent=(0.45, 0.42),
        Hardware=(0.7, 0.45),
        Detail=(0.8, 0.35),
        Gold=(0.15, 0.6),
        Rock=(0.1, 0.8),
    )
    return b
