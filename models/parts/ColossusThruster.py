"""Colossus thruster, "Volcano Vent" (set: Volcano). A volcano laid on its side and clamped in iron: a slim throat of basalt
columns, and behind it one wide crater cone of upright black hexagons with a ragged rock lip and a lava lake in the bowl. The
lake pushes the mech. The mech is at +y, the eruption goes to -y."""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(
    Primary="#4b4757",
    Secondary="#7a5446",
    Accent="#cc3320",
    Hardware="#1f1b1d",
    Detail="#a9a39b",
    Gold="#d9b21f",
    Rock="#35303a",
)
MESHES = {
    # The crust comes first, or its rock would join the columns.
    "Secondary.Slide": [("crust", None)],
    "Primary": [("*", ("Primary", "Rock"))],
    "Secondary": [("*", ("Secondary",))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffb060"
PLAIN = 9000


def molten(point, _facing):
    """Lava is not one orange: hot yellow where it wells up, a dark red skin where it has cooled."""
    hot = min(1, max(0, 0.55 + 1.6 * noise.noise(point * 0.9)))
    return (0.35 + 0.65 * hot, 0.06 + 0.9 * hot**2, 0.6 * hot**4)


SHADES = {"Glow": molten}

# The three lava rivers: the angle each one runs at. The columns leave room for them.
RIVERS = (0.95, 3.35, 5.25)
LAKE_Y = -6.6
# The radius of the rock under the columns, from the foot (y = 7.4) to the lip. The crater cone is the wide end.
CONE = [(7.4, 2.7), (4.0, 2.75), (0.0, 2.6), (-2.8, 2.6), (-5.5, 3.6), (-8.4, 4.35)]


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
    spun(p, "Hardware", yv(10), yv(9.0), [(0, 3.3), (0.15, 3.7), (0.85, 3.7), (1, 3.4)], 8)
    boltring(p, yv(9.98), X, Z, 3.0, 8, 0.3, 0.39)
    hoop(p, "Accent", 9.72, 10.0, 1.4, 2.2, 0.08, 12)
    for i in range(6):
        e, t = across(TAU * i / 6 + 0.26)
        p.slab("Detail", frame(e * 0.45 + yv(9.95) + t * 0.2, e, -t), box(0, 0, 1.0, 0.38, 0.1), 0.05, 0.02)
    spun(p, "Gold", yv(10), yv(9.8), [(0, 0.6), (1, 0.6)], 6)
    spun(p, "Accent", yv(9.2), yv(8.2), [(0, 2.8), (0.3, 3.05), (0.75, 3.0), (1, 2.6)], 32)
    spun(p, "Hardware", yv(8.4), yv(7.0), [(0, 2.4), (1, 3.0)], 28)

    # the mountain's rock under the columns, a dark core that opens into the bowl of the crater
    tube(p, "Rock", [(7.4, 1.5), *CONE, (-8.6, 4.1), (-8.6, 3.9), (-7.2, 3.3), (LAKE_Y, 2.95), (LAKE_Y, 0.1)], 40)

    # the slim throat: two steps of basalt columns, with the lava in the cracks between them
    def step(n, phase, y0, r0, y1, r1, w, jag, ch, room):
        for i in range(n):
            a = TAU * i / n + phase + d.uniform(-0.03, 0.03)
            if min(apart(a, r) for r in RIVERS) < room:
                continue
            column(
                p,
                ch if i % 4 else "Rock",
                d,
                a,
                y0 + d.uniform(-0.3, 0.3),
                r0,
                y1 + d.uniform(-jag, jag),
                r1 + d.uniform(-0.1, 0.1),
                w * d.uniform(0.9, 1.08),
                "Primary",
            )

    step(13, 0.05, 7.6, 3.05, 2.2, 3.1, 0.72, 0.7, "Primary", 0.28)
    step(13, 0.28, 3.4, 2.95, -3.2, 2.85, 0.7, 0.8, "Primary", 0.28)

    # the crater cone: thick upright hexagons that open out, two rows deep, each broken off at its own height
    def cone(n, phase, y0, r0, y1, r1, w, jag, room, cap):
        for i in range(n):
            a = TAU * i / n + phase
            near = min(apart(a, r) for r in RIVERS) < room
            end = y1 + d.uniform(-jag, jag) + (1.0 if near else 0)
            if near and r1 > 4.7:  # a cleft in the outer row, where a river of lava runs
                continue
            column(
                p,
                "Rock" if i % 3 == 1 else "Primary",
                d,
                a,
                y0 + d.uniform(-0.25, 0.25),
                r0,
                end,
                r1 + d.uniform(-0.1, 0.1),
                w * d.uniform(0.94, 1.06),
                cap,
            )

    cone(19, 0.0, -2.4, 3.05, -8.8, 5.05, 0.9, 0.55, 0.2, "Secondary")
    cone(19, TAU / 38, -3.8, 2.9, -9.5, 4.45, 0.76, 0.5, 0.2, "Rock")
    hoop(p, "Hardware", -3.2, -2.5, 3.0, 3.95, 0.14, 19)
    boltring(p, yv(-2.5), X, Z, 3.6, 12, 0.22, 0.13)

    # the ragged lip of broken rock round the bowl, crusted with sulfur
    n = 30
    for i in range(n):
        a = TAU * i / n + d.uniform(-0.05, 0.05)
        notch = min(apart(a, r) for r in RIVERS) < 0.22
        y = -9.3 + (0.8 if notch else d.uniform(-0.3, 0.35))
        p.boulder("Rock", around(a, 4.25 + d.uniform(-0.15, 0.2), y), (d.uniform(0.45, 0.7), d.uniform(0.35, 0.75), d.uniform(0.45, 0.7)))
        if not notch and i % 3 == 0:
            for _ in range(3):
                p.boulder(
                    "Gold",
                    around(a + d.uniform(-0.09, 0.09), 4.2 + d.uniform(-0.45, 0.4), y - 0.45),
                    (d.uniform(0.17, 0.3), 0.15, d.uniform(0.15, 0.28)),
                )
    vents = []
    for a, y, r in ((2.15, -5.0, 4.6), (4.3, -0.6, 3.6), (0.15, 3.0, 3.75)):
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
    for y, r, w in ((4.6, 3.75, 1.4), (-0.9, 3.55, 1.3)):
        hoop(p, "Accent", y - w / 2, y + w / 2, r - 0.45, r + 0.3, 0.16, 12)
        for edge in (y - w / 2, y + w / 2):
            hoop(p, "Hardware", edge - 0.14, edge + 0.14, r - 0.45, r + 0.45, 0.07, 12)
        hoop(p, "Hardware", y - 0.12, y + 0.12, r, r + 0.42, 0.05, 12)
        for i in range(12):
            a = TAU * (i + 0.5) / 12
            e, t = across(a)
            flat_ = (r + 0.3) * math.cos(math.pi / 12)
            if i % 4 != 1:
                for s in (-0.45, 0.45):
                    p.bolt(face(e * flat_ + t * s + yv(y - w * 0.27), t, yv(1), e), 0, 0, 0, 0.17)
                    p.bolt(face(e * flat_ + t * s + yv(y + w * 0.27), t, yv(1), e), 0, 0, 0, 0.17)
            else:  # the two ears of a joint, pulled together by a fat bolt
                for s in (-0.4, 0.4):
                    p.slab(
                        "Accent",
                        face(e * (flat_ - 0.1) + t * s + yv(y), yv(1), e, t),
                        [(-w * 0.45, 0), (w * 0.45, 0), (w * 0.28, 0.6), (-w * 0.28, 0.6)],
                        0.28,
                        0.05,
                    )
                pin = e * (flat_ + 0.26) + yv(y)
                spun(
                    p,
                    "Detail",
                    pin - t * 0.85,
                    pin + t * 0.85,
                    [(0, 0.22), (0.12, 0.32), (0.2, 0.17), (0.8, 0.17), (0.88, 0.32), (1, 0.22)],
                    6,
                )
    for i in range(4):
        a = TAU * i / 4 + 2.05
        e, t = across(a)
        way = [around(a, 3.45, 8.7), around(a, 4.2, 4.6), around(a, 4.0, -0.9), around(a, 3.6, -3.0)]
        for k, (u, v) in enumerate(zip(way, way[1:])):
            spun(p, "Hardware", u, v, [(0, 0.2), (1, 0.2)], 8)
            if k < 2:
                m, way_ = u.lerp(v, 0.5), (v - u).normalized()
                spun(
                    p,
                    "Gold",
                    m - way_ * 0.65,
                    m + way_ * 0.65,
                    [(0, 0.26), (0.12, 0.38), (0.3, 0.28), (0.7, 0.28), (0.88, 0.38), (1, 0.26)],
                    6,
                )
        for q_ in way:
            p.ball("Detail", q_, 0.32, 10)

    # inside the crater: the glowing wall of the bowl and the lake, with plates of cooled crust that float on it
    wall = b.node("throat")
    tube(wall, "Glow", [(LAKE_Y - 0.1, 2.9), (LAKE_Y - 0.1, 3.02), (-8.5, 3.9), (-8.5, 3.78)], 44)
    lake = b.node("lake")
    spun(lake, "Glow", yv(LAKE_Y - 0.08), yv(LAKE_Y - 0.25), [(0, 3.05), (1, 2.9)], 40)
    crust = b.node("crust")
    for a, r, size in ((0.4, 2.0, 0.75), (1.9, 1.1, 0.55), (2.9, 2.2, 0.6), (4.1, 1.8, 0.85), (5.5, 2.1, 0.6)):
        c = around(a, r, LAKE_Y - 0.34)
        pts = [
            (math.cos(TAU * i / 6 + a) * size * d.uniform(0.7, 1.15), math.sin(TAU * i / 6 + a) * size * d.uniform(0.7, 1.15))
            for i in range(6)
        ]
        crust.slab("Rock", face(c, X, Z, (0, -1, 0)), pts, 0.28, 0.1)

    # lava under the columns: it shows in every crack
    shell_ = b.node("seams")
    tube(shell_, "Glow", [(y, r + 0.12) for y, r in CONE] + [(y, r) for y, r in reversed(CONE)], 40)

    # and three rivers that spill over the lip and run down the cone and the throat, between banks of clinker
    for k, a0 in enumerate(RIVERS):
        flow = b.node(f"river{k}")
        path = [
            (-6.8, 3.1, 0.0),
            (-8.6, 3.85, 0.0),
            (-9.5, 4.45, 0.01),
            (-9.0, 5.1, 0.03),
            (-7.0, 4.6, -0.04),
            (-5.0, 4.0, 0.03),
            (-3.0, 3.85, -0.05),
            (0.6, 3.5, 0.08),
            (3.0, 3.55, -0.05),
            (6.4, 3.5, 0.05),
        ]
        pts = [around(a0 + s, r, y) for y, r, s in path]
        widths = [0.6, 0.8, 0.8, 0.95, 0.55, 0.85, 0.55, 0.95, 1.25, 0.6]
        flow.bent("Glow", pts, widths, 0.32, [across(a0 + s)[1] for _, _, s in path], 0.14)
        for y, r, s in path[3:]:
            for side in (-1, 1):
                e, t = across(a0 + s)
                p.boulder(
                    "Rock",
                    e * (r + 0.02) + t * side * 0.66 + yv(y + d.uniform(-0.5, 0.5)),
                    (d.uniform(0.25, 0.45), d.uniform(0.35, 0.75), d.uniform(0.25, 0.42)),
                )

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
