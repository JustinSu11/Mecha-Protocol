"""Recon Strider: a scout's reverse-joint leg that runs on a blade of laminated carbon. An armored thigh carries a sensor ball that
looks around, the shin is a leaf stack of carbon with a gas strut and a trace screen, and the foot is the two-toed running blade.

Made from scratch together with its effect. The pieces are those of a running blade: many pressed layers of carbon fiber, a curved
spring without a heel, a socket bolted to its top and a spike pad under its toe
(https://en.wikipedia.org/wiki/The_Mechanics_of_Running_Blades), and of a sensor turret: a gimbal with several cameras behind one
face (https://www.l3harris.com/all-capabilities/sonoma-2511x).
The joints are those of src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

from kit.remake import *  # noqa: F403

GRADE = "Military"
# Desert tan, carbon, signal orange, bright steel and the green of a night sight.
PAINTS = dict(Primary="#b99a5b", Secondary="#3d4a58", Accent="#e8641c", Hardware="#17191d", Detail="#bfc5c8", Glow="#3dff8c")
GLOW = "#3dff8c"
PLAIN = 9000
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Detail.Thigh": [("thigh", ("Detail", "Hardware"))],
    # The sensor ball turns: it and its lenses have meshes of their own.
    "Secondary.Thigh": [("pod", ("Secondary", "Hardware", "Detail", "Accent", "Primary"))],
    "Glow.Thigh": [("pod", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary", "Hardware"))],
    "Accent.Shin": [("shin", ("Accent",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary",))],
    "Secondary.Foot": [("foot", ("Secondary", "Hardware"))],
    "Accent.Foot": [("foot", ("Accent",))],
    "Detail.Foot": [("foot", ("Detail",))],
}

Xv, Yv, Zv = Vector(X), Vector(Y), Vector(Z)
# The joints: y is forward, so a knee that bends backward is at -y.
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))
# The sensor ball: its middle and its radius.
EYE, BALL = Vector((0, 3.3, 13.2)), 3.3


def joint(p, at, r, half, cap="Accent"):
    """A drum across the leg with a painted cap, a nut and a ring of bolts on each side."""
    a, b = at - Xv * half, at + Xv * half
    spun(
        p,
        "Hardware",
        a,
        b,
        [(0, r * 0.72), (0.07, r), (0.24, r), (0.27, r * 0.8), (0.73, r * 0.8), (0.76, r), (0.93, r), (1, r * 0.72)],
        28,
    )
    for e, s in ((a, -1), (b, 1)):
        spun(p, cap, e - Xv * s * 0.1, e + Xv * s * 0.35, [(0, r * 0.62), (0.6, r * 0.62), (1, r * 0.5)])
        spun(p, "Detail", e + Xv * s * 0.3, e + Xv * s * 0.75, [(0, r * 0.3), (0.8, r * 0.3), (1, r * 0.2)], 6)
        boltring(p, e + Xv * s * 0.02, Yv, Zv * s, r * 0.82, 6, r * 0.11, 0.3, "Detail")


def leaves(p, path, sizes, start=0.0, end=1.0, ch="Secondary", x=0.0):
    """A leaf of a carbon spring along a smooth curve in the y-z plane, `sizes` (half width, half thickness, offset to the back)."""
    line = curve([Vector(q) for q in path], 8)

    def at(t):
        u = t * (len(line) - 1)
        i = min(int(u), len(line) - 2)
        return line[i].lerp(line[i + 1], u - i), (line[i + 1] - line[i]).normalized()

    def size(t):
        u = t * (len(sizes) - 1)
        i = min(int(u), len(sizes) - 2)
        return [a + (b - a) * (u - i) for a, b in zip(sizes[i], sizes[i + 1])]

    rings = []
    for k in range(21):
        t = start + (end - start) * k / 20
        c, way = at(t)
        out = Xv.cross(way).normalized()
        w, h, off = size(t)
        c = c + out * off + Xv * x
        e = min(h * 0.45, 0.2)
        rings.append(
            [
                tuple(c + Xv * u + out * v)
                for u, v in ((-w + e, -h), (w - e, -h), (w, -h + e), (w, h - e), (w - e, h), (-w + e, h), (-w, h - e), (-w, -h + e))
            ]
        )
    p.loft(ch, FLAT, rings)
    return at


def clamp(p, place, way, w, h, ch="Accent"):
    """A clamp plate around a spring, with two bolts on each face."""
    out = Xv.cross(way).normalized()
    loops = []
    for q, k in ((-1.0, 0.92), (-0.75, 1.0), (0.75, 1.0), (1.0, 0.92)):
        loops.append([tuple(place + way * q + Xv * u * k + out * v * k) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))])
    p.loft(ch, FLAT, loops)
    for s in (-1, 1):
        for u in (-w * 0.6, w * 0.6):
            c = place + Xv * u + out * h * s
            spun(p, "Detail", c - out * s * 0.1, c + out * s * 0.45, [(0, 0.45), (0.8, 0.42), (1, 0.3)], 6)


def plate(p, ch, s, x, points, depth=0.7, chamfer=0.2):
    """A plate along the leg on one side (s), `x` from the middle, with this (y, z) outline, counterclockwise."""
    if s > 0:
        place = frame((x, 0, 0), Yv, Zv)
    else:
        place = frame((-x, 0, 0), -Yv, Zv)
        points = [(-y, z) for y, z in points][::-1]
    p.slab(ch, place, points, depth, chamfer)
    return place


def thigh(p):
    way = (KNEE - HIP).normalized()
    front = Vector((0, -way.z, way.y))
    front = front if front.y > 0 else -front
    # The plate that holds it to the mech, and the hip drum.
    p.slab("Primary", frame((0, 0, 23.4), Xv, Yv), box(-5.0, -4.6, 5.0, 4.6, 1.4), 1.15, 0.3)
    for x in (-3.9, 3.9):
        for y in (-3.4, 3.4):
            p.bolt(frame((x, y, 24.5), Xv, Yv), 0, 0, 0, 0.5, "Detail")
    joint(p, HIP, 3.0, 4.8)

    def on(t):
        return HIP.lerp(KNEE, t)

    # The armor shell of the thigh and the dark bone behind it.
    shell(p, "Primary", [on(0.08), on(0.45) + front * 0.4, on(0.84)], [(2.8, 2.2), (3.7, 3.4), (2.3, 1.8)], front, 0, 1, X)
    shell(
        p,
        "Hardware",
        [on(0.1) - front * 1.0, on(0.5) - front * 1.4, on(0.86) - front * 0.6],
        [(2.3, 1.4), (2.6, 2.4), (1.8, 1.2)],
        -front,
        0,
        1,
        X,
    )
    for s in (-1, 1):
        c = on(0.45)
        y, z = c.y, c.z
        f = plate(
            p,
            "Primary",
            s,
            3.45,
            [(y - 2.9, z - 4.6), (y + 0.2, z - 6.2), (y + 3.0, z - 1.4), (y + 3.8, z + 3.8), (y + 1.4, z + 6.0), (y - 2.2, z + 3.4)],
            0.95,
            0.3,
        )
        plate(p, "Accent", s, 4.3, [(y - 1.6, z - 2.6), (y - 0.2, z - 3.4), (y + 2.5, z + 2.8), (y + 1.1, z + 3.6)], 0.3, 0.08)
        for dy, dz in ((-2.0, -3.9), (2.5, -1.0), (2.9, 3.6), (-1.4, 3.0)):
            p.bolt(f, s * (y + dy), z + dz, 0.95, 0.38, "Detail")
        label(p, face((s * 4.45, y - 0.5, z + 1.2), Yv * s, way * -1, Xv * s), 1.7, 1.1, "Detail", 3, 7 + s)
        # A spare power cell behind the thigh, in two straps.
        a, b = on(0.24) - front * 3.6 + Xv * s * 1.7, on(0.66) - front * 3.6 + Xv * s * 1.7
        spun(p, "Accent", a, b, [(0, 0.5), (0.05, 1.15), (0.12, 1.35), (0.88, 1.35), (0.95, 1.15), (1, 0.5)], 20)
        for t in (0.25, 0.75):
            c_ = a.lerp(b, t)
            spun(p, "Hardware", c_ - way * 0.4, c_ + way * 0.4, [(0, 1.42), (0.2, 1.55), (0.8, 1.55), (1, 1.42)], 20)
        spun(p, "Detail", a - way * 0.8, a, [(0, 0.5), (0.5, 0.75), (1, 0.6)], 8)
        braid(p, [a - way * 0.8, a - way * 2.0 + Xv * s * 0.8, on(0.06) + Xv * s * 2.6 - front * 1.8], 0.26, "Hardware", "Hardware")
        # Forks down to the knee drum.
        k = KNEE
        f = plate(
            p,
            "Primary",
            s,
            2.85,
            [(k.y - 1.5, k.z - 0.2), (k.y + 1.5, k.z - 0.2), (k.y + 3.6, k.z + 4.4), (k.y + 1.4, k.z + 5.6), (k.y - 0.8, k.z + 3.0)],
            1.0,
            0.25,
        )
        p.bolt(f, s * (k.y + 1.6), k.z + 3.4, 1.0, 0.45, "Detail")
    # A whip antenna on the back.
    base = on(0.18) - front * 4.6
    spun(p, "Hardware", base + front * 1.6, base, [(0, 0.8), (1, 0.65)], 10)
    spun(p, "Detail", base, base + Vector((0, -1.6, 1.6)), [(0, 0.5), (0.7, 0.4), (1, 0.3)], 8)
    pipe(p, "Hardware", [base + Vector((0, -1.5, 1.5)), base + Vector((0, -2.9, 4.0))], 0.2, 6, 1)
    spun(p, "Accent", base + Vector((0, -2.9, 4.0)), base + Vector((0, -3.2, 4.7)), [(0, 0.3), (0.5, 0.42), (1, 0.2)], 8)
    # The bracket that carries the sensor ball: an arm above it and one below, out from the thigh.
    for dz in (BALL + 0.55, -BALL - 0.55):
        z = EYE.z + dz
        y = -8 * (21 - z) / 18
        pipe(p, "Detail", [(0, y + 1.0, z + 0.6), (0, EYE.y, z)], 0.85, 12, 1)
        spun(p, "Hardware", (0, EYE.y, z - 0.45), (0, EYE.y, z + 0.45), [(0, 1.5), (0.3, 1.8), (0.7, 1.8), (1, 1.5)], 20)
    joint(p, KNEE, 2.1, 4.6, "Accent")


def pod(p):
    """The sensor ball, built around its middle and looking forward."""
    r = BALL
    spun(
        p,
        "Secondary",
        (0, 0, -r),
        (0, 0, r),
        [(0, r * 0.45), (0.08, r * 0.7), (0.22, r * 0.93), (0.4, r), (0.6, r), (0.78, r * 0.93), (0.92, r * 0.7), (1, r * 0.45)],
        32,
    )
    for z in (-r * 0.78, r * 0.78):
        hoop(p, "Detail", -0.16, 0.16, r * 0.6, r * 0.82, 0.08, 28, Matrix.Translation((0, 0, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"))
    for s in (-1, 1):  # side bearings
        spun(p, "Hardware", (s * r * 0.85, 0, 0), (s * (r + 0.35), 0, 0), [(0, 1.5), (0.7, 1.45), (1, 1.1)], 20)
        spun(p, "Accent", (s * (r + 0.3), 0, 0), (s * (r + 0.6), 0, 0), [(0, 0.8), (1, 0.6)], 12)
    # The face: a flat plate with one big lens and two small ones.
    spun(p, "Hardware", (0, r * 0.6, 0), (0, r + 0.25, 0), [(0, r * 0.82), (0.8, r * 0.82), (1, r * 0.74)], 32)

    def lens(x, z, size, deep):
        a = Vector((x, r + 0.1, z))
        spun(
            p,
            "Detail",
            a,
            a + Yv * deep,
            [(0, size * 1.25), (0.7, size * 1.28), (1, size * 1.12), (0.98, size * 0.95), (0.3, size * 0.9)],
            28,
        )
        spun(p, "Glow", a + Yv * deep * 0.3, a + Yv * (deep * 0.3 + size * 0.34), [(0, size * 0.9), (0.6, size * 0.7), (1, size * 0.2)], 24)
        hoop(p, "Hardware", deep * 0.3 + size * 0.24, deep * 0.3 + size * 0.36, size * 0.42, size * 0.55, 0.03, 24, Matrix.Translation(a))

    lens(0, 0.55, 1.55, 0.9)
    lens(-1.15, -1.75, 0.55, 0.55)
    lens(1.15, -1.75, 0.55, 0.55)
    # A sun hood over the big lens.
    arc(
        p,
        "Primary",
        Matrix.Translation((0, r + 0.6, 0.55)) @ Matrix.Rotation(math.pi / 2, 4, "X"),
        2.05,
        2.45,
        math.radians(20),
        math.radians(160),
        -0.9,
        0.7,
        0.12,
        12,
        0.6,
    )


# The spring of the shin, from the knee down to the ankle, and of the foot, from the ankle to the toe.
SHIN_PATH = [(0, -8, 2.6), (0, -8.8, -3), (0, -7.0, -10), (0, -2.0, -15), (0, 3.6, -16.8)]


def shin(p):
    at = leaves(p, SHIN_PATH, [(2.4, 0.75, 0), (3.5, 0.7, 0), (3.6, 0.65, 0), (3.0, 0.75, 0)])
    leaves(p, SHIN_PATH, [(2.3, 0.45, 1.15), (3.0, 0.45, 1.15), (3.1, 0.42, 1.1), (2.7, 0.42, 1.0)], 0.04, 0.82, "Hardware")
    leaves(p, SHIN_PATH, [(2.2, 0.38, 1.95), (2.7, 0.38, 1.95), (2.6, 0.35, 1.8), (2.4, 0.3, 1.7)], 0.08, 0.58)
    for x in (-1.9, 1.9):  # bright laminate edges down the face of the blade
        leaves(p, SHIN_PATH, [(0.2, 0.12, -0.78), (0.24, 0.12, -0.74), (0.24, 0.12, -0.7), (0.2, 0.12, -0.8)], 0.06, 0.94, "Detail", x)
    for t, w, h, ch in ((0.1, 3.5, 2.1, "Primary"), (0.55, 4.0, 2.0, "Accent"), (0.93, 3.6, 1.5, "Primary")):
        c, way = at(t)
        clamp(p, c + Xv.cross(way).normalized() * 0.55, way, w, h, ch)
    # The knee socket: two cheeks from the drum down to the first clamp.
    for s in (-1, 1):
        f = plate(p, "Primary", s, 3.1, [(-9.9, -2.6), (-7.2, -2.6), (-6.2, 3.0), (-7.0, 4.6), (-9.0, 4.6), (-9.8, 3.0)], 0.75, 0.2)
        p.bolt(f, s * -8.3, -1.2, 0.75, 0.42, "Detail")
    # The gas strut in front, straight from the knee to the ankle, in a tan shroud.
    a, b = Vector((0, -5.8, 0.6)), Vector((0, 2.4, -14.6))
    d = (b - a).normalized()
    front = Vector((0, -d.z, d.y))
    front = front if front.y > 0 else -front
    mid = a.lerp(b, 0.55)
    spun(p, "Primary", a, mid, [(0, 0.9), (0.06, 1.55), (0.85, 1.55), (0.9, 1.9), (0.99, 1.9), (1, 0.9)], 24)
    spun(p, "Detail", mid, b, [(0, 0.85), (1, 0.85)], 16)
    for t in (0.14, 0.34):
        c = a.lerp(b, t)
        spun(p, "Accent", c - d * 0.35, c + d * 0.35, [(0, 1.62), (0.2, 1.8), (0.8, 1.8), (1, 1.62)], 24)
    for e, k in ((a, 1), (b, -1)):
        spun(p, "Hardware", e - d * k * 0.5, e + d * k * 0.9, [(0, 0.7), (0.3, 1.25), (0.8, 1.2), (1, 0.8)], 16)
        spun(p, "Detail", e - Xv * 2.2, e + Xv * 2.2, [(0, 0.45), (0.05, 0.6), (0.95, 0.6), (1, 0.45)], 12)
    for s in (-1, 1):
        braid(p, [(s * 1.2, -6.6, -1.0), (s * 2.7, -5.2, -4.6), (s * 2.4, -3.0, -10), (s * 1.4, 0.6, -13.4)], 0.28, "Hardware", "Hardware")
    # The trace screens: one on each side of the strut, with a calm green line.
    for s in (-1, 1):
        c = Vector((s * 4.05, -3.6, -4.8))
        screen = face(c, Yv * s, Zv, Xv * s)
        p.slab("Primary", screen, box(-2.9, -2.2, 2.9, 2.2, 0.8), 0.6, 0.18)
        p.slab("Hardware", screen @ Matrix.Translation((0, 0, 0.5)), box(-2.35, -1.65, 2.35, 1.65, 0.4), 0.2, 0.05)
        pts = [(-2.1, -0.4), (-1.3, -0.3), (-0.8, 0.2), (-0.3, 1.1), (0.2, 0.1), (0.7, -0.9), (1.2, -0.3), (2.1, -0.2)]
        pipe(p, "Glow", [screen @ Vector((u, v, 0.8)) for u, v in pts], 0.17, 6, 4)
        for x in (-2.55, 2.55):
            for y in (-1.8, 1.8):
                p.bolt(screen, x * 0.93, y * 0.93, 0.6, 0.24, "Detail")
        pipe(p, "Hardware", [(s * 2.0, -3.9, -4.8), (s * 4.1, -3.6, -4.8)], 0.7, 8, 1)


def foot(p):
    joint(p, ANKLE, 2.0, 4.4, "Accent")
    # The socket under the ankle drum that holds the blades.
    p.loft(
        "Primary",
        FLAT,
        [
            poly_at(-19.8, [(-3.6, 1.0), (3.6, 1.0), (3.6, 5.6), (-3.6, 5.6)]),
            poly_at(-18.2, [(-3.9, 0.8), (3.9, 0.8), (3.9, 6.6), (-3.9, 6.6)]),
            poly_at(-16.4, [(-2.6, 2.2), (2.6, 2.2), (2.6, 5.8), (-2.6, 5.8)]),
        ],
    )
    for s in (-1, 1):
        for y, z in ((2.0, -18.7), (5.2, -18.7)):
            spun(p, "Detail", (s * 3.8, y, z), (s * 4.4, y, z), [(0, 0.55), (1, 0.4)], 6)
        # One toe: a blade that curves down from the socket, forward along the floor and up at its tip.
        x = s * 2.45
        toe = [(0, 2.8, -18.6), (0, 1.6, -21.4), (0, 3.4, -23.3), (0, 6.8, -23.9), (0, 9.2, -22.9)]
        leaves(p, toe, [(1.75, 0.6, 0), (1.85, 0.55, 0), (1.8, 0.5, 0), (1.3, 0.3, 0)], 0, 1, "Secondary", x)
        leaves(p, toe, [(1.4, 0.3, -0.85), (1.4, 0.3, -0.85), (1.3, 0.28, -0.75), (1.0, 0.2, -0.5)], 0, 0.55, "Hardware", x)
        leaves(p, toe, [(0.2, 0.12, -0.65), (0.22, 0.12, -0.6), (0.22, 0.12, -0.55), (0.16, 0.1, -0.35)], 0.5, 0.97, "Detail", x)
        # The spike pad under the toe.
        p.slab("Accent", frame((x, 6.0, -25.0), Xv, Yv), box(-1.9, -2.6, 1.9, 2.6, 0.7), 0.75, 0.18)
        for i in range(3):
            for k in (-1.0, 1.0):
                c = Vector((x + k * 1.75, 4.4 + 1.6 * i, -24.55))
                spun(p, "Detail", c, c + Vector((k * 0.6, 0, -0.3)), [(0, 0.38), (1, 0.12)], 6)
        # The short heel leaf that steadies it, with its own pad.
        heel = [(0, 2.0, -18.4), (0, -1.6, -20.6), (0, -4.4, -23.6)]
        leaves(p, heel, [(1.3, 0.45, 0), (1.25, 0.4, 0), (1.2, 0.35, 0)], 0, 1, "Secondary", x)
        p.slab("Primary", frame((x, -5.0, -25.0), Xv, Yv), box(-1.7, -1.7, 1.7, 1.7, 0.7), 1.0, 0.25)
        spun(p, "Detail", (x, -4.6, -24.1), (x, -4.5, -23.3), [(0, 0.6), (1, 0.35)], 6)
    spun(p, "Detail", (-4.2, 2.4, -20.6), (4.2, 2.4, -20.6), [(0, 0.45), (0.05, 0.65), (0.95, 0.65), (1, 0.45)], 12)
    spun(p, "Accent", (-1.0, 2.4, -20.6), (1.0, 2.4, -20.6), [(0, 0.8), (0.3, 1.0), (0.7, 1.0), (1, 0.8)], 14)


def build():
    b = Remake("MilitaryReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.25, 0.5), Secondary=(0.55, 0.3), Accent=(0.2, 0.4), Hardware=(0.35, 0.5), Detail=(0.9, 0.25))
    thigh(b.node("thigh"))
    pod(b.node("pod", at=tuple(EYE)))
    shin(b.node("shin"))
    foot(b.node("foot"))
    return b
