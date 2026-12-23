"""Salvage reverse-joint leg. A thigh armored with plates off three machines, a slim shin with twin rams and a two-toed foot,
joined with bare steel adapter plates, new bolts and ratchet straps. Joints as in src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Accent.Thigh": [("thigh", ("Accent", "Gold"))],
    "Hardware.Thigh": [("thigh", ("Hardware",))],
    "Detail.Thigh": [("thigh", ("Detail", "Ivory"))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Accent.Shin": [("shin", ("Accent", "Primary"))],
    "Hardware.Shin": [("shin", ("Hardware", "Gold"))],
    "Detail.Shin": [("shin", ("Detail", "Ivory"))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Accent.Foot": [("foot", ("Accent", "Secondary", "Gold"))],
    "Hardware.Foot": [("foot", ("Hardware", "Detail", "Ivory"))],
}

XV, YV, ZV = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE = Vector((0, -1.0, 20.4)), Vector((0, -8, 3)), Vector((0, 4, -17))


def face_(o, t, u, e):
    return frame(o, t, u) if Vector(t).cross(Vector(u)).dot(Vector(e)) > 0 else frame(o, -Vector(t), u)


def limb(a, b):
    way = (b - a).normalized()
    front = XV.cross(way).normalized()
    if front.y < 0:
        front = -front
    return way, front, lambda t, f=0.0, x=0.0: a.lerp(b, t) + front * f + XV * x


def side_plate(q, ch, o, way, front, s, pts, depth=0.55):
    """A plate on the flank `s`, its outline in (studs along the limb, studs to the front) around o."""
    k = 1 if way.cross(front).dot(XV * s) > 0 else -1
    f = frame(o, way * k, front)
    out = [(a * k, b) for a, b in pts]
    if k < 0:
        out = out[::-1]
    q.slab(ch, f, out, depth, 0.16)
    return f, k


def flange(q, c, axis, r0, r1, w=0.55, n=10, turn=0.2):
    """The tier's bolted flange with fewer sides, so that the part stays within its triangles."""
    c, a = Vector(c), Vector(axis).normalized()
    f = along(c - a * w / 2, c + a * w / 2)
    u, v = Vector(f.col[0][:3]), Vector(f.col[1][:3])
    spun(q, "Ivory", c - a * w / 2, c + a * w / 2, ring(r0, r1, w, 0.12), 22)
    for i in range(n):
        t = TAU * i / n + turn
        d = u * math.cos(t) + v * math.sin(t)
        for s in (1, -1):
            o = c + d * (r1 - 0.34) + a * s * (w / 2 - 0.06)
            q.bolt(frame(o, d, (a * s).cross(d)), 0, 0, 0, 0.21, "Detail")


def drum(q, at, r, half, cap):
    """A joint across the leg: dark drum, a bolted flange and a painted cap on both sides."""
    spun(
        q,
        "Hardware",
        at - XV * half,
        at + XV * half,
        [(0, r * 0.7), (0.06, r * 0.9), (0.2, r * 0.9), (0.22, r * 0.74), (0.78, r * 0.74), (0.8, r * 0.9), (0.94, r * 0.9), (1, r * 0.7)],
        24,
    )
    for s in (1, -1):
        e = at + XV * s * half
        flange(q, e + XV * s * 0.15, XV * s, r * 0.55, r, 0.45, 6)
        spun(q, cap, e + XV * s * 0.2, e + XV * s * 0.85, [(0, r * 0.62), (0.55, r * 0.6), (1, r * 0.42)], 20)
        spun(q, "Detail", e + XV * s * 0.8, e + XV * s * 1.15, [(0, r * 0.24), (0.7, r * 0.24), (1, r * 0.15)], 6)


def ram(q, a, b, r, body):
    """A hydraulic ram: painted barrel with a gland, chrome rod and two eyes."""
    a, b = Vector(a), Vector(b)
    spun(q, body, a, a.lerp(b, 0.6), [(0, r * 0.7), (0.05, r), (0.82, r), (0.84, r * 1.22), (0.97, r * 1.22), (1, r * 0.75)], 18)
    spun(q, "Detail", a.lerp(b, 0.58), b, [(0, r * 0.52), (1, r * 0.52)], 12)
    for e in (a, b):
        spun(q, "Hardware", e - XV * r * 1.1, e + XV * r * 1.1, [(0, r * 0.7), (0.15, r), (0.85, r), (1, r * 0.7)], 14)
        for s in (1, -1):
            spun(q, "Detail", e + XV * s * r, e + XV * s * (r + 0.25), [(0, r * 0.45), (1, r * 0.35)], 6)
    for t in (0.12, 0.46):
        spun(q, "Ivory", a.lerp(b, t), a.lerp(b, t + 0.035), [(0, r * 1.0), (0.2, r * 1.2), (0.8, r * 1.2), (1, r * 1.0)], 18)


def mount(p):
    adapter(p, frame((0, 0, 25), X, (0, -1, 0)), 11.4, 12.0, 0.7, 1.7, 0.42, (3, 3))
    p.slab("Primary", frame((0, -0.5, 24.35), X, (0, -1, 0)), box(-4.3, -4.6, 4.3, 4.6, 1.6), 0.75, 0.2)
    for s in (1, -1):
        # the yoke: an orange cheek each side of the hip drum, doubled by a steel strap plate
        f = face_((s * 4.55, 0, 0), Y, Z, X * s if False else (s, 0, 0))
        k = 1 if f.col[0][1] > 0 else -1
        pts = [(k * y, z) for y, z in ((-4.6, 23.7), (-3.2, 20.2), (-2.0, 18.6), (0.2, 18.6), (1.6, 20.4), (3.6, 23.7))]
        p.slab("Primary", f, pts if k > 0 else pts[::-1], 0.55, 0.16)
        for y, z in ((-3.4, 22.8), (2.4, 22.8), (-0.8, 22.9)):
            p.bolt(f, k * y, z, 0.55, 0.3, "Detail")
        twin_bracket(p, (s * 4.0, 4.6, 24.0), (s * 4.7, 1.0, 20.6), 0.55, (s, 0, 0), 0.26, "Ivory", "Accent")
    drum(p, HIP, 2.9, 4.5, "Accent")


def thigh(p):
    mount(p)
    way, front, on = limb(HIP, KNEE)
    # dark machinery: a spine with ribs
    p.bent("Hardware", [on(0.08), on(0.5), on(0.9)], [6.2, 6.8, 4.8], 3.8, XV)
    for t in (0.2, 0.32, 0.44, 0.56, 0.68, 0.8):
        p.bent("Hardware", [on(t - 0.022), on(t + 0.022)], [7.6, 7.6], 4.5, XV, 0.3)
    # right flank: an orange door skin with its old number
    f, k = side_plate(
        p,
        "Primary",
        on(0.46, 0, 3.9),
        way,
        front,
        1,
        [(-6.6, -2.4), (-4.6, -3.5), (4.4, -3.0), (6.2, -1.2), (5.6, 3.0), (-4.0, 4.3), (-6.6, 2.0)],
        1.1,
    )
    number(p, face_(on(0.47, 0.3, 5.03), way, front, (1, 0, 0)), "27", 3.8, "Secondary", 4, 0.06)
    for a, b in ((-5.4, -1.5), (-5.4, 1.4), (4.9, -1.2), (4.3, 1.9), (0, -2.0), (0, 2.6)):
        p.bolt(f, a * k, b, 1.05, 0.3, "Detail")
    # left flank: truck white, pressed ribs, on a steel adapter
    f, k = side_plate(
        p,
        "Secondary",
        on(0.45, 0, -3.9),
        way,
        front,
        -1,
        [(-6.2, -3.2), (3.6, -3.6), (6.4, -1.0), (6.2, 2.6), (2.0, 4.1), (-6.2, 3.5)],
        0.8,
    )
    for v in (-1.3, 0.2, 1.7):
        p.slab("Secondary", f @ Matrix.Translation((0, v, 0.72)), box(-3.4, -0.34, 3.4, 0.34, 0.3), 0.3, 0.12)
    adapter(p, f @ Matrix.Translation((-4.7 * k, 0.1, 0.75)), 1.9, 4.4, 0.35, 0.4, 0.24, (2, 2))
    for a, b in ((4.8, -1.5), (4.8, 1.5)):
        p.bolt(f, a * k, b, 0.8, 0.32, "Detail")
    # front: a sea green ribbed guard off another machine
    g = face_(on(0.47, 2.55), way, XV, front)
    donor(p, "Accent", g, box(-5.8, -4.0, 5.8, 4.0, 1.4), 0.7)
    for i in range(4):
        p.slab("Accent", g @ Matrix.Translation((-2.4 + i * 1.6, 0, 0.62)), box(-0.36, -2.9, 0.36, 2.9, 0.3), 0.42, 0.13)
    for a in (-4.5, 4.5):
        adapter(p, g @ Matrix.Translation((a, 0, 0.65)), 1.5, 7.0, 0.32, 0.3, 0.22, (2, 2))
    # a ratchet strap round all of it, and its buckle
    for t in (0.72,):
        loop = [
            on(t, 3.45, -4.3),
            on(t, 3.45, 4.3),
            on(t, 2.5, 5.2),
            on(t, -2.6, 5.2),
            on(t, -3.6, 4.0),
            on(t, -3.6, -4.0),
            on(t, -2.6, -5.0),
            on(t, 2.5, -5.0),
        ]
        strap(p, loop, way, 1.0, 0.22)
        ratchet(p, on(t, 1.2, 5.3), front, (1, 0, 0), 0.75)
    # the ram behind, and two hoses
    ram(p, on(0.06, -3.7), on(0.74, -3.0), 0.95, "Accent")
    for t in (0.07, 0.74):
        p.bent("Ivory", [on(t, -1.6), on(t, -3.6)], [2.6, 1.6], 0.7, XV)
    for s, c in ((1, "Primary"), (-1, "Accent")):
        braid(
            p,
            [on(0.05, -2.0, s * 3.0), on(0.25, -3.5, s * 3.8), on(0.6, -3.0, s * 3.6), on(0.88, -1.4, s * 2.6)],
            0.34,
            "Ivory",
            "Hardware",
        )
    # the knee fork
    for s in (1, -1):
        f, k = side_plate(
            p,
            "Secondary" if s > 0 else "Primary",
            on(1.0, 0, s * 4.25) - XV * (0.25),
            way,
            front,
            s,
            [(-4.6, -1.5), (-0.4, -1.5), (0.9, -0.7), (0.9, 0.7), (-0.4, 1.5), (-4.6, 1.9)],
            0.5,
        )
        for a in (-3.7, -2.3):
            p.bolt(f, a * k, 0.1, 0.5, 0.3, "Detail")


def shin(p):
    way, front, on = limb(KNEE, ANKLE)
    drum(p, KNEE, 1.82, 4.6, "Accent")
    # neck and two dark rails with crossbars between them
    p.bent("Hardware", [on(0.0), on(0.16)], [4.4, 3.4], 2.6, XV, 0.4)
    for s in (1, -1):
        p.bent("Hardware", [on(0.04, 0.2, s * 1.9), on(0.5, 0.3, s * 1.8), on(0.97, 0.0, s * 1.7)], [0.9, 0.9, 0.9], 1.9, XV, 0.2)
        twin_bracket(p, on(0.2, -0.4, s * 2.6), on(0.5, 0.6, s * 2.6), 0.4, XV, 0.22, "Ivory", "Accent" if s > 0 else "Primary")
    for t in (0.17, 0.33, 0.52, 0.7, 0.86):
        spun(p, "Hardware", on(t, 0, -2.2), on(t, 0, 2.2), [(0, 0.55), (0.1, 0.75), (0.9, 0.75), (1, 0.55)], 12)
    spun(p, "Ivory", on(0.33, 0.1), on(0.82, 0.1), [(0, 0.5), (0.05, 0.85), (0.95, 0.85), (1, 0.5)], 16)
    # the front plate: truck white, long, wider low down
    g = face_(on(0.52, 1.35), way, XV, front)
    k = 1 if Vector(g.col[0][:3]).dot(way) > 0 else -1
    pts = [
        (k * a, b)
        for a, b in (
            (-8.6, -1.5),
            (-6.8, -2.3),
            (3.0, -3.1),
            (7.4, -2.4),
            (8.2, -0.8),
            (8.2, 0.8),
            (7.4, 2.4),
            (3.0, 3.1),
            (-6.8, 2.3),
            (-8.6, 1.5),
        )
    ]
    donor(p, "Secondary", g, pts if k > 0 else pts[::-1], 0.75, holes=((-7.3 * k, 0.9), (-7.3 * k, -0.9), (6.9 * k, 1.5), (6.9 * k, -1.5)))
    for v in (-1.5, 1.5):
        p.slab("Secondary", g @ Matrix.Translation((-0.4 * k, v, 0.68)), box(-4.8, -0.36, 4.8, 0.36, 0.3), 0.34, 0.13)
    number(p, face_(on(0.53, 2.13), way, XV, front), "8", 1.9, "Hardware", 6, 0.05)
    adapter(p, g @ Matrix.Translation((5.2 * k, 0, 0.7)), 1.9, 5.0, 0.36, 0.4, 0.26, (2, 2))
    adapter(p, g @ Matrix.Translation((-5.8 * k, 0, 0.7)), 1.5, 3.6, 0.36, 0.3, 0.24, (2, 2))
    # twin rams behind
    for s in (1, -1):
        ram(p, on(0.12, -2.4, s * 1.75), on(0.93, -2.1, s * 1.75), 0.8, "Accent")
    for t in (0.12, 0.93):
        p.bent("Ivory", [on(t, -0.6), on(t, -2.3)], [4.6, 4.4], 0.6, XV)
    loop = [on(0.62, 1.95, -3.15), on(0.62, 1.95, 3.15), on(0.62, -3.1, 2.8), on(0.62, -3.1, -2.8)]
    strap(p, loop, way, 0.9, 0.2)
    ratchet(p, on(0.62, -0.4, 3.1), front, (1, 0, 0), 0.65)
    braid(p, [on(0.05, -1.0, 0.6), on(0.3, -0.9, 0.9), on(0.7, -1.1, -0.8), on(0.95, -0.6, -0.9)], 0.32, "Ivory", "Hardware")
    # the ankle fork
    for s in (1, -1):
        f, k = side_plate(
            p,
            "Accent",
            on(1.0, 0, s * 3.85) - XV * 0.25,
            way,
            front,
            s,
            [(-5.0, -1.4), (-0.6, -1.7), (1.0, -0.8), (1.0, 0.8), (-0.6, 1.7), (-5.0, 1.0)],
            0.5,
        )
        for a in (-4.0, -2.4):
            p.bolt(f, a * k, -0.1, 0.5, 0.3, "Detail")


def foot(p):
    drum(p, ANKLE, 2.3, 3.6, "Primary")
    # the neck down to the sole block
    p.bent("Hardware", [ANKLE, Vector((0, 3.0, -20.0)), Vector((0, 2.0, -22.6))], [3.6, 3.2, 3.6], 2.6, XV, 0.3)
    for s in (1, -1):
        f = face_((s * 1.9, 0, 0), Y, Z, (s, 0, 0))
        k = 1 if f.col[0][1] > 0 else -1
        pts = [(k * y, z) for y, z in ((-0.6, -23.0), (5.0, -23.0), (6.0, -20.6), (5.0, -17.6), (3.2, -18.0), (0.2, -20.8))]
        p.slab("Accent", f, pts if k > 0 else pts[::-1], 0.55, 0.16)
        for y, z in ((0.9, -22.0), (4.4, -22.0), (4.6, -19.4)):
            p.bolt(f, k * y, z, 0.55, 0.32, "Detail")
    ram(p, (0, 0.3, -18.6), (0, -2.6, -22.6), 0.6, "Accent")
    spun(p, "Hardware", (-5.0, 2.4, -22.8), (5.0, 2.4, -22.8), [(0, 0.8), (0.05, 1.15), (0.95, 1.15), (1, 0.8)], 16)
    adapter(p, frame((0, 2.2, -23.2), X, Y), 6.4, 5.4, 0.9, 1.0, 0.34, (3, 2))
    spun(p, "Hardware", (0, 2.2, -25), (0, 2.2, -23.1), [(0, 2.4), (0.2, 2.8), (1, 2.6)], 24)

    def toe(s):
        x = s * 3.35
        ch = "Primary" if s > 0 else "Accent"
        sole = [(x - 1.7, 2.4), (x + 1.7, 2.4), (x + 1.7, 8.0), (x + 0.9, 9.45), (x - 0.9, 9.45), (x - 1.7, 8.0)]
        p.slab("Hardware", frame((0, 0, -25), X, Y), sole, 1.1, 0.25)
        p.slab("Ivory", frame((0, 0, -23.95), X, Y), [(a, b) for a, b in sole], 0.4, 0.1)

        def ring_(y, w, h):
            return [
                (x - w, y, -23.6),
                (x + w, y, -23.6),
                (x + w, y, -23.6 + h * 0.6),
                (x + w * 0.55, y, -23.6 + h),
                (x - w * 0.55, y, -23.6 + h),
                (x - w, y, -23.6 + h * 0.6),
            ]

        p.loft(
            ch, F, [ring_(y, w, h) for y, w, h in ((2.9, 1.55, 2.0), (3.3, 1.75, 2.4), (6.4, 1.7, 2.1), (8.6, 1.2, 1.2), (9.1, 0.8, 0.7))]
        )
        for y in (4.0, 6.0):
            z = -23.6 + (2.35 if y < 5 else 2.15)
            p.bolt(frame((x, y, z - 0.08), X, Y), -0.5, 0, 0, 0.27, "Detail")
            p.bolt(frame((x, y, z - 0.08), X, Y), 0.5, 0, 0, 0.27, "Detail")
        for y in (4.6, 7.4):  # sole clamps
            for e in (1, -1):
                p.bolt(face_((x + e * 1.72, y, -24.45), Y, Z, (e, 0, 0)), 0, 0, 0, 0.28, "Detail")

    toe(1)
    toe(-1)
    # the heel spur
    p.bent("Hardware", [Vector((0, 1.0, -23.6)), Vector((0, -2.4, -23.7)), Vector((0, -5.0, -24.4))], [3.0, 2.4, 1.6], 1.2, XV, 0.25)
    p.bent("Primary", [Vector((0, 0.2, -22.5)), Vector((0, -2.4, -22.7)), Vector((0, -4.8, -23.7))], [3.4, 2.8, 1.8], 0.55, XV, 0.18)
    for y, z in ((-1.2, -22.3), (-2.9, -22.55)):
        for x in (-0.8, 0.8):
            p.bolt(frame((x, y, z), X, Y), 0, 0, 0, 0.26, "Detail")


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    b = Remake("SalvageReverseLeg", (12, 20, 50), PAINT, MESHES)
    look(b, **MAT)
    nodes = {n: b.node(n) for n in ("thigh", "shin", "foot")}
    thigh(nodes["thigh"])
    shin(nodes["shin"])
    foot(nodes["foot"])
    for c, n, s in (("Primary", 50, 3), ("Secondary", 30, 5), ("Accent", 30, 8)):
        chips(nodes["thigh"], n, s, c, 0.8)
    for c, n, s in (("Secondary", 24, 11), ("Accent", 10, 13)):
        chips(nodes["shin"], n, s, c, 0.8)
    for c, n, s in (("Primary", 24, 17), ("Accent", 14, 19)):
        chips(nodes["foot"], n, s, c, 0.7)
    return b
