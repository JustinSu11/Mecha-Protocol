"""Salvage hover pad, "Shop Fan". A barn fan pulled out of a wall and laid on its face: a square yellow tin housing with a round
throat, five red blades behind a wire cage with cloth ribbons on it, a belt drive from an old washing machine's motor, and a work
lamp clamped to one corner. The air goes down."""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
PAINTS = dict(
    Primary="#e7a41d",
    Secondary="#dc3526",
    Accent="#1f8f8a",
    Hardware="#2a2526",
    Detail="#b6bcbd",
    Copper="#d5793a",
    Red="#c3221c",
    Gold="#f2c32c",
    Ivory="#ece3cc",
    Foam="#a8703d",
)
MESHES = {
    "Secondary.Fan": [("fan", ("Secondary", "Accent", "Ivory"))],
    "Detail.Fan": [("fan", ("Detail", "Hardware"))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Red", "Copper", "Gold", "Ivory", "Foam", "Secondary"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffc98a"
PLAIN = 9000

HALF = 8.1  # half of the housing's side
MOTOR = Vector((-4.9, -4.3, 0))


def pol(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def squircle(a, half, power=7):
    """A square with round corners, as seen from the middle at an angle."""
    c, s = math.cos(a), math.sin(a)
    r = half / (abs(c) ** power + abs(s) ** power) ** (1 / power)
    return c * r, s * r


def build():
    b = Remake("SalvageHoverPad", (20, 20, 8), PAINTS, MESHES)
    b.round = (0, 1)
    p = b.main
    d = random.Random(2)
    zz = Vector(Z)
    zup = lambda at: frame(at, X, Y)

    # the housing: square outside, a round flared throat inside
    n = 72
    rings = []
    for kind, size, z in (
        ("in", 7.55, -2.55),
        ("out", HALF - 0.25, -2.6),
        ("out", HALF, -2.3),
        ("out", HALF, 0.15),
        ("out", HALF - 0.25, 0.45),
        ("in", 7.6, 0.5),
        ("in", 7.05, -0.2),
        ("in", 7.05, -1.8),
    ):
        ring_ = []
        for i in range(n):
            a = TAU * i / n
            x, y = squircle(a, size) if kind == "out" else (math.cos(a) * size, math.sin(a) * size)
            ring_.append((x, y, z))
        rings.append(ring_)
    p.loft("Primary", FLAT, rings + rings[:1], False)
    # rolled lips of bare tin round the throat, with rivets
    for z, r in ((0.55, 7.65), (-2.62, 7.65)):
        pipe(p, "Detail", [pol(TAU * i / 60, r, z) for i in range(61)], 0.17, 8, 1)
        for i in range(30):
            p.rivet(zup(pol(TAU * i / 30 + 0.05, r + 0.42, z - 0.04 if z > 0 else z + 0.06)), 0, 0, 0, 0.13)
    # each side: angle iron along both edges, a rib, bolts, and something that was fixed there once
    for k in range(4):
        a = TAU * k / 4
        out, t = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)
        f = face(out * (HALF - 0.04) + zz * -1.05, t, zz, out)
        for y in (-1.3, 1.3):
            p.slab("Hardware", f @ Matrix.Translation((0, y, 0)), box(-5.9, -0.22, 5.9, 0.22, 0.1), 0.26, 0.05)
            for x in (-5.3, -2.7, 0, 2.7, 5.3):
                p.bolt(f, x, y, 0.26, 0.17)
        for x in (-4.0, 4.0):
            p.slab("Primary", f @ Matrix.Translation((x, 0, 0)), box(-0.28, -1.05, 0.28, 1.05, 0.12), 0.2, 0.05)
    side = lambda k, x: face(
        pol(TAU * k / 4, HALF - 0.04, -1.05) + pol(TAU * k / 4 + math.pi / 2, x, 0),
        pol(TAU * k / 4 + math.pi / 2, 1, 0),
        zz,
        pol(TAU * k / 4, 1, 0),
    )
    label(p, side(3, -1.6), 3.4, 1.7, "Ivory", 4, 3)
    stripes(p, side(3, 2.3), 2.8, 1.0, 5)
    p.vent(side(0, 0.2), 4.4, 1.9, 5)
    p.patch("Detail", side(1, -1.8), 0, 0, 3.0, 1.9, 0.08)
    p.patch("Secondary", side(1, 2.1), 0, 0, 2.2, 1.7, -0.14, True)
    label(p, side(2, 1.4), 2.6, 1.6, "Red", 3, 8)
    gauge(p, side(2, -2.0), 0.95, "Accent")
    # corner castings with a ring of bolts and a rubber foot
    for k in range(4):
        a = TAU * k / 4 + math.pi / 4
        c = pol(a, 9.25, 0)
        f = frame(pol(a, 8.95, 0.42), pol(a + math.pi / 2, 1, 0), -pol(a, 1, 0))
        p.slab("Accent", f, box(-1.3, -0.95, 1.3, 0.95, 0.5), 0.3, 0.08)
        for x in (-0.7, 0.7):
            p.bolt(f, x, 0.1, 0.3, 0.22)
        spun(
            p,
            "Hardware",
            pol(a, 9.0, -2.45),
            pol(a, 9.0, 0.35),
            [(0, 0.55), (0.1, 0.72), (0.2, 0.45), (0.85, 0.45), (0.9, 0.66), (1, 0.6)],
            12,
        )

    # the wire cage under the throat
    for r, z in ((2.3, -3.6), (4.7, -3.45), (6.9, -3.1)):
        pipe(p, "Detail", [pol(TAU * i / 48, r, z) for i in range(49)], 0.1, 6, 1)
    for i in range(8):
        a = TAU * i / 8 + 0.13
        pipe(p, "Detail", [pol(a, 0.5, -3.65), pol(a, 3.4, -3.55), pol(a, 5.2, -3.4), pol(a, 6.9, -3.1), pol(a, 7.75, -2.55)], 0.08, 6, 3)
    spun(p, "Accent", (0, 0, -3.45), (0, 0, -3.85), [(0, 0.95), (0.5, 1.05), (1, 0.6)], 20)
    boltring(p, Vector((0, 0, -3.86)), X, -Vector(Y), 0.36, 3, 0.14)
    for i in range(4):
        a = TAU * i / 4 + 0.13
        p.slab(
            "Hardware", frame(pol(a, 7.75, -2.75), pol(a + math.pi / 2, 1, 0), -pol(a, 1, 0)), box(-0.5, -0.35, 0.5, 0.35, 0.15), 0.3, 0.06
        )

    # cloth ribbons knotted to the outer wire, blown out and down by the draft
    for i, ch in enumerate(("Red", "Ivory", "Gold", "Accent", "Red", "Gold", "Ivory", "Accent")):
        a = TAU * i / 8 + 0.36
        out, t = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)
        way, wide, turn = [], [], []
        for j in range(13):
            u = j / 12
            r, z = 6.95 + 3.25 * u, -3.15 - 0.3 * u + 0.22 * math.sin(u * 9 + i * 2) * u
            way.append(pol(a, r, z) + t * (0.55 * math.sin(u * 7 + i) * u) * (1 if i % 2 else -1))
            lean = 1.0 + 0.55 * math.sin(u * 8 + i)
            turn.append(t * math.cos(lean) + zz * math.sin(lean))
            wide.append(0.75 - 0.25 * u)
        p.bent(ch, way, wide, 0.08, turn, 0.02)
        spun(p, ch, pol(a, 6.9, -3.35), pol(a, 6.9, -2.85), [(0, 0.2), (0.3, 0.36), (0.7, 0.36), (1, 0.2)], 8)

    # across the top: two barn planks that carry the fan's bearing
    for y in (-1.45, 1.45):
        p.slab("Foam", zup(Vector((0, y, 0.45))), box(-7.9, -0.55, 7.9, 0.55, 0.12), 0.6, 0.1)
        for x in (-7.2, -6.3, 6.3, 7.2):
            p.bolt(zup(Vector((x, y, 1.05))), 0, 0, 0, 0.2)
        for k in range(5):  # grain
            x = d.uniform(-5.8, 3.5)
            p.slab("Hardware", zup(Vector((x, y + d.uniform(-0.35, 0.35), 1.04))), box(0, -0.035, d.uniform(1.2, 2.6), 0.035), 0.03, 0.008)
    p.slab("Hardware", zup(Vector((0, 0, 1.0))), box(-1.7, -2.1, 1.7, 2.1, 0.4), 0.45, 0.12)
    spun(p, "Accent", (0, 0, 1.4), (0, 0, 2.05), [(0, 1.35), (0.5, 1.35), (0.7, 1.05), (1, 0.85)], 24)
    boltring(p, Vector((0, 0, 1.46)), X, Y, 1.55, 6, 0.2)

    # the washing machine motor on its slotted sling plate
    m = MOTOR
    p.slab("Detail", zup(m + zz * 0.5), box(-2.3, -2.3, 2.3, 2.3, 0.6), 0.3, 0.08)
    for x in (-1.6, 1.6):
        p.slab("Hardware", zup(m + Vector((x, 0, 0.78))), box(-0.22, -1.7, 0.22, 1.7, 0.2), 0.05, 0.02)
        p.bolt(zup(m + Vector((x, -0.9, 0.8))), 0, 0, 0, 0.24)
    p.slab("Foam", zup(m + zz * 0.0), box(-2.0, -1.2, 2.0, 1.2, 0.3), 0.5, 0.1)
    mz = lambda z: m + zz * z
    spun(p, "Copper", mz(0.75), mz(1.2), [(0, 1.35), (0.3, 1.62), (0.75, 1.62), (1, 1.4)], 28)
    spun(p, "Hardware", mz(1.2), mz(2.15), [(0, 1.75), (0.08, 1.85), (0.92, 1.85), (1, 1.75)], 28)
    for i in range(18):  # the slots of the iron stack
        a = TAU * i / 18
        p.slab(
            "Detail",
            face(m + pol(a, 1.8, 1.68), pol(a + math.pi / 2, 1, 0), zz, pol(a, 1, 0)),
            box(-0.14, -0.42, 0.14, 0.42, 0.05),
            0.14,
            0.03,
        )
    spun(p, "Accent", mz(2.15), mz(2.65), [(0, 1.75), (0.5, 1.6), (1, 0.9)], 28)
    boltring(p, mz(2.45), X, Y, 1.25, 4, 0.18, 0.78)
    spun(p, "Detail", mz(2.6), mz(3.05), [(0, 0.3), (1, 0.3)], 10)
    cap = m + Vector((2.35, -0.55, 0))
    spun(p, "Ivory", cap + zz * 0.7, cap + zz * 2.3, [(0, 0.5), (0.08, 0.66), (0.85, 0.66), (0.9, 0.55), (1, 0.5)], 14)
    for s in (-0.25, 0.25):
        pipe(
            p,
            "Red" if s < 0 else "Accent",
            [
                cap + Vector((s, 0, 2.3)),
                cap + Vector((s * 2, -0.6, 2.9)),
                mz(2.7) + Vector((0.8 + s, -1.0, 0)),
                mz(2.3) + Vector((0.2 + s, -1.3, 0)),
            ],
            0.12,
            6,
            4,
        )

    # the belt, from the motor's little pulley to the big one on the fan's shaft
    big, small = Vector((0, 0, 0)), Vector((m.x, m.y, 0))
    way = (big - small).normalized()
    across_ = Vector((-way.y, way.x, 0))
    R, r, z = 3.05, 0.95, 2.85
    base = math.atan2(way.y, way.x)
    lean = math.asin((R - r) / (big - small).length)
    loop_ = [big + pol(base - math.pi / 2 - lean + (math.pi + 2 * lean) * i / 24, R, z) for i in range(25)]
    loop_ += [small + pol(base + math.pi / 2 + lean + (math.pi - 2 * lean) * i / 12, r, z) for i in range(13)]
    p.loop("Hardware", loop_, 0.21, 8)
    spun(p, "Detail", mz(2.6), mz(3.1), [(0, 0.95), (0.15, 0.95), (0.3, 0.72), (0.7, 0.72), (0.85, 0.95), (1, 0.95)], 20)
    p.bolt(zup(mz(3.1)), 0, 0, 0, 0.3)
    # the oil can that stays on board
    c = Vector((5.4, -4.6, 0.45))
    spun(p, "Red", c, c + zz * 1.6, [(0, 0.85), (0.1, 1.0), (0.7, 1.0), (0.9, 0.35), (1, 0.28)], 18)
    pipe(p, "Gold", [c + zz * 1.55, c + Vector((0, 0.1, 2.3)), c + Vector((-0.7, 0.8, 2.7)), c + Vector((-1.3, 1.5, 2.6))], 0.11, 6, 4)
    p.slab("Hardware", zup(c - zz * 0.05), box(-1.3, -1.3, 1.3, 1.3, 0.4), 0.2, 0.06)

    # the mount: four bent angle irons from the sides up to a bolted plate above the belt
    for k in range(4):
        a = TAU * k / 4 + (0.55 if k % 2 == 0 else -0.55) + math.pi / 4 * 0
        a = TAU * k / 4 + math.pi / 4 + (0.0)
        way_ = [pol(a, 8.5, 0.45), pol(a, 6.9, 2.6), pol(a, 3.9, 3.55), pol(a, 2.3, 3.55)]
        p.bent("Hardware", way_, [0.95] * 4, 0.3, pol(a + math.pi / 2, 1, 0), 0.08)
        p.bolt(zup(pol(a, 2.75, 3.6)), 0, 0, 0, 0.24)
        p.bolt(frame(pol(a, 7.7, 1.66), pol(a + math.pi / 2, 1, 0), (-pol(a, 1.6, 0) + zz * 1.2).normalized()), 0, 0, 0.1, 0.24)
    p.slab("Accent", zup(Vector((0, 0, 3.2))), box(-2.4, -2.4, 2.4, 2.4, 0.9), 0.55, 0.16)
    boltring(p, Vector((0, 0, 3.74)), X, Y, 1.75, 8, 0.22)

    # the work lamp, clamped to a corner: a dented reflector on a gooseneck, a cage, and its cord
    a = math.pi / 4 * 7
    foot = pol(a, 9.1, 0.6)
    head = pol(a + 0.02, 10.2, -0.6)
    aim = (pol(a, 0.28, 0) - zz).normalized()
    spun(p, "Hardware", foot, foot + zz * 0.9, [(0, 0.6), (0.6, 0.6), (1, 0.4)], 10)
    pipe(p, "Detail", [foot + zz * 0.7, pol(a, 9.6, 2.0), pol(a, 10.4, 1.6), head - aim * 0.9], 0.24, 8, 6)
    spun(
        p,
        "Secondary",
        head - aim * 1.0,
        head + aim * 1.0,
        [(0, 0.5), (0.2, 0.62), (0.3, 0.55), (0.75, 1.25), (1, 1.5), (0.96, 1.36), (0.72, 1.1), (0.4, 0.45), (0, 0.42)],
        24,
    )
    bulb = b.node("bulb")
    bulb.ball("Glow", head + aim * 0.55, 0.52, 14)
    ring_ = [
        head + aim * 1.75 + along(head, head + aim).to_3x3() @ Vector((math.cos(TAU * i / 20), math.sin(TAU * i / 20), 0))
        for i in range(21)
    ]
    pipe(p, "Detail", ring_, 0.07, 5, 1)
    f = along(head + aim * 1.0, head + aim * 2.0)
    for i in range(4):
        u = TAU * i / 4 + math.pi / 4
        pipe(
            p,
            "Detail",
            [
                f @ Vector((math.cos(u) * 1.4, math.sin(u) * 1.4, 0)),
                f @ Vector((math.cos(u) * 1.0, math.sin(u) * 1.0, 0.75)),
                f @ Vector((0, 0, 1.0)),
            ],
            0.07,
            5,
            3,
        )
    pipe(
        p,
        "Hardware",
        [
            head - aim * 0.9,
            pol(a - 0.12, 9.7, 1.4),
            pol(a - 0.35, 8.6, 1.3),
            pol(a - 0.6, 7.6, 0.9),
            mz(1.0) * 0.4 + pol(a - 0.9, 5.0, 0.9),
            MOTOR + Vector((1.6, -1.2, 1.0)),
        ],
        0.13,
        6,
        5,
    )

    # the fan: a shaft, a hub with a spinner, six bent blades riveted to their irons, and the big spoked pulley on top
    q = b.node("fan")
    spun(q, "Detail", (0, 0, -1.6), (0, 0, 3.15), [(0, 0.45), (1, 0.45)], 12)
    spun(q, "Accent", (0, 0, -0.2), (0, 0, -2.3), [(0, 1.0), (0.12, 1.55), (0.5, 1.55), (0.75, 1.2), (1, 0.35)], 24)
    boltring(q, Vector((0, 0, -0.18)), X, Y, 1.05, 5, 0.18)
    # an even number, so that the middle of the mesh is on the shaft and the game spins it without a wobble
    for k in range(6):
        a = TAU * k / 6
        pts, wides, ws = [], [], []
        for i, (rr, w, pitch, sweep) in enumerate(
            (
                (2.0, 1.7, 0.6, 0.0),
                (3.2, 2.5, 0.52, 0.03),
                (4.5, 3.2, 0.45, 0.07),
                (5.7, 3.5, 0.4, 0.12),
                (6.55, 3.0, 0.36, 0.17),
                (6.8, 2.0, 0.34, 0.2),
            )
        ):
            aa = a + sweep
            pts.append(pol(aa, rr, -1.1))
            t = pol(aa + math.pi / 2, 1, 0)
            wides.append(t * math.cos(pitch) + zz * math.sin(pitch))
            ws.append(w)
        q.bent("Secondary", pts, ws, 0.2, wides, 0.08)
        edge = [c_ + w * (ws[i] * 0.5) for i, (c_, w) in enumerate(zip(pts, wides))]
        pipe(q, "Ivory", edge[1:], 0.12, 6, 3)
        # the iron that holds the blade, on both faces
        iron = [pol(a, 1.2, -1.1), pol(a, 2.6, -1.1), pol(a + 0.05, 4.4, -1.1)]
        for s in (-1, 1):
            nrm = pol(a + math.pi / 2, -math.sin(0.55), 0) + zz * math.cos(0.55)
            q.bent("Detail", [v + nrm * 0.19 * s for v in iron], [0.95, 0.85, 0.45], 0.13, wides[1], 0.05)
            for v in (iron[1], iron[2]):
                q.rivet(frame(v + nrm * 0.27 * s, pol(a, 1, 0), pol(a, 1, 0).cross(-nrm * s)), 0, 0, 0, 0.18)
    q.turned(
        "Hardware",
        (0, 0, 0),
        (0, 0, 1),
        [(2.55, 2.75), (2.55, 3.3), (2.7, 3.3), (2.82, 2.98), (2.92, 2.98), (3.04, 3.3), (3.18, 3.3), (3.18, 2.75), (2.55, 2.75)],
        44,
    )
    spun(q, "Detail", (0, 0, 2.5), (0, 0, 3.25), [(0, 0.85), (0.8, 0.85), (1, 0.65)], 16)
    for i in range(5):
        a = TAU * i / 5 + 0.3
        q.bent(
            "Detail",
            [pol(a, 0.6, 2.88), pol(a + 0.2, 1.7, 2.88), pol(a + 0.14, 2.85, 2.88)],
            [0.5, 0.34, 0.55],
            0.24,
            pol(a + math.pi / 2, 1, 0),
            0.07,
        )

    b.spots["lamp"] = list(head + aim * 1.0)
    b.spots["aim"] = list(aim)
    b.spots["pulleys"] = [R, r, z, m.x, m.y]
    b.shine = dict(
        Primary=(0.3, 0.5),
        Secondary=(0.25, 0.42),
        Accent=(0.35, 0.45),
        Hardware=(0.5, 0.5),
        Detail=(0.85, 0.36),
        Copper=(0.95, 0.28),
        Red=(0.3, 0.4),
        Gold=(0.5, 0.4),
        Ivory=(0, 0.55),
        Foam=(0, 0.85),
    )
    chips(p, 90, 5, "Primary", 1.0)
    return b
