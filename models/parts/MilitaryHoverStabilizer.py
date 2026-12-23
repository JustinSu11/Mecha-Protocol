"""Military hover stabilizer, "Gyroscope". The master gyro of a ship's compass: a brass rimmed rotor spins inside a level ring with its
two mercury pots, which rocks on the trunnions of a big scale ring, and that one rides on a fork over a shock mounted pedestal"""

from kit.remake import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(
    Primary="#5f7328",
    Secondary="#3f4a1c",
    Accent="#dca23c",
    Hardware="#1b1c19",
    Detail="#c9ced0",
    Red="#cc3020",
    Gold="#f3b81f",
    Ivory="#ece6cf",
    Copper="#d0743a",
)
MESHES = {
    "Detail.HaloA": [("rotor*", None)],
    "Accent.HaloB": [("inner*", None)],
    "Primary": [("*", ("Primary", "Secondary", "Accent", "Gold", "Copper"))],
    "Hardware": [("*", ("Hardware",))],
    "Detail": [("*", ("Detail", "Ivory", "Red"))],
    # the lamp rocks with the rotor, so it is a mesh of its own, and the marks on the big ring are painted
    "Glow.HaloA": [("*", ("Glow",))],
}
GLOW = "#7dffa8"
PLAIN = 9000
# The middle of the gyro: all three axes cross here.
MID = Vector((0, 0, -0.1))


def lum(point, _facing):
    """The lamp inside the rotor: pale at the hub, deep green at the rim."""
    r = min(1, math.hypot(point.x, point.z - MID.z) / 2.6)
    if r > 0.999:
        return (0.8, 1, 0.85)
    return (0.75 - 0.6 * r, 1 - 0.25 * r, 0.75 - 0.5 * r)


SHADES = {"Glow": lum}


def bar(q, ch, a, b, w, h=None, cut=0.1):
    h = h or w
    q.slab(ch, along(a, b), box(-w / 2, -h / 2, w / 2, h / 2, cut), (Vector(b) - Vector(a)).length, min(0.08, w / 4))


def V3(a, r, y=0.0):
    """A point at angle a in the upright plane, counted around the middle."""
    return MID + Vector((math.cos(a) * r, y, math.sin(a) * r))


def build():
    b = Remake("MilitaryHoverStabilizer", (12, 12, 12), PAINTS, MESHES)
    b.round = (0, 2)
    p = b.main
    trim = b.node("trim", ornament=True)
    move = Matrix.Translation(MID)
    # the pedestal: an olive drum on a black plate with four rubber shock mounts
    p.slab("Hardware", frame((0, 0, -6), X, Y), box(-4.6, -4.6, 4.6, 4.6, 1.5), 0.5, 0.14)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * 3.5, sy * 3.5
            spun(p, "Hardware", (x, y, -5.55), (x, y, -4.75), [(0, 0.95), (0.25, 0.7), (0.5, 0.95), (0.75, 0.7), (1, 0.95)], 16)
            spun(p, "Detail", (x, y, -4.75), (x, y, -4.5), ring(0, 0.75, 0.25, 0.08), 16)
            p.bolt(frame((x, y, -4.52), X, Y), 0, 0, 0, 0.3)
    p.slab("Secondary", frame((0, 0, -5.5), X, Y), box(-3.6, -2.9, 3.6, 2.9, 0.9), 0.65, 0.15)
    spun(p, "Primary", (0, 0, -4.9), (0, 0, -3.55), [(0, 3.1), (0.12, 3.35), (0.25, 3.1), (0.7, 2.75), (0.85, 2.95), (1, 2.6)], 40)
    spun(p, "Gold", (0, 0, -3.62), (0, 0, -3.3), ring(1.4, 2.75, 0.32, 0.1), 40)
    for i in range(12):
        a = TAU * i / 12
        e = Vector((math.cos(a), math.sin(a), 0))
        trim.bolt(face(e * 3.0 + Vector((0, 0, -4.0)), Vector((-e.y, e.x, 0)), Z, e), 0, 0, 0, 0.19)
    f = face((0, -3.0, -4.32), X, Z, yv(-1))
    p.slab("Ivory", f, box(-1.15, -0.45, 1.15, 0.45, 0.12), 0.22, 0.05)
    for i in range(3):
        p.slab("Hardware", f @ Matrix.Translation((-0.8 + i * 0.12, 0.2 - i * 0.22, 0.2)), box(0, -0.04, 1.2 - i * 0.2, 0.04), 0.05, 0.01)
    stripes(trim, face((0, -2.93, -5.18), X, Z, yv(-1)), 3.2, 0.42, 7)
    # the fork: two cast arms that rise from the pedestal to the trunnions of the big ring
    for s in (-1, 1):
        pts = [(s * 2.2, -4.0), (s * 3.7, -3.85), (s * 4.75, -2.7), (s * 5.0, -1.1), (s * 5.0, MID.z + 0.2)]
        p.bent("Primary", [(x, 0, z) for x, z in pts], [2.7, 2.4, 2.1, 1.9, 1.8], 0.85, Y, 0.2)
        p.bent("Secondary", [(x + s * 0.45, 0, z) for x, z in pts[1:]], [0.8, 0.7, 0.65, 0.6], 0.3, Y, 0.08)
        for x, z in ((s * 4.1, -3.35), (s * 4.95, -1.6)):
            trim.bolt(face((x + s * 0.55, 0, z), Y, Z, (s, 0, 0)), 0.55, 0, 0, 0.2)
            trim.bolt(face((x + s * 0.55, 0, z), Y, Z, (s, 0, 0)), -0.55, 0, 0, 0.2)
        # the bearing cap on each trunnion, with its own little luminous dial
        e = Vector((s, 0, 0))
        spun(p, "Primary", MID + e * 4.3, MID + e * 5.4, [(0, 0.95), (0.25, 1.3), (0.75, 1.3), (1, 1.05)], 24)
        spun(p, "Accent", MID + e * 5.37, MID + e * 5.55, ring(0, 0.85, 0.2, 0.06), 24)
        boltring(p, MID + e * 5.4, Y, Z, 1.05, 6, 0.14) if s > 0 else boltring(p, MID + e * 5.4, Z, Y, 1.05, 6, 0.14)
        gauge(p, face(MID + e * 5.55, (0, s, 0), Z, e), 0.52, "Gold", turn=1.2 + s)
    # the big ring: olive steel with a brass scale plate on both faces, lit marks every ten degrees
    tube(
        p,
        "Primary",
        [(-0.62, 4.2), (-0.62, 4.75), (-0.3, 4.98), (0.3, 4.98), (0.62, 4.75), (0.62, 4.2), (0.35, 4.08), (-0.35, 4.08)],
        64,
        move,
    )
    for s in (-1, 1):
        tube(p, "Accent", [(s * 0.55, 4.17), (s * 0.55, 4.73), (s * 0.78, 4.65), (s * 0.78, 4.25)], 64, move)
        for i in range(36):
            a = TAU * i / 36
            long = i % 3 == 0
            e, t = across(a)
            ch = "Ivory" if long else "Hardware"
            p.slab(
                ch,
                face(V3(a, 4.47, s * 0.76), t, e, yv(s)),
                box(-0.07 if not long else -0.11, -0.2 if not long else -0.25, 0.07 if not long else 0.11, 0.2 if not long else 0.25),
                0.09,
                0.02,
            )
    for a in (math.pi / 4, 3 * math.pi / 4, 5 * math.pi / 4, 7 * math.pi / 4):
        e, t = across(a)
        arc_frame = face(V3(a, 4.6, 0), t, yv(1), e)
        p.slab("Secondary", arc_frame, box(-0.6, -0.85, 0.6, 0.85, 0.2), 0.55, 0.1)
        for x in (-0.3, 0.3):
            p.bolt(arc_frame, x, 0.45, 0.55, 0.17)
            p.bolt(arc_frame, x, -0.45, 0.55, 0.17)
    # on top of it the compass repeater, a level drum with its own scale under a brass cap
    top = MID.z + 4.75
    spun(p, "Hardware", (0, 0, top), (0, 0, top + 0.3), ring(0, 1.45, 0.3, 0.08), 32)
    spun(p, "Ivory", (0, 0, top + 0.28), (0, 0, top + 0.85), ring(0, 1.3, 0.57, 0.04), 32)
    for i in range(24):
        a = TAU * i / 24
        e = Vector((math.cos(a), math.sin(a), 0))
        p.slab(
            "Red" if i == 18 else "Hardware",
            face(e * 1.3 + Vector((0, 0, top + 0.56)), Vector((-e.y, e.x, 0)), Z, e),
            box(-0.04, -0.22 if i % 6 else -0.28, 0.04, 0.22 if i % 6 else 0.28),
            0.06,
            0.01,
        )
    spun(p, "Accent", (0, 0, top + 0.82), (0, 0, top + 1.3), [(0, 1.45), (0.35, 1.45), (0.7, 0.85), (1, 0.3)], 32)
    # the level ring that carries the rotor, with the two mercury pots and the pipe between them
    q = b.node("inner", MID, soft=0.07)
    tube_xy = lambda ch, prof: q.loft(
        ch, FLAT, [[(math.cos(TAU * i / 48) * r, math.sin(TAU * i / 48) * r, z) for i in range(48)] for z, r in prof + prof[:1]], False
    )
    tube_xy("Accent", [(-0.3, 3.62), (-0.3, 4.0), (-0.16, 4.14), (0.16, 4.14), (0.3, 4.0), (0.3, 3.62)])
    for s in (-1, 1):
        spun(q, "Detail", (s * 3.9, 0, 0), (s * 4.35, 0, 0), [(0, 0.5), (0.4, 0.5), (0.45, 0.34), (1, 0.34)], 14)
        spun(q, "Hardware", (s * 3.6, 0, 0), (s * 4.15, 0, 0), ring(0, 0.62, 0.55, 0.08), 16)
        # the bearing block that holds the axle, in front and behind
        q.slab("Primary", face((0, s * 3.45, 0), X, Z, yv(s)), box(-0.8, -0.85, 0.8, 0.85, 0.35), 0.75, 0.15)
        spun(q, "Accent", (0, s * 4.15, 0), (0, s * 4.45, 0), [(0, 0.55), (0.6, 0.55), (1, 0.35)], 16)
        boltring(q, (0, s * 4.18, 0), X if s < 0 else Z, Z if s < 0 else X, 0.68, 4, 0.13, 0.78)
        # mercury pots, one north and one south, on a stalk under the ring
        c = Vector((s * 2.55, -2.55 * s, 0))
        spun(
            q,
            "Detail",
            c + Vector((0, 0, -1.9)),
            c + Vector((0, 0, -0.2)),
            [(0, 0.45), (0.06, 0.7), (0.12, 0.82), (0.55, 0.82), (0.62, 0.68), (0.7, 0.3), (1, 0.28)],
            20,
        )
        for z in (-1.65, -1.05):
            spun(q, "Accent", c + Vector((0, 0, z)), c + Vector((0, 0, z + 0.14)), ring(0, 0.9, 0.14, 0.04), 20)
        spun(q, "Red", c + Vector((0, 0, 0.25)), c + Vector((0, 0, 0.55)), ring(0, 0.35, 0.3, 0.06), 8)
    pipe(q, "Copper", [(2.55, -2.55, -1.85), (1.6, -1.6, -2.7), (0, 0, -3.0), (-1.6, 1.6, -2.7), (-2.55, 2.55, -1.85)], 0.17, 10, 5)
    # the rotor: a heavy wheel with a brass rim, five spokes on each face and a lamp between them
    w = b.node("rotor", MID)
    tube(
        w,
        "Accent",
        [
            (-0.95, 2.55),
            (-0.95, 3.0),
            (-0.7, 3.25),
            (-0.45, 3.12),
            (-0.2, 3.3),
            (0.2, 3.3),
            (0.45, 3.12),
            (0.7, 3.25),
            (0.95, 3.0),
            (0.95, 2.55),
            (0.7, 2.4),
            (-0.7, 2.4),
        ],
        56,
    )
    for i in range(30):
        a = TAU * i / 30
        e, t = across(a)
        w.slab("Hardware", face(e * 3.27 + yv(0), t, yv(1), e), box(-0.12, -0.2, 0.12, 0.2, 0.03), 0.09, 0.02)
    for s in (-1, 1):
        tube(w, "Detail", [(s * 0.9, 2.5), (s * 0.9, 2.95), (s * 1.08, 2.85), (s * 1.08, 2.6)], 56)
        for i in range(10):
            e, t = across(TAU * i / 10 + 0.15)
            w.bolt(face(e * 2.73 + yv(s * 1.05), t, e, yv(s)), 0, 0, 0, 0.14)
        for i in range(5):
            e, t = across(TAU * i / 5 + (0.63 if s > 0 else 0))
            w.slab(
                "Detail",
                face(yv(s * 0.55), t, e, yv(s)),
                [(-0.55, 0.6), (0.55, 0.6), (0.24, 1.6), (0.42, 2.52), (-0.42, 2.52), (-0.24, 1.6)],
                0.34,
                0.09,
            )
            w.slab("Red" if i == 0 else "Hardware", face(yv(s * 0.88), t, e, yv(s)), box(-0.1, 1.05, 0.1, 2.3, 0.04), 0.08, 0.02)
        spun(w, "Accent", yv(s * 0.5), yv(s * 1.5), [(0, 1.05), (0.45, 1.0), (0.6, 0.72), (0.85, 0.68), (1, 0.4)], 24)
        boltring(w, yv(s * 1.06), X if s < 0 else Z, Z if s < 0 else X, 0.83, 6, 0.12)
    spun(w, "Detail", yv(-3.5), yv(3.5), [(0, 0.26), (1, 0.26)], 12)
    g = b.node("lit", MID)
    spun(g, "Glow", yv(-0.12), yv(0.12), [(0, 2.45), (1, 2.45)], 48)
    # the power leads from the pedestal to the trunnions, and a spirit level on the front
    for s, ch in ((-1, "Hardware"), (1, "Copper")):
        braid(p, [(s * 1.6, 2.9, -4.4), (s * 3.0, 3.9, -3.9), (s * 4.4, 2.4, -2.4), (s * 4.95, 1.0, -0.8)], 0.2, "Gold", ch)
    b.shine = dict(
        Primary=(0.35, 0.45),
        Secondary=(0.35, 0.5),
        Accent=(0.72, 0.48),
        Detail=(0.85, 0.34),
        Gold=(0.45, 0.5),
        Ivory=(0.05, 0.6),
        Red=(0.1, 0.4),
        Copper=(0.95, 0.3),
    )
    b.spots["mid"] = list(MID)
    chips(p, 45, 3, "Primary", 0.8)
    return b
