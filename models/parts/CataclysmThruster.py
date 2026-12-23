"""Cataclysm thruster, "Eruption" (set: Firestorm). A jet turbine that flew apart while it kept burning: the compressor case and
the combustor are still on the mount, the turbine wheel and the flared exhaust nozzle hang loose behind them and turn against
each other, and a twister of pink and yellow fire runs through all of it. The mech is at +y, the fire goes to -y."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#c9215c",
    Secondary="#3d3450",
    Accent="#f2b21c",
    Hardware="#221c26",
    Detail="#c3bccb",
    Copper="#c86a34",
    Gold="#ffc82c",
    Red="#e8356c",
    Ivory="#f2ead8",
)
MESHES = {
    # The two loose rings come first, each one mesh of its own.
    "Accent.HaloA": [("rotor*", None)],
    "Primary.HaloB": [("nozzle*", None)],
    "Primary": [("*", ("Primary", "Red"))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Secondary", "Ivory"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffd8c0"
PLAIN = 9000


def fire(point, _facing):
    """The twister: yellow-white in its heart near the burner, hot pink outside, deep violet where it dies, in coiling bands."""
    r = math.hypot(point.x, point.z)
    a = math.atan2(point.z, point.x)
    band = 0.5 + 0.5 * math.sin(3 * a + point.y * 1.5 + 2.2 * flicker(point, 0.5))
    hot = min(1, max(0, 1.05 - r * 0.27 + (point.y + 2) * 0.035 + 0.55 * (band - 0.55)))
    stops = (
        (0.0, (0.3, 0.0, 0.28)),
        (0.35, (1.0, 0.02, 0.22)),
        (0.65, (1.0, 0.25, 0.08)),
        (0.85, (1.0, 0.72, 0.03)),
        (1.0, (1.0, 0.95, 0.55)),
    )
    for (u, low), (v, high) in zip(stops, stops[1:]):
        if hot <= v:
            return tuple(c + (h - c) * (hot - u) / (v - u) for c, h in zip(low, high))


SHADES = {"Glow": fire}


def around(a, r, y):
    return across(a)[0] * r + yv(y)


def outward(a, r, y):
    e, t = across(a)
    return face(e * r + yv(y), t, yv(1), e)


def build():
    b = Remake("CataclysmThruster", (12, 20, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    d = random.Random(9)

    # the mount
    spun(p, "Hardware", yv(10), yv(9.1), [(0, 3.4), (0.2, 3.8), (0.8, 3.8), (1, 3.4)], 8)
    boltring(p, yv(9.15), (1, 0, 0), (0, 0, -1), 3.3, 8, 0.3, TAU / 16)
    spun(p, "Accent", yv(9.2), yv(8.4), [(0, 2.6), (1, 2.9)], 32)

    # the compressor case: stepped drums with bolted flanges, blue-violet and pink
    spun(p, "Secondary", yv(8.5), yv(5.0), [(0, 3.0), (0.15, 3.35), (1, 3.05)], 32)
    for y, r in ((8.2, 3.55), (6.7, 3.45), (5.2, 3.6)):
        hoop(p, "Detail", y - 0.22, y + 0.22, r - 0.7, r + 0.2, 0.08, 36)
        for i in range(16):
            a = TAU * i / 16
            p.bolt(frame(around(a, r, y - 0.22), across(a)[1], across(a)[0]), 0, 0, 0, 0.17)
    for i in range(6):  # painted cover plates, one torn away
        if i == 4:
            continue
        a = TAU * i / 6 + 0.5
        arc(p, "Primary", along(yv(5.4), yv(8.0)), 3.1, 3.75, -a - 0.38, -a + 0.38, 0, 2.6, 0.14, 6, 0.8)
        for s in (-0.25, 0.25):
            for y in (5.75, 7.65):
                p.rivet(outward(a + s, 3.75, y), 0, 0, 0, 0.16)
    # the plumbing: fuel lines, a manifold ring, a pump and a gauge
    hoop(p, "Gold", 4.55, 4.95, 3.55, 4.05, 0.18, 36)
    for i in range(6):
        a = TAU * i / 6 + 0.1
        e, t = across(a)
        braid(p, [around(a, 3.9, 4.6), around(a, 4.25, 3.6), around(a, 3.8, 2.6), around(a, 3.0, 2.2)], 0.19, "Gold", "Detail")
    for a, r in ((2.2, 4.4), (-0.9, 4.35)):
        spun(p, "Hardware", around(a, r, 7.6), around(a, r, 5.8), [(0, 0.55), (0.1, 0.8), (0.9, 0.8), (1, 0.55)], 14)
        for y in (7.2, 6.3):
            hoop(p, "Gold", y - 0.12, y + 0.12, 0.7, 0.92, 0.04, 14, Matrix.Translation(across(a)[0] * r))
        braid(p, [around(a, r, 7.6), around(a, r + 0.6, 8.3), around(a + 0.4, 4.3, 8.4), around(a + 0.5, 3.0, 8.8)], 0.2, "Red", "Hardware")
    gauge(p, outward(0.3, 3.95, 6.7), 0.85, "Accent", turn=1.6)

    # the combustor: a copper liner full of dilution holes, held by six struts, the fire burns out of it
    liner = [(3.7, 1.9), (3.1, 3.0), (1.4, 3.35), (0.2, 3.1), (0.0, 2.75)]
    tube(p, "Copper", liner + [(y, r - 0.35) for y, r in reversed(liner)], 36)
    for y, r in ((3.05, 3.05), (0.2, 3.2)):
        hoop(p, "Detail", y - 0.18, y + 0.18, r - 0.3, r + 0.3, 0.08, 36)
    for i in range(10):
        a = TAU * i / 10
        for y, r in ((2.25, 3.25), (1.05, 3.35)):
            a2 = a + (0.3 if y < 2 else 0)
            f = outward(a2, r, y)
            spun(p, "Gold", around(a2, r - 0.25, y), around(a2, r + 0.14, y), [(0, 0.45), (0.8, 0.45), (1, 0.34)], 10)
            spun(p, "Hardware", around(a2, r + 0.05, y), around(a2, r + 0.18, y), [(0, 0.26), (1, 0.24)], 10)
    for i in range(6):
        a = TAU * i / 6 + 0.8
        pipe(p, "Hardware", [around(a, 3.0, 5.0), around(a, 3.9, 3.8), around(a, 3.6, 1.4)], 0.26, 8, 3)

    # three torn thrust struts that once held the rings: they end in ragged stubs
    for i in range(3):
        a = TAU * i / 3 + 0.35
        e, t = across(a)
        pts = [around(a, 3.4, 8.0), around(a, 4.5, 5.4), around(a, 4.55, 1.2), around(a + 0.08, 4.9, -0.4)]
        p.horn("Primary", pts, [0.6, 0.55, 0.42, 0.16], 6)
        p.horn("Hardware", [pts[2], around(a - 0.14, 4.2, -0.2), around(a - 0.2, 4.55, -0.7)], [0.22, 0.14, 0.05], 5)
        spun(p, "Gold", around(a, 3.0, 5.4), around(a, 4.95, 5.4), [(0, 0.5), (0.75, 0.42), (0.8, 0.6), (1, 0.55)], 8)

    # the turbine wheel, loose: a gold rim with twisted blades that reach in toward the fire, and a shroud
    q = b.node("rotor")
    hoop(q, "Accent", -3.35, -1.85, 4.35, 4.95, 0.2, 40)
    for y in (-1.85, -3.35):
        hoop(q, "Hardware", y - 0.16, y + 0.16, 4.2, 5.15, 0.07, 40)
    n = 18
    for i in range(n):
        a = TAU * i / n
        q.horn("Detail", [around(a, 4.55, -2.6), around(a + 0.12, 3.6, -2.55), around(a + 0.27, 2.55, -2.4)], [0.55, 0.42, 0.14], 5)
        q.slab("Hardware", outward(a + TAU / n / 2, 4.95, -2.6), box(-0.3, -0.55, 0.3, 0.55, 0.12), 0.22, 0.05)
        q.bolt(outward(a, 4.95, -2.6), 0, 0, 0, 0.24)
    for i in range(3):  # balance weights
        a = TAU * i / 3
        arc(q, "Primary", along(yv(-3.1), yv(-2.1)), 4.85, 5.35, -a - 0.3, -a + 0.3, 0, 1.0, 0.14, 5, 0.6)

    # the exhaust nozzle, loose: twelve flared petals on two rings, the widest thing of the engine
    q = b.node("nozzle")
    hoop(q, "Hardware", -5.95, -5.1, 3.9, 4.7, 0.18, 36)
    hoop(q, "Accent", -6.2, -5.95, 3.95, 4.95, 0.07, 36)
    hoop(q, "Detail", -8.1, -7.65, 4.6, 5.45, 0.1, 36)
    petals = [(-5.4, 4.3), (-6.8, 4.55), (-8.3, 5.05), (-10.0, 5.7)]
    for i in range(12):
        a = TAU * i / 12
        long = 0.0 if i % 2 else 0.55
        ch = "Primary" if i % 2 == 0 else "Secondary"
        rings = []
        for k, (y, r) in enumerate(petals):
            y = y + long if k == 3 else y
            half = 0.245 if k < 3 else 0.15
            rings.append(
                [
                    tuple(around(a - half, r - 0.22, y)),
                    tuple(around(a - half, r + 0.1, y)),
                    tuple(around(a, r + 0.3, y)),
                    tuple(around(a + half, r + 0.1, y)),
                    tuple(around(a + half, r - 0.22, y)),
                ]
            )
        q.loft(ch, FLAT, rings)
        q.horn("Gold" if i % 2 == 0 else "Detail", [around(a, r + 0.34, y) for y, r in petals[:3]], [0.16, 0.2, 0.12], 6)
        q.bolt(outward(a, 4.9, -5.5), 0, 0, 0, 0.24)
        q.rivet(outward(a, 5.45, -7.9), 0, 0, 0, 0.2)
        q.rivet(outward(a, 5.75, -9.2 + long), 0, 0, 0, 0.18)

    # the twister: four ribbons of fire that wind out from the burner and widen, around a white spindle
    heart = b.node("heart")
    spun(heart, "Glow", yv(3.6), yv(-7.6), [(0, 1.6), (0.1, 1.45), (0.35, 0.7), (0.55, 1.0), (0.75, 0.5), (1, 0.06)], 20)
    for k in range(4):
        q = b.node(f"twist{k}")
        pts, widths, ups = [], [], []
        for i in range(21):
            u = i / 20
            a = TAU * k / 4 + u * 5.6
            r = 0.9 + 2.6 * u**1.2
            pts.append(around(a, r, 3.0 - 12.2 * u))
            widths.append((0.5 + 1.05 * math.sin(math.pi * min(1, u * 0.85 + 0.08))) * (1 - 0.6 * u**3))
            ups.append(across(a)[0])
        q.bent("Glow", pts, widths, 0.3, ups, 0.12)
    # the burner's face behind the twister
    spun(p, "Hardware", yv(4.6), yv(3.5), [(0, 2.6), (1, 2.0)], 24)
    for i in range(8):
        a = TAU * i / 8
        spun(p, "Gold", around(a, 1.8, 3.7), around(a, 2.05, 2.9), [(0, 0.42), (0.7, 0.34), (1, 0.22)], 8)

    # loose pieces that the blast left in the air: blades and bits of casing
    bits = b.node("bits", ornament=True)
    for a, r, y in ((0.9, 5.3, 0.6), (2.6, 5.4, -4.4), (4.3, 5.2, -0.4), (5.6, 5.5, -4.2), (3.5, 5.0, 1.7)):
        at = around(a, r, y)
        e, t = across(a)
        way = (yv(d.uniform(-1, 1)) + t * d.uniform(-1, 1)).normalized()
        bits.horn("Detail", [at - way * 0.75, at + e * 0.15, at + way * 0.75], [0.3, 0.26, 0.05], 5)
        bits.boulder("Primary", at + t * 0.8 - yv(0.5), (0.35, 0.22, 0.3))

    b.shine = dict(
        Primary=(0.45, 0.38),
        Secondary=(0.6, 0.42),
        Accent=(0.85, 0.32),
        Hardware=(0.7, 0.45),
        Detail=(0.9, 0.26),
        Copper=(0.9, 0.32),
        Gold=(0.85, 0.3),
        Red=(0.35, 0.4),
    )
    chips(p, 30, 5, "Primary", 0.6)
    return b
