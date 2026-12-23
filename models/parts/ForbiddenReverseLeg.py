"""ForbiddenReverseLeg, "Gravity's End" (Forbidden, set Event Horizon). Nothing joins thigh and shin but a black hole in the knee.

A pitch black ball with a tilted accretion disk and the light bent over its top, as the lensed disk of a black hole looks
(https://physicsworld.com/a/decoding-the-dark-arts-of-interstellars-black-hole/). The end of the thigh and the top of the shin are
torn toward it. A small world lives in the open thigh, two curved blades hold a stream in the shin, and a broad foot holds the
ground. y is forward, z is up. HIP (0, 0, 21), KNEE (0, -8, 3), ANKLE (0, 4, -17)."""

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "Forbidden"
# Near black violet armor, the torn pieces, violet, silver violet, the pitch black of the hole, and the light.
PAINTS = dict(Primary="#2b2546", Secondary="#3a3062", Accent="#7c4ae0", Hardware="#010102", Detail="#bcb4dc", Glow="#fff0fa")
GLOW = "#fff0fa"
PLAIN = 9000
MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Accent.Thigh": [("thigh", ("Accent",))],
    "Detail.Thigh": [("thigh", ("Detail", "Hardware"))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    # The group of torn pieces that moves.
    "Secondary.Thigh": [("torn", ("Secondary", "Primary", "Accent", "Detail", "Hardware"))],
    "Primary.Shin": [("shin", ("Primary", "Secondary", "Hardware"))],
    "Accent.Shin": [("shin", ("Accent",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Glow.Shin": [("shin", ("Glow",))],
    "Primary.Foot": [("foot", ("Primary", "Secondary", "Hardware"))],
    "Accent.Foot": [("foot", ("Accent",))],
    "Detail.Foot": [("foot", ("Detail",))],
}

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE = V((0, 0, 21.0)), V((0, -8, 3)), V((0, 4, -17))
# The middle of the hole, a little before the joint so that the ball stays in the block, and its radius.
HOLE, BALL = V((0, -6.3, 3.0)), 3.0
# The plane of the bent light: the way along it, and the way out of it.
ACROSS = V((math.cos(0.7), math.sin(0.7), 0))
NORMAL = V((math.sin(0.7), -math.cos(0.7), 0))


def mix_(a, b, t):
    t = min(max(t, 0.0), 1.0)
    return tuple(i + (j - i) * t for i, j in zip(a, b))


def steps(colors, t):
    t = min(max(t, 0.0), 0.999) * (len(colors) - 1)
    return mix_(colors[int(t)], colors[int(t) + 1], t - int(t))


HOT = [(1.0, 0.95, 0.82), (1.0, 0.68, 0.22), (1.0, 0.34, 0.08), (0.75, 0.18, 0.55), (0.45, 0.2, 1.0), (0.2, 0.06, 0.55)]


def colors_at(at):
    """How the light looks by day, at a point of the model."""
    x, y, z = at
    d = at - HOLE
    if z > 8.5 and y > -0.6:  # the world in the thigh
        if y < 0.15:  # the sky at its back: deep violet, with a warm horizon over the sea
            h = (z - 12.6) / 6.5
            c = steps([(1.0, 0.5, 0.2), (0.55, 0.14, 0.5), (0.16, 0.06, 0.4), (0.03, 0.02, 0.14)], h)
            return (0.95, 0.95, 1.0) if h > 0.35 and noise.noise(at * 4.3) > 0.55 else c
        if z < 13.0:  # the sea
            w = math.sin(z * 9 + x * 1.3 + 2 * noise.noise(at * 1.4))
            return mix_((0.02, 0.05, 0.22), (0.15, 0.55, 0.85), (w - 0.35) * 1.6)
        if x < -1.4 and y > 2.2:  # the lighthouse
            if z > 17.3:
                return (1.0, 0.86, 0.4)
            return (0.9, 0.1, 0.12) if int(z * 1.25) % 2 else (0.85, 0.82, 0.95)
        lit_ = int(z * 2.3) % 2 == 0 and int((x + 9) * 2.6) % 2 == 0
        return (1.0, 0.68, 0.24) if lit_ else (0.12, 0.07, 0.26)
    r = d.length
    if r < 3.01:  # the hole itself: neon without any light in it is the only pitch black
        return (0.0, 0.0, 0.0)
    if z > 5.0 and y < -0.6 and r > 4.35:  # the strings from the torn end
        return mix_((0.95, 0.85, 1.0), (0.4, 0.16, 0.95), (r - 4.35) / 2.2)
    if z < -0.6 and r > 4.2:  # the stream in the shin: violet with white cores that run up
        k = 0.5 + 0.5 * math.sin(z * 2.2 + x * 2.0 + 3 * noise.noise(at * 0.8))
        return steps([(0.18, 0.03, 0.55), (0.55, 0.22, 1.0), (0.95, 0.85, 1.0)], k * k)
    # the disk and the bent light: hot inside, violet outside, with streaks around
    wide = math.hypot(d.x / 1.9, d.y / 1.14)
    up = math.hypot(d.dot(ACROSS), d.z)
    if abs(d.dot(NORMAL)) < 0.85 and abs(up - 3.75) < 0.65 and abs(d.z - 0.5 * d.y - 0.27 * d.x) > 0.5:  # the bent light
        t = (up - 3.2) / 1.2
    else:
        t = (wide - 1.85) / 1.3
    ang = math.atan2(d.y * 1.9, d.x)
    streak = noise.noise(V((ang * 2.2, wide * 9.0, d.z * 0.7)))
    c = steps(HOT, t + streak * 0.22)
    return tuple(min(1.0, i * (0.95 + streak * 0.55)) for i in c)


def shade(at, _normal):
    paint = linear(GLOW)
    return tuple(min(1, a / b) for a, b in zip(linear(coded_neon(colors_at(V(at)))), paint))


SHADES = {"Glow.Thigh": shade, "Glow.Shin": shade}


def plate(p, ch, s, x, pts, depth=0.6, ch_=0.18):
    """A plate on one side (s), from `x` out, with a (y, z) outline."""
    if s > 0:
        place = frame((x, 0, 0), Yv, Zv)
    else:
        place = frame((-x, 0, 0), -Yv, Zv)
        pts = [(-y, z) for y, z in pts][::-1]
    p.slab(ch, place, pts, depth, ch_)
    return place


def edge(p, s, x, pts, r=0.14, ch="Detail", closed=True):
    q = [V((s * x, y, z)) for y, z in pts]
    pipe(p, ch, q + q[:1] if closed else q, r, 6, 1)


def shard_(p, ch, at, toward, long, wide, seed, trim="Accent"):
    """A torn piece of armor, stretched toward the hole: thick and jagged at its back, drawn out to a point."""
    d = random.Random(seed)
    at = V(at)
    t = (V(toward) - at).normalized()
    u = t.cross(Zv if abs(t.z) < 0.9 else Xv).normalized()
    u = (Matrix.Rotation(d.uniform(-1, 1), 3, t) @ u).normalized()
    v = t.cross(u)
    rings = []
    for q, k in ((-0.5, 0.55), (-0.32, 1.0), (0.05, 0.75), (0.5, 0.08)):
        c = at + t * long * q
        a, b = wide * k, wide * k * 0.34
        j = d.uniform(0.75, 1.15)
        rings.append([tuple(c + u * m * a * j + v * n * b) for m, n in ((-1, -0.5), (-0.4, -1), (1, -0.7), (0.8, 0.8), (-0.5, 1))])
    p.loft(ch, FLAT, rings)
    pipe(p, trim, [c + u * 0 + v * wide * 0.36 for c in (at - t * long * 0.3, at, at + t * long * 0.4)], wide * 0.09, 5, 1)
    pipe(p, "Detail", [rings[1][2], rings[2][2], rings[3][2]], wide * 0.08, 5, 1)


def joint(p, at, r, half, ch="Primary"):
    a, b = at - Xv * half, at + Xv * half
    spun(p, "Hardware", a, b, [(0, r * 0.75), (0.08, r), (0.25, r), (0.3, r * 0.8), (0.7, r * 0.8), (0.75, r), (0.92, r), (1, r * 0.75)])
    for e, s in ((a, -1), (b, 1)):
        spun(p, "Accent", e - Xv * s * 0.1, e + Xv * s * 0.35, [(0, r * 0.66), (0.6, r * 0.66), (1, r * 0.52)], 12)
        spun(p, "Detail", e + Xv * s * 0.3, e + Xv * s * 0.7, [(0, r * 0.32), (0.8, r * 0.3), (1, r * 0.18)], 8)
        boltring(p, e + Xv * s * 0.02, Yv, Zv * s, r * 0.84, 8, r * 0.09, 0.3, "Detail")


def thigh(p):
    # The mounting plate.
    p.slab("Primary", frame((0, 0, 23.6), Xv, Yv), box(-5.0, -4.6, 5.0, 4.6, 1.4), 1.3, 0.3)
    p.slab("Accent", frame((0, 0, 23.3), Xv, Yv), box(-5.2, -4.8, 5.2, 4.8, 1.5), 0.35, 0.1)
    for x in (-3.8, 3.8):
        for y in (-3.4, 0, 3.4):
            p.bolt(frame((x, y, 24.85), Xv, Yv), 0, 0, 0, 0.42, "Detail")
    joint(p, HIP, 2.7, 4.9)
    for s in (-1, 1):
        # The great side shells of the thigh, three layers.
        outer = [
            (3.2, 9.4),
            (4.6, 12.5),
            (4.4, 18.5),
            (2.4, 22.2),
            (-3.0, 22.0),
            (-5.4, 17.0),
            (-7.0, 12.0),
            (-5.6, 9.6),
            (-3.6, 11.0),
            (-2.4, 8.8),
            (-0.8, 10.8),
            (0.8, 8.4),
        ]
        plate(p, "Primary", s, 3.7, outer, 1.0, 0.3)
        edge(p, s, 4.7, outer, 0.2)
        mid = [(2.4, 12.2), (3.4, 14.0), (3.2, 18.0), (1.4, 20.4), (-2.2, 20.2), (-4.2, 16.4), (-4.8, 13.2), (-1.8, 12.8)]
        plate(p, "Accent", s, 4.55, mid, 0.3, 0.08)
        inner = [(1.6, 13.4), (2.5, 14.8), (2.3, 17.4), (0.8, 19.2), (-1.8, 19.0), (-3.3, 16.0), (-3.6, 14.2), (-1.2, 13.8)]
        f = plate(p, "Primary", s, 4.7, inner, 0.55, 0.2)
        edge(p, s, 5.28, inner, 0.11)
        for y, z in ((1.6, 14.6), (1.4, 18.0), (-1.6, 18.2), (-2.8, 15.0), (2.9, 11.3), (3.4, 20.0), (-4.6, 18.6), (-5.6, 11.4)):
            p.bolt(f, s * y, z, 0.55 if abs(y) < 2.9 else -0.1, 0.3, "Detail")
        # A round seal with the sign of the set: a ring around a black dot.
        c = V((s * 5.2, -0.5, 16.4))
        spun(p, "Detail", c, c + Xv * s * 0.45, [(0, 1.5), (0.6, 1.55), (1, 1.3), (0.9, 1.05), (0.3, 1.0)], 24)
        spun(p, "Hardware", c, c + Xv * s * 0.55, [(0, 0.95), (0.7, 0.8), (1, 0.45)], 20)
        for i in range(8):
            a = TAU * i / 8
            w = V((0, math.cos(a), math.sin(a)))
            pipe(
                p,
                "Detail",
                [c + Xv * s * 0.15 + w * 1.5, c + Xv * s * 0.1 + w * (2.5 if i % 2 == 0 else 1.95)],
                lambda t: 0.17 * (1 - t * 0.8),
                5,
                1,
            )
        # Silver ribs across the shell and vents above.
        for k, z in enumerate((21.0, 10.9)):
            pipe(p, "Detail", [(s * 4.8, -3.6 + k, z), (s * 5.0, 0, z + 0.3), (s * 4.8, 2.8 - k, z)], 0.16, 6, 3)
        for i in range(4):
            pipe(p, "Hardware", [(s * 4.85, -4.9 + i * 0.25, 13.6 + i * 0.85), (s * 4.85, -3.9 + i * 0.25, 14.1 + i * 0.85)], 0.24, 6, 1)
        # A hose from the hip into the torn end.
        braid(p, [(s * 3.0, -2.4, 21.0), (s * 3.4, -5.6, 17.0), (s * 2.9, -5.6, 12.6), (s * 2.2, -5.2, 11.2)], 0.34, "Accent", "Hardware")
    # The back of the thigh: a ridge of overlapping plates.
    for i in range(5):
        z, y = 19.6 - i * 2.05, -3.6 - i * 0.6
        p.slab(
            "Primary",
            face((0, y, z), Xv, (0, 0.28, 1), (0, -1, 0.25)),
            [(-3.6, -0.9), (0, -1.6), (3.6, -0.9), (3.2, 1.1), (-3.2, 1.1)],
            0.75,
            0.2,
        )
        pipe(p, "Detail", [(-3.5, y - 0.8, z - 0.8), (0, y - 0.85, z - 1.5), (3.5, y - 0.8, z - 0.8)], 0.13, 5, 1)
        spun(p, "Accent", (0, y - 0.6, z), (0, y - 1.15, z - 0.1), [(0, 0.55), (0.6, 0.5), (1, 0.2)], 8)
    # The window at the front, onto the small world.
    y = 3.4
    loop_ = [(-4.3, 9.6), (4.3, 9.6), (5.0, 11.0), (5.0, 18.6), (3.2, 20.8), (-3.2, 20.8), (-5.0, 18.6), (-5.0, 11.0)]
    for i, (a, b) in enumerate(zip(loop_, loop_[1:] + loop_[:1])):
        pipe(p, "Primary", [(a[0], y - 0.4, a[1]), (b[0], y - 0.4, b[1])], 0.5, 8, 1)
        pipe(
            p,
            "Detail",
            [(a[0] * 0.92, y + 0.2, 14.8 + (a[1] - 14.8) * 0.92), (b[0] * 0.92, y + 0.2, 14.8 + (b[1] - 14.8) * 0.92)],
            0.17,
            6,
            1,
        )
        spun(p, "Detail", (a[0], y - 0.3, a[1]), (a[0], y + 0.45, a[1]), [(0, 0.55), (0.7, 0.5), (1, 0.25)], 8)
    p.slab("Primary", face((0, -0.5, 14.8), Xv, Zv, Yv), [(x, z - 14.8) for x, z in loop_], 0.3, 0.08)
    for s in (-1, 1):  # walls of the niche
        p.slab(
            "Primary",
            frame((s * 4.75, 0, 0), Yv * s, Zv),
            [
                (min(s * -0.4, s * 3.0), 10.2),
                (max(s * -0.4, s * 3.0), 10.2),
                (max(s * -0.4, s * 3.0), 17.8),
                (min(s * -0.4, s * 3.0), 17.8),
            ],
            0.35,
            0.08,
        )
    # The sky, as rows so that its colors can change.
    for i in range(18):
        z0, z1 = 10.0 + i * 0.58, 10.0 + (i + 1) * 0.58
        half = 4.7 if z1 < 18.4 else 4.7 - (z1 - 18.4) * 0.8
        for k in range(14):
            a, b = -half + k * half / 7, -half + (k + 1) * half / 7
            p.loft("Glow", FLAT, [[(a, yy, z0), (b, yy, z0), (b, yy, z1), (a, yy, z1)] for yy in (-0.15, 0.0)])
    # The sea: waves that rise toward the back.
    for i in range(7):
        yy = 0.35 + i * 0.42
        z = 12.7 - i * 0.36
        pipe(p, "Glow", [(x * 0.62, yy + 0.8, z + 0.16 * math.sin(x * 1.7 + i * 2)) for x in range(-7, 8)], 0.3, 6, 2)
    p.slab("Primary", frame((0, 0, 9.9), Xv, Yv), box(-4.5, -0.2, 4.5, 4.2, 0.3), 0.5, 0.1)

    # Towers that bend toward the hole, the more the higher they are.
    def tower(x, yy, z0, high, w, lean, roof=True):
        rings = []
        for i in range(9):
            t = i / 8
            c = V((x + lean * t * t * 1.6, yy, z0 + high * t - abs(lean) * t * t * 0.6))
            k = w * (1 - 0.25 * t)
            rings.append([tuple(c + V((a * k, b * k, 0))) for a, b in ((-1, -0.7), (1, -0.7), (1, 0.7), (-1, 0.7))])
        p.loft("Glow", FLAT, rings)
        top = sum((V(q) for q in rings[-1]), V()) / 4
        if roof:
            spun(p, "Accent", top, top + V((lean * 0.55, 0, 0.7)), [(0, w * 1.15), (0.3, w * 0.75), (1, 0.06)], 6)

    tower(0.0, 1.6, 11.8, 5.8, 0.6, 0.3)
    tower(1.7, 2.4, 11.2, 4.4, 0.7, 0.6)
    tower(3.2, 1.4, 11.4, 6.2, 0.55, 0.35)
    tower(0.8, 3.5, 10.4, 3.0, 0.55, 0.8)
    tower(3.2, 3.6, 10.2, 3.6, 0.5, 0.5)
    tower(-2.9, 3.0, 11.0, 6.2, 0.75, 0.3, False)  # the lighthouse
    spun(p, "Detail", (-2.35, 3.0, 17.0), (-2.3, 3.0, 17.4), [(0, 0.8), (1, 0.75)], 10)
    spun(p, "Glow", (-2.3, 3.0, 17.4), (-2.2, 3.0, 18.5), [(0, 0.65), (0.7, 0.65), (1, 0.4)], 10)
    spun(p, "Accent", (-2.2, 3.0, 18.5), (-1.9, 3.0, 19.8), [(0, 0.95), (1, 0.05)], 10)
    for x, z, k in ((-2.5, 10.9, 1.2), (1.9, 10.5, 1.0), (-0.6, 10.6, 0.8)):
        shard_(p, "Primary", (x, 2.2, z), (x, 2.2, z - 3), k, k * 0.8, int(z * 10))

    # The torn end: armor that breaks into bigger, then smaller pieces that lean into the hole.
    for i, (x, y_, z, long, w) in enumerate(
        (
            (-3.5, -3.6, 9.2, 4.6, 2.3),
            (3.6, -4.0, 9.4, 4.4, 2.2),
            (0.2, -2.8, 8.6, 4.2, 2.1),
            (-1.9, -5.8, 9.2, 3.4, 1.6),
            (2.2, -6.4, 8.8, 3.0, 1.4),
            (-4.2, -6.4, 7.0, 2.0, 0.9),
            (0.2, -5.0, 6.8, 1.8, 0.8),
        )
    ):
        shard_(p, "Primary", (x, y_, z), HOLE, long, w, i + 3)
    # Strings of light from the torn end into the hole, so that nothing hangs free.
    for x, y_, z in ((-3.6, -4.0, 9.6), (3.7, -4.4, 9.8), (0.4, -3.2, 9.4), (-1.9, -5.8, 9.8), (2.2, -6.2, 9.4)):
        a = V((x, y_, z))
        end = HOLE + (a - HOLE).normalized() * 2.6
        pipe(p, "Glow", [a, a.lerp(end, 0.55) + V((x * 0.12, -0.3, 0)), end], lambda t: 0.17 * (1 - t * 0.6), 6, 5)


def torn(p):
    """The loose pieces that drift in the gap."""
    for i, (x, y, z, long, w) in enumerate(
        (
            (-4.6, -5.6, 8.0, 2.4, 0.9),
            (4.5, -6.4, 7.2, 2.0, 0.8),
            (-2.4, -8.0, 7.6, 1.5, 0.6),
            (2.9, -4.2, 6.6, 1.4, 0.55),
            (1.0, -8.4, 7.3, 1.0, 0.4),
        )
    ):
        shard_(p, "Secondary", (x, y, z), HOLE, long, w, 40 + i)


def shin(p):
    # The hole.
    spun(
        p,
        "Glow",
        HOLE - Zv * BALL,
        HOLE + Zv * BALL,
        [(0.5 - 0.5 * math.cos(math.pi * i / 20), max(0.02, BALL * math.sin(math.pi * i / 20))) for i in range(21)],
        48,
    )
    # The accretion disk: separate bands with dark gaps, tilted, so that it crosses in front of the ball.
    tilt = lambda x, y, a: 0.5 * y + 0.27 * x
    for k, (w0, w1, high) in enumerate(((1.8, 2.3, 0.55), (2.36, 2.66, 0.4), (2.72, 2.92, 0.3), (2.97, 3.08, 0.2), (3.13, 3.18, 0.16))):
        rings = []
        for i in range(120):
            a = TAU * i / 120
            out = []
            for w, dz in ((w0, -high / 2), (w1, -high / 3), (w1, high / 3), (w0, high / 2), ((w0 + w1) / 2, high * 0.62)):
                x, y = 1.9 * w * math.cos(a), 1.14 * w * math.sin(a)
                out.append(tuple(HOLE + V((x, y, tilt(x, y, a) + dz))))
            rings.append(out)
        p.loft("Glow", FLAT, rings + rings[:1], False)
    for i in range(16):  # clumps that ride on the disk
        a = TAU * i / 16 + 0.2
        w = 2.1 + 0.8 * ((i * 7) % 5) / 5
        pts = [V((1.9 * w * math.cos(a + d), 1.14 * w * math.sin(a + d), 0)) for d in (0, 0.14, 0.28, 0.42)]
        pipe(
            p,
            "Glow",
            [HOLE + q + V((0, 0, tilt(q.x, q.y, a) + 0.14)) for q in pts],
            lambda t: 0.17 * math.sin(math.pi * (0.1 + 0.8 * t)),
            5,
            2,
        )

    # The light bent over the top, and under it: rings that stand up, turned so that they read from the back and the side.
    for dy in (0.0,):
        for rr_, r, a0, a1 in ((3.45, 0.5, -0.15, math.pi + 0.15), (4.1, 0.2, 0.1, math.pi - 0.1), (3.3, 0.2, math.pi + 0.35, TAU - 0.35)):
            pts = []
            for i in range(61):
                a = a0 + (a1 - a0) * i / 60
                pts.append(HOLE + ACROSS * (rr_ * math.cos(a)) + NORMAL * dy + Zv * (rr_ * math.sin(a)))
            pipe(p, "Glow", pts, lambda t, r=r: r * (0.3 + 0.7 * math.sin(math.pi * t) ** 0.5), 8, 1)

    # Two long curved blades, in front and behind.
    paths = (
        ([(-5.2, -1.6), (-1.7, -4.2), (1.5, -8.2), (4.4, -12.4), (5.5, -16.4)], (0.5, 1.2, 1.55, 1.45, 1.0), 1),
        ([(-9.0, -1.4), (-8.2, -5.0), (-5.6, -9.4), (-1.6, -13.4), (2.3, -16.8)], (0.4, 0.9, 1.15, 1.1, 0.9), -1),
    )
    for path, deep, front in paths:
        line = curve([V((0, y, z)) for y, z in path], 10)
        n = len(line) - 1

        def frame_at(i):
            t = (line[min(i + 1, n)] - line[max(i - 1, 0)]).normalized()
            o = Xv.cross(t).normalized()
            if o.y * front < 0:
                o = -o
            u = i / n * (len(deep) - 1)
            j = min(int(u), len(deep) - 2)
            return line[i], o, deep[j] + (deep[j + 1] - deep[j]) * (u - j)

        for ch, wide, a, b, lo, hi in (
            ("Primary", 2.5, -0.55, 0.55, 0.0, 1.0),
            ("Primary", 1.55, 0.5, 1.0, 0.12, 0.9),
            ("Accent", 0.7, 0.95, 1.18, 0.2, 0.82),
        ):
            rings = []
            for i in range(int(n * lo), int(n * hi) + 1):
                c, o, d = frame_at(i)
                w = wide * min(1.0, 0.45 + (i / n) * 2.0)
                rings.append(
                    [
                        tuple(c + Xv * x + o * m * d)
                        for x, m in ((-w * 0.8, a), (w * 0.8, a), (w, (a + b) / 2), (w * 0.55, b), (-w * 0.55, b), (-w, (a + b) / 2))
                    ]
                )
            p.loft(ch, FLAT, rings)
        for x in (-2.45, 2.45):  # silver edges
            pipe(p, "Detail", [frame_at(i)[0] + Xv * x * min(1.0, 0.45 + i / n * 2.0) for i in range(0, n + 1, 2)], 0.2, 6, 1)
        for x in (-1.0, 1.0):
            pipe(
                p,
                "Detail",
                [c + o * d * 0.98 + Xv * x for c, o, d in (frame_at(i) for i in range(int(n * 0.12), int(n * 0.9), 2))],
                0.11,
                5,
                1,
            )
        for t in (0.3, 0.52, 0.74):
            c, o, d = frame_at(int(n * t))
            for x in (-1.9, 1.9):
                spun(p, "Detail", c + Xv * x + o * d * 0.2, c + Xv * x + o * (d * 0.75 + 0.1), [(0, 0.42), (0.7, 0.38), (1, 0.18)], 8)
        # The top of each blade is torn too: splinters that rise into the hole.
        c, o, d = frame_at(0)
        for i, (dx, dz, long, w) in enumerate(((-1.3, 0.8, 2.4, 0.8), (1.4, 0.5, 2.0, 0.7), (0.1, 1.6, 1.3, 0.45))):
            shard_(p, "Primary", c + V((dx, 0, dz - 0.2)), HOLE, long, w, 60 + i + front)
    # Silver struts that hold the blades apart, each with a violet collar.
    for a, b in (((0, 0.2, -7.0), (0, -6.4, -8.0)), ((0, 3.6, -11.8), (0, -3.4, -11.4)), ((0, 5.0, -15.2), (0, 0.6, -15.2))):
        for x in (-1.75, 1.75):
            a_, b_ = V(a) + Xv * x, V(b) + Xv * x
            pipe(p, "Detail", [a_, b_], 0.27, 8, 1)
            m = a_.lerp(b_, 0.5)
            w = (b_ - a_).normalized()
            spun(p, "Accent", m - w * 0.45, m + w * 0.45, [(0, 0.4), (0.25, 0.62), (0.75, 0.62), (1, 0.4)], 10)
    # The stream that is drawn up into the hole: three strands, wide below and thin on top.
    spine = [V(q) for q in ((0, 1.8, -16.2), (0, -0.6, -12.6), (0, -3.6, -8.6), (0, -5.8, -4.6), (0, -6.9, 0.4))]
    line = curve(spine, 16)
    for k in range(3):
        pts = []
        for i, c in enumerate(line):
            t = i / (len(line) - 1)
            a = TAU * (k / 3 + t * 2.2)
            rad = 1.5 * (1 - t) + 0.25
            pts.append(c + V((math.cos(a) * rad, math.sin(a) * rad * 0.8, 0)))
        pipe(p, "Glow", pts, lambda t: 0.42 * (1 - t * 0.55), 7, 1)
    for i in range(9):  # drops on the way up
        c = line[int((len(line) - 1) * (0.08 + 0.1 * i))]
        at = c + V((2.1 * math.sin(i * 2.4) * (1 - i / 11), 0, 0))
        shard_(p, "Accent", at, c + Zv * 3, 1.1 - i * 0.07, 0.3 - i * 0.018, 80 + i, "Accent")


def foot(p):
    joint(p, ANKLE, 2.3, 4.3)
    # The ankle block that stands on the sole.
    p.loft(
        "Primary",
        FLAT,
        [
            poly_at(-23.2, [(-3.9, -0.4), (3.9, -0.4), (3.9, 8.0), (-3.9, 8.0)]),
            poly_at(-20.6, [(-3.4, 0.8), (3.4, 0.8), (3.4, 6.8), (-3.4, 6.8)]),
            poly_at(-18.2, [(-2.6, 2.2), (2.6, 2.2), (2.6, 5.8), (-2.6, 5.8)]),
        ],
    )
    # The sole.
    sole = [(-4.4, -3.6), (4.4, -3.6), (5.6, -1.6), (5.6, 6.0), (3.6, 7.6), (-3.6, 7.6), (-5.6, 6.0), (-5.6, -1.6)]
    p.slab("Primary", frame((0, 0, -25.0), Xv, Yv), sole, 1.9, 0.4)
    pipe(p, "Detail", [(x, y, -23.2) for x, y in sole + sole[:1]], 0.24, 6, 1)
    pipe(p, "Accent", [(x * 1.02, y * 1.0, -24.2) for x, y in sole + sole[:1]], 0.17, 6, 1)
    for x in (-3.7, 0.0, 3.7):  # toes
        p.loft(
            "Primary",
            FLAT,
            [
                [(x - w, y, -25.0), (x + w, y, -25.0), (x + w, y, -25.0 + h), (x, y, -25.0 + h + 0.4), (x - w, y, -25.0 + h)]
                for y, w, h in ((6.8, 1.6, 2.4), (8.6, 1.45, 1.8), (10.0, 0.7, 0.5))
            ],
        )
        pipe(p, "Detail", [(x, 6.8, -22.1), (x, 8.6, -22.7), (x, 9.9, -24.0)], 0.22, 6, 3)
        for s in (-1, 1):
            p.bolt(frame((x + s * 0.8, 7.6, -22.6), Xv, Yv), 0, 0, 0, 0.3, "Detail")
    for x in (-2.8, 2.8):  # heel spurs
        p.horn("Primary", [(x, -2.6, -22.6), (x, -6.0, -23.2), (x, -8.2, -24.7)], [1.3, 0.95, 0.15], 6)
        pipe(p, "Detail", [(x, -2.8, -21.6), (x, -5.9, -22.3), (x, -8.0, -24.2)], 0.18, 5, 3)
    for s in (-1, 1):
        cheek = [(-0.4, -23.2), (8.0, -23.2), (6.6, -19.8), (4.8, -18.8), (1.8, -19.6)]
        f = plate(p, "Primary", s, 3.9, cheek, 0.8, 0.22)
        edge(p, s, 4.72, cheek, 0.14)
        plate(p, "Accent", s, 4.65, [(1.6, -22.4), (5.8, -22.4), (4.4, -20.6), (2.8, -20.8)], 0.25, 0.07)
        for y in (0.6, 6.8):
            p.bolt(f, s * y, -22.4, 0.8, 0.36, "Detail")
        p.piston((s * 3.0, -2.4, -22.8), (s * 3.0, 2.4, -18.0), 0.6)
    for i in range(3):
        p.slab(
            "Primary",
            face((0, 6.9 - i * 0.55, -21.9 + i * 1.3), Xv, (0, -0.4, 1), (0, 1, 0.4)),
            box(-3.0 + i * 0.3, -0.6, 3.0 - i * 0.3, 0.6, 0.3),
            0.6,
            0.15,
        )
        spun(p, "Detail", (0, 7.4 - i * 0.55, -21.9 + i * 1.3), (0, 8.0 - i * 0.55, -21.65 + i * 1.3), [(0, 0.45), (1, 0.2)], 8)
    # Pieces of cracked ground that are pulled up, each on a thin string of violet.
    for i, (x, y, z, k) in enumerate(((-4.3, 8.2, -21.6, 1.0), (4.3, 8.5, -20.8, 0.85), (-4.3, -4.8, -21.2, 0.9), (4.3, -5.4, -22.0, 1.1))):
        p.boulder("Primary", (x, y, z), (1.5 * k, 1.7 * k, 1.1 * k))
        p.slab("Detail", frame((x, y, z + 0.5 * k), Xv, Yv), box(-0.5 * k, -0.6 * k, 0.5 * k, 0.6 * k, 0.2), 0.3, 0.08)
        pipe(p, "Accent", [(x * 0.8, y * 0.85, -24.0), (x, y, z - 0.3 * k)], lambda t: 0.45 * (1 - t * 0.4), 6, 1)


def build():
    b = Remake("ForbiddenReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.55, 0.32), Secondary=(0.55, 0.35), Accent=(0.5, 0.3), Hardware=(0.0, 1.0), Detail=(0.9, 0.22))
    thigh(b.node("thigh"))
    torn(b.node("torn"))
    shin(b.node("shin", soft=0.05))
    foot(b.node("foot"))
    return b
