"""Forbidden hover pad, "Weightless Void" (set: Event Horizon). A black hole lies flat under the mech, and a small sea with four
rocky islands and a striped lighthouse hangs head-down over it. The sea's waterfalls bend into the hole, the lighthouse shines
into it, and the accretion disc turns slowly around the black heart. A dark, ornate ring with violet clamps holds it all."""

from kit.remake import *  # noqa: F403

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#0c8d97",
    Foam="#b9f2ee",
    Rock="#72597f",
    Copper="#3f9c55",
    Ivory="#eee6d6",
    Red="#c92f48",
    Accent="#8d52f2",
    Gold="#dba64d",
    Hardware="#2c2240",
    Detail="#9a8fb8",
)
MESHES = {
    "Glow.HaloA": [("disc*", ("Glow",))],
    "Glow": [("*", ("Glow",))],
    "Primary": [("*", ("Primary", "Foam"))],
    "Secondary": [("*", ("Rock", "Copper", "Ivory", "Red"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware", "Detail"))],
}
GLOW = "#ffffff"
PLAIN = 9000

# The black hole: its height, the size of the black ball, and where the disc starts and ends.
EYE, BALL, IN, OUT = -1.1, 2.45, 3.05, 6.0
# Where the islands hang, around the axis. The first one carries the lighthouse.
ISLANDS = (0.2, 1.72, 3.3, 4.88)
# How far from the axis the islands and the lighthouse hang.
AT = 7.7


def pol(a, r, z):
    return Vector((math.cos(a) * r, math.sin(a) * r, z))


def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0), 1)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def glow_color(at):
    """What a glowing point shows: black inside the ball, gold-white at the rim of the hole, then magenta and violet, and warm
    lamps out on the islands."""
    r, z = math.hypot(at[0], at[1]), at[2]
    if (Vector(at) - Vector((0, 0, EYE))).length < BALL + 0.05:
        return (0.0, 0.0, 0.0)
    if r > 6.3:
        return (1.0, 0.68, 0.22) if z < -0.6 else (0.72, 0.42, 1.0)
    if r < 2.95:
        return (1.0, 0.93, 0.74)
    swirl = math.atan2(at[1], at[0]) - 3.1 * math.log(max(r, 1) / IN)
    streak = 0.78 + 0.34 * math.sin(swirl * 16) * math.sin(r * 5.3) + 0.12 * math.sin(swirl * 40)
    color = mix((1.0, 0.85, 0.48), (0.95, 0.17, 0.72), smooth(3.35, 4.25, r))
    color = mix(color, (0.42, 0.18, 0.98), smooth(4.3, 5.5, r))
    if z > EYE + 0.35:  # the dim disc behind the vanes
        streak *= 0.3
    return tuple(min(1, c * streak) for c in color)


def shade(at, _normal):
    color = glow_color(at)
    if not any(color):
        return (0.0, 0.0, 0.0)
    return lit(GLOW, lambda _: ([(0, 0, 0), color], 1.0))(at, _normal)


SHADES = {"Glow": shade}


def ribbon(q, ch, points, widths, thick, side):
    """A flat band through points. `side(i)` is the way across it there."""
    rings = []
    for i, c in enumerate(points):
        along_ = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized()
        u = side(i)
        u = (u - along_ * u.dot(along_)).normalized()
        v = along_.cross(u)
        w, t = widths[i] / 2, thick / 2
        rings.append([tuple(c + u * x + v * y) for x, y in ((-w, 0), (-w * 0.6, -t), (w * 0.6, -t), (w, 0), (w * 0.6, t), (-w * 0.6, t))])
    q.loft(ch, FLAT, rings)


def ring_(q, ch, z0, z1, r0, r1, sides=48, c=0.14):
    q.turned(ch, (0, 0, z0), (0, 0, z1), ring(r0, r1, z1 - z0, min(c, (z1 - z0) / 3)), sides)


# The hole.


def hole(b):
    q = b.node("hole", soft=0)
    q.ball("Glow", (0, 0, EYE), BALL, 32)
    # The bright rim: a slightly bigger ball turned inside out, open at the top where the spindle goes in. Only its far side is
    # drawn, so from every direction it shows as a thin ring of light around the black.
    rim = b.node("keeprim", soft=0)
    rim.keeps = 0.0
    shells = []
    for i in range(15):
        lat = -math.pi / 2 + 0.02 + math.pi * 0.82 * i / 14
        shells.append([tuple(pol(TAU * k / 32, math.cos(lat) * (BALL + 0.19), EYE + math.sin(lat) * (BALL + 0.19))) for k in range(32)])
    # Face by face, because `loft` would close it from the top back to the bottom, right through the black ball.
    bm = rim.mesh["Glow"]
    made = [[bm.verts.new(p) for p in shell_] for shell_ in shells]
    for low, high in zip(made, made[1:]):
        for k in range(32):
            bm.faces.new((low[k], low[(k + 1) % 32], high[(k + 1) % 32], high[k]))
    inside_out(rim)
    # the photon ring: one thin bright hoop, and a fainter one just outside it
    for r, t, z in ((2.76, 0.12, EYE), (2.98, 0.045, EYE - 0.06)):
        pipe(q, "Glow", [pol(TAU * i / 64, r, z) for i in range(65)], t, 8, 1)
    # the dim disc behind the turning vanes: broad spiral smears
    for k in range(12):
        pts = []
        for i in range(10):
            s = i / 9
            pts.append(pol(TAU * k / 12 + 1.9 * s, IN + 0.15 + (OUT - 0.6 - IN) * s, EYE + 0.55))
        ribbon(
            q,
            "Glow",
            pts,
            [0.35 + 0.75 * math.sin(math.pi * (i + 0.6) / 10) for i in range(10)],
            0.08,
            lambda i, p=pts: Vector((p[i].x, p[i].y, 0)),
        )


def inside_out(part):
    """Turns a part's faces inward once the kit is done with it, which would turn them out again before."""
    finish = part.finish

    def turned():
        made, gone = finish()
        for o in made:
            o.data.flip_normals()
        return made, gone

    part.finish = turned


def disc(b):
    """The accretion disc: eight curved vanes, pitched like the blades of a rotor, so that they push down as they turn."""
    q = b.node("disc", soft=0)
    steps = 16
    for k in range(8):
        for lane, (lead, wide, lift) in enumerate(((0.0, 1.0, 0.0), (0.42, 0.34, 0.3))):
            pts, widths = [], []
            for i in range(steps):
                s = i / (steps - 1)
                r = IN + 0.05 + (OUT - 0.12 - IN - lane * 0.5) * s
                pts.append(pol(TAU * k / 8 + lead + 1.75 * s**0.85, r, EYE - 0.02 + lift + 0.12 * s))
                widths.append(wide * (0.35 + 1.25 * math.sin(math.pi * min(0.95, s * 0.85 + 0.1))) * (1 - 0.55 * s**3))

            def tilt(i, p=pts):
                out = Vector((p[i].x, p[i].y, 0)).normalized()
                return out + Vector((0, 0, -0.3 - 0.55 * (i / (len(p) - 1))))

            ribbon(q, "Glow", pts, widths, 0.16, tilt)
    # a flat ring of the hottest light at the inner edge, in the same mesh so that it turns with the vanes
    q.turned("Glow", (0, 0, EYE - 0.14), (0, 0, EYE), ring(3.15, 3.45, 0.14, 0.04), 56)


# The hanging sea.


def wave(a, r):
    return 0.2 * math.sin(a * 16 + r * 2.1) + 0.12 * math.sin(a * 7 - r * 3.3)


def sea(b):
    p = b.main
    rings = []
    for i in range(128):
        a = TAU * i / 128
        out = 8.2 + 0.16 * math.sin(a * 16 + 1.2)
        ring__ = [(6.15, 1.95), (6.4, 2.3), (8.1, 2.3), (out + 0.15, 1.85), (out, 1.35 + wave(a, 8.3))]
        ring__ += [(r, 1.25 + wave(a, r)) for r in (7.7, 7.2, 6.8, 6.45)]
        rings.append([tuple(pol(a, r, z)) for r, z in ring__])
    rings.append(rings[0])
    p.loft("Primary", FLAT, rings, caps=False)
    # wave crests on the underside: short pale arcs that ride the swell
    d = random.Random(4)
    for r, n, turn in ((6.5, 15, 0.0), (7.2, 18, 0.2), (7.9, 21, 0.05)):
        for k in range(n):
            a0 = TAU * k / n + turn + d.uniform(-0.05, 0.05)
            span = d.uniform(0.5, 0.75) * TAU / n
            pts = []
            for i in range(9):
                a = a0 + span * i / 8
                rr = r + 0.28 * math.sin(math.pi * i / 8)
                pts.append(pol(a, rr, 1.2 + wave(a, rr)))
            pipe(p, "Foam", pts, lambda t: 0.02 + 0.11 * math.sin(math.pi * t), 6, 1)
    # breakers that curl over the outer rim, so that the sea shows from the side
    for k in range(24):
        a = TAU * k / 24 + 0.04
        t = Vector((-math.sin(a), math.cos(a), 0))
        pts = [pol(a, 8.15, 1.95), pol(a + 0.05, 8.65, 1.55), pol(a + 0.1, 8.8, 1.0), pol(a + 0.14, 8.55, 0.65), pol(a + 0.17, 8.3, 0.85)]
        ribbon(p, "Primary", pts, [0.9, 1.0, 0.8, 0.5, 0.1], 0.2, lambda i, t=t: t)
        pipe(p, "Foam", [q + t * 0.34 for q in pts[1:]], lambda s: 0.12 * (1 - s) + 0.04, 6, 3)


def falls(b):
    """Water that leaves the sea and bends into the hole, between the islands."""
    p = b.main
    d = random.Random(11)
    for k in range(len(ISLANDS)):
        mid = (ISLANDS[k] + ISLANDS[(k + 1) % 4] + (TAU if k == 3 else 0)) / 2
        for j, (off, wide) in enumerate(((-0.17, 0.5), (0.02, 1.0), (0.2, 0.42))):
            a = mid + off + d.uniform(-0.03, 0.03)
            path = [(6.35, 1.4, 0), (5.7, 1.15, 0.05), (4.9, 0.5, 0.16), (4.1, -0.2, 0.34), (3.55, -0.65, 0.55), (3.05, -1.0, 0.82)]
            pts = curve([pol(a + turn, r, z) for r, z, turn in path], 3)
            n = len(pts)
            across_ = [Vector((-math.sin(a), math.cos(a), 0))] * n
            ribbon(p, "Primary", pts, [wide * (1 - 0.85 * i / n) for i in range(n)], 0.09, lambda i, u=across_: u[i])
            for side in (-0.3, 0.3) if j == 1 else (0.0,):
                pipe(
                    p,
                    "Foam",
                    [q + across_[i] * side * wide * (1 - 0.85 * i / n) + Vector((0, 0, -0.08)) for i, q in enumerate(pts)],
                    lambda t: 0.09 * (1 - t) + 0.02,
                    5,
                    1,
                )


# The islands. They hang head-down: rock against the sea, the land below it, and everything on the land points down.


def crag(q, ch, at, rings, seed, sides=13):
    d = random.Random(seed)
    jag = [1 + d.uniform(-0.2, 0.2) for _ in range(sides)]
    made = []
    for n, (z, rx, ry, turn) in enumerate(rings):
        e = math.atan2(at[1], at[0])
        out, t = Vector((math.cos(e), math.sin(e), 0)), Vector((-math.sin(e), math.cos(e), 0))
        ring__ = []
        for i in range(sides):
            a = TAU * i / sides + turn
            j = jag[(i + n * 3) % sides]
            v = Vector((at[0], at[1], z + d.uniform(-0.1, 0.1))) + out * (math.cos(a) * rx * j) + t * (math.sin(a) * ry * j)
            r = math.hypot(v.x, v.y)
            if r > 9.93:
                v.x, v.y = v.x * 9.93 / r, v.y * 9.93 / r
            ring__.append(tuple(v))
        made.append(ring__)
    q.loft(ch, FLAT, made)


def tree(q, at, h):
    """A fir that grows downward."""
    at = Vector(at)
    spun(q, "Rock", at, at - Vector((0, 0, h * 0.3)), [(0, h * 0.1), (1, h * 0.08)], 6)
    for i, (z, r, long) in enumerate(((0.2, 0.34, 0.4), (0.44, 0.27, 0.36), (0.66, 0.2, 0.34))):
        spun(
            q,
            "Copper",
            at - Vector((0, 0, h * z)),
            at - Vector((0, 0, h * (z + long))),
            [(0, h * r * 0.5), (0.12, h * r), (0.3, h * r * 0.8), (1, 0.03)],
            9,
        )


def house(q, lamps, at, a, w, h):
    """A cottage that hangs from the land: white walls, a red roof that points down, and lit windows."""
    at = Vector(at)
    u, v = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    wall = [
        tuple(at + u * x * w + v * y * w * 0.75 + Vector((0, 0, z)))
        for z in (0.1, -h)
        for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))
    ]
    q.loft("Ivory", FLAT, [wall[:4], wall[4:]])
    roof = []
    for x in (-0.62, 0.62):
        roof.append(
            [tuple(at + u * x * w + v * y * w + Vector((0, 0, z))) for y, z in ((-0.52, -h + 0.04), (0.52, -h + 0.04), (0, -h - w * 0.55))]
        )
    q.loft("Red", FLAT, roof)
    for side in (-1, 1):
        for x in (-0.22, 0.22):
            f = face(at + u * x * w + v * side * w * 0.39 + Vector((0, 0, -h * 0.55)), u, Z, v * side)
            lamps.slab("Glow", f, box(-0.11, -0.16, 0.11, 0.16), 0.08, 0.02)
    spun(
        q,
        "Rock",
        at + u * w * 0.25 + Vector((0, 0, -h)),
        at + u * w * 0.25 + Vector((0, 0, -h - w * 0.55)),
        [(0, 0.09), (0.8, 0.09), (1, 0.12)],
        6,
    )


def lighthouse(b, q, lamps, a):
    """Red and white, head-down and leaning toward the hole, with a warm lamp at its lower end."""
    top, end = pol(a, AT + 0.45, -0.4), pol(a, AT - 0.65, -3.3)
    way = end - top
    d = way.normalized()
    for i in range(5):
        r0, r1 = 0.82 - 0.07 * i, 0.82 - 0.07 * (i + 1)
        spun(q, "Red" if i % 2 else "Ivory", top + way * (i / 5), top + way * ((i + 1) / 5), [(0, r0 * 0.96), (0.08, r0), (1, r1)], 18)
    spun(q, "Rock", top - d * 0.45, top + d * 0.25, [(0, 1.15), (0.6, 1.0), (1, 0.85)], 12)
    spun(b.main, "Gold", end - d * 0.05, end + d * 0.16, [(0, 0.5), (0.3, 0.82), (0.8, 0.82), (1, 0.6)], 16)
    spun(lamps, "Glow", end + d * 0.14, end + d * 0.56, [(0, 0.42), (0.5, 0.52), (1, 0.42)], 14)
    f = along(end, end + d)
    for i in range(6):
        c = f @ Vector((math.cos(TAU * i / 6) * 0.56, math.sin(TAU * i / 6) * 0.56, 0.12))
        spun(b.main, "Gold", c, c + d * 0.48, [(0, 0.055), (1, 0.055)], 6)
    spun(q, "Red", end + d * 0.55, end + d * 0.95, [(0, 0.62), (0.2, 0.62), (1, 0.06)], 14)
    b.spots["lamp"] = [round(x, 2) for x in end + d * 0.35]


def rock_dress(b, q, lamps, c, a, big, deep, k):
    """What keeps an island's rock and land from being bare: ledges, violet crystals, hanging roots, a beach and bushes."""
    d = random.Random(200 + k)
    out, t = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)

    def rim(e, z, grow=1.0):
        v = c + out * math.cos(e) * 2.2 * big * grow + t * math.sin(e) * 2.55 * big * grow + Vector((0, 0, z))
        r = math.hypot(v.x, v.y)
        if r > 9.85:
            v.x, v.y = v.x * 9.85 / r, v.y * 9.85 / r
        return v

    # two ledges of darker strata around the rock
    for z, grow in ((0.85, 0.99), (max(deep + 0.65, -0.55), 0.96)):
        pipe(q, "Rock", [rim(TAU * i / 14, z + d.uniform(-0.14, 0.14), grow + d.uniform(-0.04, 0.06)) for i in range(15)], 0.13, 5, 1)
    # clusters of violet crystal that glow out of the cliff, toward the outside
    for e in (-1.0 + d.uniform(-0.2, 0.2), 0.15, 1.15 + d.uniform(-0.2, 0.2)):
        root = rim(e, d.uniform(0.0, 0.7), 0.92)
        way = (out * math.cos(e) + t * math.sin(e) + Vector((0, 0, -0.55))).normalized()
        for j, (off, long) in enumerate(((0, 1.0), (0.3, 0.65), (-0.28, 0.55))):
            base = root + Vector((-way.y, way.x, 0)) * off
            tip = base + (way + Vector((0, 0, -0.2 * j))) * long
            r = math.hypot(tip.x, tip.y)
            if r > 9.9:
                tip.x, tip.y = tip.x * 9.9 / r, tip.y * 9.9 / r
            spun(lamps, "Glow", base, tip, [(0, 0.13), (0.6, 0.2 * long), (1, 0.01)], 6)
        spun(b.main, "Gold", root - way * 0.15, root + way * 0.18, [(0, 0.38), (0.6, 0.4), (1, 0.28)], 8)
    # a pale beach around the land, roots that hang over its edge, and bushes on it
    pipe(q, "Foam", [rim(TAU * i / 20, deep + 0.04, 1.03 + 0.03 * math.sin(i * 2.4)) for i in range(21)], 0.11, 5, 1)
    for j in range(7):
        e = TAU * j / 7 + d.uniform(-0.3, 0.3)
        top = rim(e, deep + 0.05, 0.98)
        pipe(
            q,
            "Rock",
            [top, rim(e + 0.04, deep - 0.45, 1.01), rim(e - 0.03, deep - d.uniform(0.8, 1.2), 0.97)],
            lambda s: 0.1 * (1 - s) + 0.02,
            5,
            3,
        )
    for j in range(8):
        e, grow = d.uniform(0, TAU), d.uniform(0.25, 0.75)
        at = rim(e, deep - 0.25, grow)
        q.ball("Copper", at, d.uniform(0.2, 0.34), 8)


def islands(b):
    q = b.node("land", soft=0)
    lamps = b.node("lamps", soft=0)
    b.spots["windows"] = []
    d = random.Random(7)
    for k, a in enumerate(ISLANDS):
        c = pol(a, AT, 0)
        big = (1.05, 0.95, 1.12, 0.88)[k]
        deep = (-0.45, -1.0, -1.75, -0.65)[k]
        crag(
            q,
            "Rock",
            c,
            [
                (1.75, 1.5 * big, 1.7 * big, 0),
                (1.0, 2.15 * big, 2.55 * big, 0.2),
                (0.25, 1.95 * big, 2.3 * big, 0.05),
                (deep + 0.2, 2.15 * big, 2.45 * big, 0.3),
            ],
            20 + k,
        )
        # the land: a grass cap that faces down, with a lip around it
        crag(
            q,
            "Copper",
            c,
            [(deep + 0.3, 2.2 * big, 2.5 * big, 0.3), (deep, 2.32 * big, 2.65 * big, 0.3), (deep - 0.22, 1.7 * big, 2.0 * big, 0.35)],
            30 + k,
        )
        land = deep - 0.18
        out, t = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)
        rock_dress(b, q, lamps, c, a, big, deep, k)
        # rocks that stick out past the sea, and one that has broken loose on its way in
        for j, (x, y, z, s) in enumerate(((1.75, -1.4, 0.5, 0.95), (1.6, 1.6, -0.3, 0.7), (-1.6, 1.2, 0.3, 0.5))):
            at = c + out * x * big + t * y * big
            crag(
                q,
                "Rock",
                at,
                [(z + 0.8 * s, s * 0.5, s * 0.5, 0), (z, s, s, 0.4), (z - (1.3 + 0.5 * (j == 0)) * s, 0.12, 0.12, 0.8)],
                50 + 4 * k + j,
                8,
            )
        if k == 0:
            lighthouse(b, q, lamps, a)
            spots = ((0.6, 1.6, 1.35), (0.2, -1.75, 1.6), (1.2, -0.9, 1.1), (1.25, 0.95, 1.2))
            for x, y, h in spots:
                tree(q, c + out * x + t * y + Vector((0, 0, land)), h)
        else:
            homes = [((-0.3, 0.3, 1.0, 0.85),), ((0.35, -0.75, 0.95, 0.8), (-0.5, 0.85, 0.8, 0.65)), ((0.1, 0.0, 1.05, 0.9),)][k - 1]
            for x, y, w, h in homes:
                at = c + out * x + t * y + Vector((0, 0, land))
                house(q, lamps, at, a + math.pi / 2 + d.uniform(-0.4, 0.4), w, h)
                b.spots["windows"].append([round(v, 2) for v in at + Vector((0, 0, -h * 0.55))])
            for x, y, h in (
                (1.0, 1.35, 1.9),
                (1.15, -1.2, 1.55),
                (-0.9, -1.45, 1.35),
                (1.35, 0.25, 1.2),
                (-1.1, 1.6, 1.0),
                (0.2, 1.8, 1.45),
                (0.0, -1.9, 1.15),
            ):
                if d.random() < 0.82:
                    tree(q, c + out * x * big + t * y * big + Vector((0, 0, land)), h * (1.0 if k != 2 else 0.95))
    # pebbles that have come loose and drift into the hole
    for k in range(14):
        a = TAU * k / 14 + 0.3
        r, s = d.uniform(4.3, 6.0), d.uniform(0.16, 0.34)
        at = pol(a, r, EYE - 0.75 - 0.5 * (r - 4.3))
        crag(q, "Rock", at, [(at.z + s, s * 0.3, s * 0.3, 0), (at.z, s, s * 0.7, 0.6), (at.z - s, 0.07, 0.07, 1.1)], 90 + k, 6)


# The machine that holds it all to the mech.


def holder(b):
    p = b.main
    # the mount: a flat flange, and a spindle down to the top of the hole
    spun(p, "Hardware", (0, 0, 4.0), (0, 0, 3.25), [(0, 2.9), (0.3, 3.3), (0.75, 3.3), (1, 2.8)], 12)
    boltring(p, Vector((0, 0, 3.95)), X, -Vector(Y), 2.55, 10, 0.24)
    spun(p, "Hardware", (0, 0, 3.3), (0, 0, EYE + BALL - 0.25), [(0, 2.0), (0.2, 1.3), (0.55, 0.95), (0.8, 1.25), (1, 1.7)], 24)
    for z, r in ((3.0, 2.0), (1.7, 1.55)):
        ring_(p, "Gold", z - 0.16, z + 0.16, r - 0.45, r, 32, 0.08)
    # the great ring: two dark hoops with a gallery of pointed arches between them
    ring_(p, "Hardware", 3.0, 3.55, 7.55, 8.55)
    ring_(p, "Hardware", 2.2, 2.6, 7.95, 8.7)
    ring_(p, "Gold", 3.5, 3.72, 7.85, 8.3)
    ring_(p, "Gold", 2.08, 2.26, 8.45, 8.8)
    for i in range(48):
        a = TAU * i / 48
        t = Vector((-math.sin(a), math.cos(a), 0))
        pipe(p, "Detail", [pol(a - 0.05, 8.3, 2.55), pol(a - 0.035, 8.35, 2.85), pol(a, 8.37, 3.05)], 0.09, 5, 3)
        pipe(p, "Detail", [pol(a + 0.05, 8.3, 2.55), pol(a + 0.035, 8.35, 2.85), pol(a, 8.37, 3.05)], 0.09, 5, 3)
        if i % 3 == 0:
            spun(p, "Gold", pol(a, 8.35, 3.5), pol(a, 8.75, 4.0), [(0, 0.3), (0.2, 0.34), (0.5, 0.14), (1, 0.03)], 8)
        p.rivet(frame(pol(a + 0.065, 8.05, 3.56), t, pol(a, 1, 0)), 0, 0, 0, 0.13)
    # eight curved arms from the flange to the ring
    for k in range(8):
        a = TAU * k / 8 + 0.16
        pts = [pol(a, 2.4, 3.4), pol(a + 0.12, 4.4, 3.75), pol(a + 0.2, 6.0, 2.85), pol(a + 0.22, 7.7, 3.2)]
        pipe(p, "Hardware", pts, lambda t: 0.36 - 0.1 * t, 8, 6)
        pipe(p, "Accent", [q + Vector((0, 0, 0.3)) for q in pts], 0.1, 6, 6)
        spun(p, "Gold", pol(a + 0.12, 4.4, 3.4), pol(a + 0.12, 4.4, 3.95), [(0, 0.34), (0.3, 0.5), (0.7, 0.5), (1, 0.3)], 8)
    # violet clamps that grip the ring and hold the sea by its rim, each with a lit stone
    lamps = b.node("stones", soft=0)
    for k in range(8):
        a = TAU * k / 8 + 0.165
        e, t = pol(a, 1, 0), pol(a + math.pi / 2, 1, 0)
        rings = []
        for r, z, w in ((7.7, 3.75, 0.7), (8.65, 3.7, 1.0), (9.1, 3.05, 1.05), (9.1, 2.3, 0.9), (8.95, 1.55, 0.7), (8.45, 1.05, 0.45)):
            c = pol(a, r - 0.14, z)
            inward = (Vector((0, 0, 2.3)) + e * 7.8 - c).normalized() * 0.32
            rings.append(
                [
                    tuple(c + t * x + inward * y)
                    for x, y in ((-w, 0.5), (-w * 0.75, -0.3), (w * 0.75, -0.3), (w, 0.5), (w * 0.7, 1), (-w * 0.7, 1))
                ]
            )
        p.loft("Accent", FLAT, rings)
        f = face(pol(a, 9.05, 2.65), t, Z, e)
        p.slab("Gold", f, [(0, -0.75), (0.55, 0), (0, 0.75), (-0.55, 0)], 0.1, 0.04)
        lamps.slab("Glow", f @ Matrix.Translation((0, 0, 0.06)), [(0, -0.5), (0.34, 0), (0, 0.5), (-0.34, 0)], 0.14, 0.05)
        for s in (-1, 1):
            p.bolt(frame(pol(a + s * 0.065, 8.35, 3.75), t, -e), 0, 0, 0, 0.18)


def build():
    b = Remake("ForbiddenHoverPad", (20, 20, 8), PAINTS, MESHES)
    b.round = (0, 1)
    b.shine = dict(
        Primary=(0.2, 0.25),
        Foam=(0.1, 0.5),
        Rock=(0.05, 0.85),
        Copper=(0.05, 0.75),
        Ivory=(0.05, 0.6),
        Red=(0.15, 0.5),
        Accent=(0.7, 0.3),
        Gold=(0.85, 0.28),
        Hardware=(0.7, 0.4),
        Detail=(0.8, 0.3),
    )
    hole(b)
    disc(b)
    sea(b)
    falls(b)
    islands(b)
    holder(b)
    return b
