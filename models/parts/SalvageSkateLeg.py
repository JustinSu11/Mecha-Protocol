"""Salvage skate leg. A stout thigh with a shock absorber on each side, a boot of plates off other machines and a truck on two
wheels, joined with bare steel adapter plates, new bolts and ratchet straps. The wheels turn around their axles."""

from kit.tier_salvage import *  # noqa: F403

GRADE = "Salvage"
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Accent.Thigh": [("thigh", ("Accent", "Gold", "Secondary"))],
    "Hardware.Thigh": [("thigh", ("Hardware",))],
    "Detail.Thigh": [("thigh", ("Detail", "Ivory"))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Primary.Shin": [("shin", ("Primary", "Accent"))],
    "Hardware.Shin": [("shin", ("Hardware", "Gold"))],
    "Detail.Shin": [("shin", ("Detail", "Ivory"))],
    "Primary.Foot": [("foot", ("Primary", "Accent", "Secondary", "Gold"))],
    "Hardware.Foot": [("foot", ("Hardware", "Detail", "Ivory"))],
    "Accent.Wheels1": [("wheels1", None)],
    "Accent.Wheels2": [("wheels2", None)],
}

XV, YV, ZV = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
HIP, KNEE, ANKLE = Vector((0, 0, 20.4)), Vector((0, 0, 2)), Vector((0, 0, -14))
AXLE, REACH = -21.2, 4.1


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
        flange(q, e + XV * s * 0.15, XV * s, r * 0.55, r, 0.45, 5)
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
        pts = [(k * y, z) for y, z in ((-4.4, 23.7), (-2.6, 20.0), (-1.4, 18.4), (1.4, 18.4), (2.6, 20.0), (4.4, 23.7))]
        p.slab("Primary", f, pts if k > 0 else pts[::-1], 0.55, 0.16)
        for y, z in ((-3.0, 22.8), (3.0, 22.8), (0, 22.9)):
            p.bolt(f, k * y, z, 0.55, 0.3, "Detail")
        twin_bracket(p, (s * 4.0, 5.2, 24.0), (s * 4.7, 1.4, 20.6), 0.55, (s, 0, 0), 0.26, "Ivory", "Accent")
    drum(p, HIP, 2.9, 4.5, "Accent")


def thigh(p):
    mount(p)
    p.bent("Hardware", [Vector((0, 0, 19)), Vector((0, 0, 11)), Vector((0, 0, 3.5))], [6.2, 6.8, 5.4], 4.8, XV, 0.6)
    for z in (6.0, 9.0, 12.0, 15.0, 18.0):
        p.slab("Hardware", frame((0, 0, z - 0.35), X, Y), box(-3.8, -2.8, 3.8, 2.8, 0.8), 0.7, 0.2)
    # front: an orange door skin with its old number
    g = face_((0, 2.7, 11.2), Z, X, (0, 1, 0))
    k = 1 if g.col[0][2] > 0 else -1
    pts = [(k * a, b) for a, b in ((-5.6, -2.7), (-4.0, -3.6), (5.4, -3.9), (6.6, -2.4), (6.6, 2.4), (5.4, 3.9), (-4.0, 3.6), (-5.6, 2.7))]
    donor(p, "Primary", g, pts if k > 0 else pts[::-1], 1.0, holes=((-4.6 * k, 2.0), (-4.6 * k, -2.0), (5.6 * k, 2.4), (5.6 * k, -2.4)))
    number(p, frame((0, 3.75, 11.8), (-1, 0, 0), Z), "14", 4.0, "Secondary", 4, 0.06)
    adapter(p, g @ Matrix.Translation((-3.6 * k, 0, 0.9)), 1.8, 5.6, 0.4, 0.4, 0.26, (2, 2))
    # back: a sea green ribbed cover
    g = face_((0, -2.7, 11.2), Z, X, (0, -1, 0))
    donor(p, "Accent", g, box(-6.0, -3.2, 6.0, 3.2, 1.2), 0.8, 4, 4.4, 1.9, ((-4.8, 2.2), (-4.8, -2.2), (4.8, 2.2), (4.8, -2.2)))
    # a shock absorber on each side, on doubled steel eyes
    for s, c in ((1, "Accent"), (-1, "Primary")):
        a, b = Vector((s * 4.6, 0, 18.2)), Vector((s * 4.6, 0, 4.6))
        spun(p, "Hardware", a, a.lerp(b, 0.55), [(0, 0.6), (0.05, 0.75), (1, 0.75)], 14)
        spun(p, "Detail", a.lerp(b, 0.5), b, [(0, 0.45), (1, 0.45)], 10)
        coil(p, c, a.lerp(b, 0.14), a.lerp(b, 0.86), 1.0, 4.5, 0.3, 6, 8)
        for t, e in ((0.12, a), (0.88, b)):
            spun(p, "Ivory", a.lerp(b, t - 0.03), a.lerp(b, t + 0.03), [(0, 1.1), (0.2, 1.4), (0.8, 1.4), (1, 1.1)], 16)
            spun(p, "Hardware", (s * 3.3, e.y, e.z), (s * 5.5, e.y, e.z), [(0, 0.8), (0.9, 0.8), (1, 0.6)], 14)
            spun(p, "Detail", (s * 5.45, e.y, e.z), (s * 5.85, e.y, e.z), [(0, 0.45), (1, 0.35)], 6)
    loop = [
        (-3.6, 3.9, 6.6),
        (3.6, 3.9, 6.6),
        (4.1, 3.0, 6.6),
        (4.1, -3.4, 6.6),
        (3.2, -3.9, 6.6),
        (-3.2, -3.9, 6.6),
        (-4.1, -3.4, 6.6),
        (-4.1, 3.0, 6.6),
    ]
    strap(p, loop, Z, 1.1, 0.24)
    ratchet(p, (0.6, 4.05, 6.6), X, (0, 1, 0), 0.8)
    for s in (1, -1):
        pipe(p, "Hardware", [(s * 2.2, -2.4, 19.6), (s * 3.0, -4.4, 17), (s * 2.8, -4.6, 9), (s * 2.0, -2.8, 4.4)], 0.4, 8, 3)
    # the knee fork
    for s in (1, -1):
        f = face_((s * 4.0, 0, 0), Y, Z, (s, 0, 0))
        k = 1 if f.col[0][1] > 0 else -1
        pts = [(k * y, z) for y, z in ((-2.8, 6.4), (-1.9, 1.6), (-0.8, 0.6), (0.8, 0.6), (1.9, 1.6), (2.8, 6.4))]
        p.slab("Accent", f, pts if k < 0 else pts[::-1], 0.6, 0.18)
        for y, z in ((-1.3, 5.2), (1.3, 5.2)):
            p.bolt(f, k * y, z, 0.6, 0.34, "Detail")


def shin(p):
    drum(p, KNEE, 3.0, 4.6, "Primary")
    # the knee guard: an orange shell on two steel arms
    path = [Vector((0, 2.6, 5.6)), Vector((0, 4.4, 4.2)), Vector((0, 4.8, 2.0)), Vector((0, 4.3, -0.4)), Vector((0, 3.4, -1.6))]
    p.bent("Primary", path, [3.4, 5.4, 6.0, 5.4, 4.0], 0.7, XV, 0.22)
    for s in (1, -1):
        p.bent("Ivory", [Vector((s * 1.8, 2.0, -0.6)), Vector((s * 1.8, 4.4, 0.6))], [1.0, 1.0], 0.5, XV)
        for y, z in ((5.2, 3.0), (5.15, 0.9)):
            p.bolt(face_((s * 1.9, y, z), X, Z, (0, 1, 0)), 0, 0, 0, 0.34, "Detail")
    # the boot: dark machinery that gets wider down
    p.bent("Hardware", [Vector((0, 0, 0.5)), Vector((0, 0, -7)), Vector((0, 0, -13))], [4.4, 5.6, 6.6], 4.4, XV, 0.6)
    for z in (-3.0, -6.0, -9.0, -12.0):
        w = 2.6 - z * 0.14
        p.slab("Hardware", frame((0, 0, z - 0.3), X, Y), box(-w, -2.6 + z * 0.06, w, 2.6 - z * 0.06, 0.7), 0.6, 0.18)
    # front: truck white, wide at the bottom
    g = face_((0, 2.6, 0), X, Z, (0, 1, 0))
    k = 1 if g.col[0][0] > 0 else -1
    pts = [
        (k * x, z)
        for x, z in ((-4.6, -14.2), (-3.2, -15.2), (3.2, -15.2), (4.6, -14.2), (2.9, -2.4), (1.8, -1.6), (-1.8, -1.6), (-2.9, -2.4))
    ]
    lean = Matrix.Identity(4)
    front = lambda z: 2.9 + (-z) * 0.13
    for name, out in (("Secondary", pts),):
        p.loft(
            name,
            lean,
            [
                [(x, front(z) + d, z) for x, z in (inset_)]
                for d, inset_ in (
                    (0, [(k * a, b) for a, b in out]),
                    (0.8, [(k * a, b) for a, b in out]),
                    (1.05, [(k * a * 0.9, b * 0.985 - 0.1) for a, b in out]),
                )
            ],
        )
    for x in (-1.2, 1.2):
        p.bent("Secondary", [Vector((x, front(z) + 1.1, z)) for z in (-4.0, -12.0)], [0.75, 0.75], 0.35, XV, 0.14)
    number(p, frame((0, front(-8) + 1.12, -7.6), (-1, 0, 0), (0, -0.13, 1)), "51", 2.6, "Hardware", 2, 0.05)
    for z in (-2.8, -13.6):
        w = 2.0 if z > -5 else 3.4
        for x in (-w, w):
            p.bolt(face_((x, front(z) + 1.0, z), X, Z, (0, 1, 0)), 0, 0, 0, 0.36, "Detail")
    # sides: orange guards on steel adapters
    for s in (1, -1):
        side = lambda z: 3.0 + (-z) * 0.13
        outline = ((-2.6, -2.4), (2.2, -2.4), (2.8, -5.0), (3.8, -13.2), (2.6, -14.8), (-2.6, -14.8), (-3.8, -13.2), (-2.8, -5.0))
        p.loft(
            "Primary",
            lean,
            [
                [(s * (side(z) + d), y * m, z) for y, z in (outline if s > 0 else outline[::-1])]
                for d, m in ((-0.2, 1), (0.5, 1), (0.75, 0.88))
            ],
        )
        adapter(p, face_((s * (side(-11) + 0.72), 0, -11), Y, Z, (s, 0, 0)), 4.8, 2.2, 0.35, 0.4, 0.3, (2, 2))
        for y, z in ((-1.3, -3.8), (1.3, -3.8), (0, -6.6)):
            p.bolt(face_((s * (side(z) + 0.68), y, z), Y, Z, (s, 0, 0)), 0, 0, 0, 0.36, "Detail")
    # back: a sea green ribbed guard and a ram
    g = face_((0, -3.4, -9), Z, X, (0, -1, 0))
    donor(p, "Accent", g, box(-5.0, -2.8, 5.0, 2.8, 1.0), 0.8, 4, 4.0, 1.7, ((-4.0, 1.8), (-4.0, -1.8), (4.0, 1.8), (4.0, -1.8)))
    ram(p, (0, -4.4, -0.4), (0, -5.4, -11.0), 0.9, "Accent")
    for z, y in ((-0.4, -3.2), (-11.0, -4.4)):
        p.bent("Ivory", [Vector((0, -2.0, z)), Vector((0, y - 1.0, z))], [2.4, 1.8], 0.6, XV)
    loop = [
        (-4.6, 5.3, -11.4),
        (4.6, 5.3, -11.4),
        (5.6, 4.0, -11.4),
        (5.6, -4.0, -11.4),
        (4.4, -4.6, -11.4),
        (-4.4, -4.6, -11.4),
        (-5.6, -4.0, -11.4),
        (-5.6, 4.0, -11.4),
    ]
    strap(p, loop, Z, 0.9, 0.2)
    ratchet(p, (-2.2, 5.5, -11.4), X, (0, 1, 0), 0.6)


def foot(p):
    drum(p, ANKLE, 2.1, 3.9, "Accent")
    p.bent("Hardware", [Vector((0, 0, -14.5)), Vector((0, 0, -17.6))], [5.4, 5.0], 3.4, XV, 0.5)
    adapter(p, frame((0, 0, -16.6), X, (0, -1, 0)), 6.6, 4.6, 0.7, 1.0, 0.34, (2, 2))
    for s in (1, -1):
        # the fork: one steel cheek on each side from the ankle down to both axles
        f = face_((s * 2.8, 0, 0), Y, Z, (s, 0, 0))
        k = 1 if f.col[0][1] > 0 else -1
        pts = [
            (k * y, z)
            for y, z in (
                (-5.1, -21.8),
                (-4.0, -22.6),
                (-2.6, -21.4),
                (0, -19.0),
                (2.6, -21.4),
                (4.0, -22.6),
                (5.1, -21.8),
                (4.6, -20.2),
                (1.8, -15.6),
                (-1.8, -15.6),
                (-4.6, -20.2),
            )
        ]
        p.slab("Ivory", f, pts if k > 0 else pts[::-1], 0.6, 0.18)
        for y in (-REACH, REACH):
            spun(p, "Hardware", (s * 3.2, y, AXLE), (s * 4.1, y, AXLE), [(0, 1.3), (0.5, 1.2), (1, 0.9)], 14)
            spun(p, "Detail", (s * 4.05, y, AXLE), (s * 4.5, y, AXLE), [(0, 0.6), (1, 0.45)], 6)
        for y, z in ((-1.2, -17.0), (1.2, -17.0), (0, -18.6)):
            p.bolt(f, k * y, z, 0.6, 0.32, "Detail")
    # a mudguard over each wheel
    for side in (1, -1):
        pts = [
            Vector((0, side * (REACH + 4.3 * math.cos(math.radians(a))), AXLE + 4.3 * math.sin(math.radians(a))))
            for a in (28, 48, 68, 90, 112, 132, 148)
        ]
        p.bent("Primary", pts, [5.4, 6.0, 6.2, 6.2, 6.2, 5.6, 4.8], 0.45, XV, 0.16)
        for s in (1, -1):
            twin_bracket(p, (s * 2.9, side * 1.4, -17.4), (s * 2.7, side * 4.1, -17.0), 0.35, XV, 0.2, "Ivory", "Ivory")
        p.bolt(frame((0, side * REACH, AXLE + 4.45), X, Y), 0, 0, 0, 0.4, "Detail")


def wheel(q, paint):
    c = Vector((0, 0, 0))  # the node's origin is the axle
    spun(
        q,
        "Hardware",
        c - XV * 2.5,
        c + XV * 2.5,
        [
            (0, 2.7),
            (0.02, 3.4),
            (0.1, 3.8),
            (0.3, 3.8),
            (0.34, 3.5),
            (0.4, 3.8),
            (0.6, 3.8),
            (0.66, 3.5),
            (0.7, 3.8),
            (0.9, 3.8),
            (0.98, 3.4),
            (1, 2.7),
        ],
        22,
    )
    for s in (1, -1):
        e = c + XV * s * 2.3
        spun(q, paint, e, e + XV * s * 0.4, [(0, 2.75), (0.6, 2.65), (1, 2.3)], 18)
        flange(q, e + XV * s * 0.45, XV * s, 1.1, 2.0, 0.3, 3)
        spun(q, "Ivory", e + XV * s * 0.3, e + XV * s * 1.0, [(0, 1.0), (0.7, 0.9), (1, 0.6)], 14)
        # three fat spoke bars, so that turning shows
        for i in range(3):
            a = TAU * i / 3 + 0.3
            d = Vector((0, math.cos(a), math.sin(a)))
            q.bent("Ivory", [e + XV * s * 0.55 + d * 0.8, e + XV * s * 0.55 + d * 2.55], [0.7, 0.55], 0.35, XV.cross(d), 0.1)


# How many triangles the model has that every mech carries.
PLAIN = 11000


def build():
    b = Remake("SalvageSkateLeg", (12, 16, 50), PAINT, MESHES)
    look(b, **MAT)
    nodes = {n: b.node(n) for n in ("thigh", "shin", "foot")}
    thigh(nodes["thigh"])
    shin(nodes["shin"])
    foot(nodes["foot"])
    wheel(b.node("wheels1", at=(0, REACH, AXLE)), "Primary")
    wheel(b.node("wheels2", at=(0, -REACH, AXLE)), "Accent")
    for c, n, s in (("Primary", 12, 3), ("Accent", 6, 8)):
        chips(nodes["thigh"], n, s, c, 0.8)
    for c, n, s in (("Secondary", 10, 11), ("Primary", 6, 13)):
        chips(nodes["shin"], n, s, c, 0.8)
    chips(nodes["foot"], 6, 17, "Primary", 0.7)
    return b
