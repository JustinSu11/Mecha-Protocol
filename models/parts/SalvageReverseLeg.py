"""Salvage reverse-joint leg, "Car Jack". The thigh and the shin are each a great scissor jack: four blue pressed steel arms
with geared ends, two yellow trunnions and a long bright threaded rod between them. Thigh and shin meet in a knee that points
backward like a bird's. It stands on the jack's wide base plate, carries its crank along the thigh, and a caged amber warning
lamp sits under the hip.

The pieces are those of a scissor jack: base, four channel arms whose ends mesh with gear teeth, pivot pins, a lead screw through
a threaded collar with its hex end, and the saddle that goes under the car (https://patents.google.com/patent/US5110091).
The joints are those of src/shared/LegSkin.luau, SHAPES.ReverseLeg."""

from kit.remake import *  # noqa: F403

GRADE = "Salvage"
# Jack blue, hazard yellow, greasy black and bright thread steel.
PAINTS = dict(Primary="#1c66d6", Secondary="#f5b515", Hardware="#1b1a1d", Detail="#c3c9d0", Glow="#ffa21c")
GLOW = "#ffa21c"
PLAIN = 9000

MESHES = {
    "Primary.Thigh": [("thigh", ("Primary",))],
    "Secondary.Thigh": [("thigh", ("Secondary",))],
    "Hardware.Thigh": [("thigh", ("Hardware",))],
    "Detail.Thigh": [("thigh", ("Detail",))],
    "Glow.Thigh": [("thigh", ("Glow",))],
    "Primary.Shin": [("shin", ("Primary",))],
    "Secondary.Shin": [("shin", ("Secondary",))],
    "Hardware.Shin": [("shin", ("Hardware",))],
    "Detail.Shin": [("shin", ("Detail",))],
    "Primary.Foot": [("foot", ("Primary", "Secondary"))],
    "Hardware.Foot": [("foot", ("Hardware",))],
    "Detail.Foot": [("foot", ("Detail",))],
}

X_, Y_, Z_ = Vector(X), Vector(Y), Vector(Z)
# The joints: y is forward, so a knee that bends backward is at -y.
HIP, KNEE, ANKLE = Vector((0, 0, 21.0)), Vector((0, -8, 3)), Vector((0, 4, -17))


def lamplight(point, _facing):
    """The lamp is brightest around its bulb and ribbed like a beacon lens."""
    share = 0.55 + 0.45 * max(0.0, 1 - abs(point.z - 17.6) / 2.2)
    share *= 0.8 if int(point.z * 2.6) % 2 else 1.0
    return (min(1, share * 1.15), share * share, share**3)


SHADES = {"Glow": lamplight}


def ccw(points):
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1]))
    return list(points) if area > 0 else list(points)[::-1]


def side(p, ch, x0, x1, points, bevel=0.14):
    """A plate seen from the side, from x0 to x1, with a (y, z) outline."""
    p.slab(ch, frame((min(x0, x1), 0, 0), Y, Z), ccw(points), abs(x1 - x0), bevel)


def pin(p, at, half, r, cap="Secondary"):
    """A pivot pin across the leg with a washer and a hex head on each side."""
    spun(p, "Hardware", at - X_ * half, at + X_ * half, [(0, r * 0.6), (0.04, r), (0.96, r), (1, r * 0.6)], 20)
    for s in (-1, 1):
        e = at + X_ * s * half
        spun(p, cap, e - X_ * s * 0.15, e + X_ * s * 0.3, [(0, r * 0.95), (0.7, r * 0.95), (1, r * 0.75)], 18)
        spun(p, "Detail", e + X_ * s * 0.25, e + X_ * s * 0.75, [(0, r * 0.5), (0.8, r * 0.5), (1, r * 0.34)], 6)


def arm(p, a, b, out, x0, x1):
    """One pressed steel arm from pivot a to pivot b: a channel with a folded rim, a slot, and a stiffening rib. `out` points away
    from the middle of the jack. x0 and x1 are its two flanges."""
    way = (b - a).normalized()
    across = out - way * out.dot(way)
    across.normalize()
    long = (b - a).length

    def at(u, v):
        q = a + way * u + across * v
        return (q.y, q.z)

    for s in (-1, 1):
        outline = [at(-0.6, -1.0), at(long * 0.5, -1.25), at(long + 0.6, -0.9), at(long + 0.6, 0.9), at(long * 0.5, 1.45), at(-0.6, 1.0)]
        side(p, "Primary", s * x0, s * x1, outline, 0.2)
        # The dark pressed slot, and a bright folded edge along the outside.
        side(
            p,
            "Hardware",
            s * (x1 - 0.05),
            s * (x1 + 0.14),
            [at(2.2, -0.35), at(long - 2.4, -0.35), at(long - 2.4, 0.4), at(2.2, 0.4)],
            0.05,
        )
        pipe(
            p,
            "Primary",
            [Vector((s * x1, *at(0.4, 1.0))), Vector((s * x1, *at(long * 0.5, 1.42))), Vector((s * x1, *at(long - 0.4, 0.92)))],
            0.3,
            8,
            1,
        )
        for u in (1.3, long - 1.4):
            y, z = at(u, 0.1)
            p.bolt(frame((s * (x1 + 0.02), y, z), Y_ * s, Z), 0, 0, 0, 0.4, "Detail")
    # Cross straps join the two flanges, each with a grease nipple, so that the screw shows between them.
    inner = x0 + 0.1
    for u in (long * 0.34, long * 0.7):
        rings = []
        for du in (-0.85, 0.85):
            q = a + way * (u + du) + across * 0.95
            rings.append([q + X_ * sx + across * sv for sx, sv in ((-inner, -0.3), (inner, -0.3), (inner, 0.3), (-inner, 0.3))])
        p.loft("Primary", FLAT, rings)
        q = a + way * u + across * 1.2
        spun(p, "Detail", q, q + across * 0.55, [(0, 0.5), (0.5, 0.45), (0.65, 0.24), (1, 0.2)], 8)
    brace = [a + way * (long * f) + across * 0.9 for f in (0.36, 0.68)]
    pipe(p, "Hardware", [brace[0] - X_ * (inner - 0.3), brace[1] + X_ * (inner - 0.3)], 0.3, 8, 1)


def gear(p, at, toward, x0, x1):
    """The toothed end of an arm, around its pivot, where the two arms of a pair mesh."""
    way = toward.normalized()
    base = math.atan2(way.z, way.y)
    for s in (-1, 1):
        for i in range(5):
            a = base + (i - 2) * 0.42
            d = Vector((0, math.cos(a), math.sin(a)))
            t = Vector((0, -math.sin(a), math.cos(a)))
            pts = [at + d * r + t * w for r, w in ((1.0, -0.34), (1.95, -0.18), (1.95, 0.18), (1.0, 0.34))]
            side(p, "Detail", s * x0, s * x1, [(q.y, q.z) for q in pts], 0.05)


def thread(p, a, b, r):
    """A lead screw: a core and the turns of its square thread."""
    long = (b - a).length
    turns = int(long / 0.55)
    profile = [(0, r * 0.7)]
    for i in range(turns):
        u = i / turns
        profile += [(u + 0.1 / turns, r * 0.76), (u + 0.25 / turns, r), (u + 0.6 / turns, r), (u + 0.75 / turns, r * 0.76)]
    profile.append((1, r * 0.7))
    spun(p, "Detail", a, b, profile, 16)


def jack(p, top, low, wide, front_long, back_long):
    """A scissor jack that stands between the joints `top` and `low`, opened `wide` studs to each side."""
    way = (low - top).normalized()
    out = Vector((0, -way.z, way.y))
    out = out if out.y > 0 else -out
    mid = top.lerp(low, 0.5)
    front, back = mid + out * wide, mid - out * wide
    # Four arms. The two ends of one pair run inside the other's.
    for end, x0, x1 in ((top, 2.55, 3.2), (low, 3.3, 3.95)):
        for corner, o in ((front, out), (back, -out)):
            arm(p, end, corner, o, x0, x1)
        for corner in (front, back):
            gear(p, end, corner - end, x0 + 0.1, x1 - 0.1)
    # The screw through both trunnions, with the thrust collar and hex end in front and a stop behind.
    a, b = back - out * front_long[1], front + out * front_long[0]
    thread(p, a, b, 0.82)
    for corner, s in ((front, 1), (back, -1)):
        # The trunnion: a yellow block that the screw runs through, hung on pins between the arms.
        spun(p, "Secondary", corner - X_ * 3.0, corner + X_ * 3.0, [(0, 0.8), (0.08, 1.15), (0.92, 1.15), (1, 0.8)], 18)
        spun(p, "Secondary", corner - out * 1.5, corner + out * 1.5, [(0, 1.2), (0.12, 1.6), (0.88, 1.6), (1, 1.2)], 8)
        spun(p, "Hardware", corner + out * s * 1.4, corner + out * s * 2.1, [(0, 1.3), (0.6, 1.3), (1, 1.0)], 8)
        pin(p, corner, 4.15, 0.9)
        # A blob of black grease where the thread leaves the block.
        spun(p, "Hardware", corner - out * s * 1.45, corner - out * s * 2.3, [(0, 1.1), (0.4, 1.18), (0.75, 0.96), (1, 0.82)], 14)
    spun(p, "Detail", b - out * 0.2, b + out * 0.45, [(0, 1.25), (0.3, 1.45), (0.8, 1.45), (1, 1.1)], 20)
    spun(p, "Hardware", b + out * 0.4, b + out * 1.5, [(0, 1.0), (0.85, 1.0), (1, 0.7)], 6)
    loop = [b + out * (2.0 - 0.75 * math.cos(t)) + X_ * 0.85 * math.sin(t) for t in [TAU * i / 12 for i in range(13)]]
    pipe(p, "Detail", loop, 0.26, 8, 1)
    spun(p, "Secondary", a - out * 0.5, a + out * 0.2, [(0, 0.8), (0.3, 1.2), (1, 1.2)], 14)
    return out, mid


def thigh(p):
    # The hip: the jack's saddle, a U channel with its grooved rubber pads, bolted to the mech.
    p.slab("Hardware", frame((0, 0, 24.05), X, Y), box(-4.6, -4.2, 4.6, 4.2, 0.9), 0.95, 0.22)
    for x in (-3.7, 3.7):
        for y in (-3.1, -1.0, 1.0, 3.1):
            p.bolt(frame((x, y, 24.6), X, Y), 0, 0, 0, 0.36, "Detail")
    p.slab("Primary", frame((0, 0, 23.0), X, Y), box(-4.2, -3.6, 4.2, 3.6, 0.8), 1.1, 0.22)
    for s in (-1, 1):
        side(p, "Primary", s * 3.35, s * 4.15, [(-3.0, 23.4), (-1.6, 20.0), (0, 19.3), (1.6, 20.0), (3.0, 23.4)], 0.2)
    pin(p, HIP, 4.4, 1.5)
    out, mid = jack(p, HIP, KNEE, 3.7, (2.9, 0.8), None)
    # The caged amber warning lamp on a bracket in front, under the hip.
    at = Vector((0, 6.4, 16.2))
    pipe(p, "Hardware", [(0, 1.0, 20.6), (0, 4.6, 19.6), (0, 6.2, 16.6)], 0.6, 8, 3)
    spun(p, "Hardware", at - Z_ * 0.55, at + Z_ * 0.4, [(0, 1.3), (0.25, 2.2), (0.8, 2.2), (1, 1.9)], 24)
    spun(p, "Glow", at + Z_ * 0.35, at + Z_ * 3.2, [(0, 1.75), (0.55, 1.7), (0.8, 1.35), (1, 0.4)], 24)
    for i in range(6):
        t = TAU * i / 6
        d = Vector((math.cos(t), math.sin(t), 0))
        pipe(p, "Detail", [at + d * 2.02 + Z_ * 0.3, at + d * 2.02 + Z_ * 2.5, at + d * 1.2 + Z_ * 3.5, at + Z_ * 3.75], 0.17, 6, 3)
    spun(p, "Secondary", at + Z_ * 3.55, at + Z_ * 4.1, [(0, 0.8), (0.6, 0.7), (1, 0.3)], 14)
    # The jack's crank, clipped to one side of the upper arm, and a hose to the lamp on the other.
    crank = [
        Vector((4.6, 1.8, 22.3)),
        Vector((4.6, -1.0, 20.4)),
        Vector((4.6, -6.2, 10.0)),
        Vector((4.6, -5.6, 7.6)),
        Vector((5.0, -3.6, 6.8)),
    ]
    pipe(p, "Detail", crank, 0.42, 8, 1)
    pipe(p, "Secondary", [crank[-1] + Vector((-0.2, -0.2, 0)), crank[-1] + Vector((0.2, 2.4, -0.3))], 0.75, 10, 1)
    for t in (0.2, 0.8):
        c = crank[1].lerp(crank[2], t)
        spun(p, "Hardware", c - Vector((1.9, 0, 0)), c + Vector((0.45, 0, 0)), [(0, 0.45), (0.75, 0.45), (0.8, 0.75), (1, 0.65)], 10)
    braid(p, [(-2.0, 1.4, 22.6), (-4.9, 4.2, 21.0), (-4.4, 6.0, 18.4), (-1.4, 6.2, 15.8)], 0.28, "Secondary", "Hardware")


def shin(p):
    # The knee: a fat pin, and a gear on the middle of it between the two jacks.
    spun(p, "Hardware", KNEE - X_ * 2.4, KNEE + X_ * 2.4, [(0, 1.4), (0.06, 1.8), (0.94, 1.8), (1, 1.4)], 28)
    for i in range(14):
        a = TAU * i / 14
        d, t = Vector((0, math.cos(a), math.sin(a))), Vector((0, -math.sin(a), math.cos(a)))
        pts = [KNEE + d * r + t * w for r, w in ((1.55, -0.36), (2.15, -0.2), (2.15, 0.2), (1.55, 0.36))]
        side(p, "Detail", -0.8, 0.8, [(q.y, q.z) for q in pts], 0.06)
    pin(p, KNEE, 4.6, 1.55)
    jack(p, KNEE, ANKLE, 4.2, (2.7, 1.0), None)


def foot(p):
    pin(p, ANKLE, 4.4, 1.6)
    # The yoke: two tall pressed cheeks that hold the ankle pin, and a bridge.
    for s in (-1, 1):
        side(
            p,
            "Primary",
            s * 2.45,
            s * 3.25,
            [(-0.2, -23.2), (8.2, -23.2), (6.2, -18.0), (5.4, -15.4), (4.0, -15.0), (2.6, -15.4), (1.6, -18.0)],
            0.22,
        )
        side(p, "Hardware", s * 3.2, s * 3.42, [(2.0, -21.8), (6.4, -21.8), (4.9, -19.2), (3.3, -19.2)], 0.05)
        for y in (1.2, 6.8):
            p.bolt(frame((s * 3.27, y, -22.4), Y_ * s, Z), 0, 0, 0, 0.55, "Detail")
    pipe(p, "Detail", [(-2.6, 4.0, -20.6), (2.6, 4.0, -20.6)], 0.7, 12, 1)

    def plate(z, grow=0.0):
        pts = [(-4.0, -6.0), (4.0, -6.0), (5.4, -4.2), (5.4, 7.4), (3.6, 9.4), (-3.6, 9.4), (-5.4, 7.4), (-5.4, -4.2)]
        return [(x * (1 + grow), 1.7 + (y - 1.7) * (1 + grow), z) for x, y in pts]

    # The wide base plate with its raised middle, standing on a thick rubber sole.
    p.loft("Primary", FLAT, [plate(-23.85), plate(-23.2, -0.03), plate(-22.8, -0.14)])
    p.loft("Hardware", FLAT, [plate(-24.95, -0.02), plate(-24.6, 0.035), plate(-23.8, 0.035)])
    # Upturned rims down both sides, with their pressed notches.
    for s in (-1, 1):
        side(p, "Primary", s * 4.75, s * 5.45, [(-3.6, -23.6), (6.8, -23.6), (6.0, -21.9), (-2.8, -21.9)], 0.2)
        for y in (-1.6, 1.6, 4.8):
            p.bolt(frame((s * 5.45, y, -22.7), Y_ * s, Z), 0, 0, 0, 0.48, "Detail")
    # Yellow warning stripes on the toe and the heel.
    for y, z in ((7.9, -23.0), (-4.4, -23.0)):
        p.slab("Secondary", frame((0, y, z), X, Y), box(-3.4, -1.0, 3.4, 1.0, 0.3), 0.45, 0.1)
        for x in (-2.3, -0.6, 1.1):
            p.slab("Hardware", frame((x, y, z + 0.45), X, Y), [(0, -0.85), (0.75, -0.85), (1.75, 0.85), (1.0, 0.85)], 0.08, 0.02)
    for x in (-4.0, 4.0):
        for y in (-4.6, 7.8):
            spun(p, "Detail", (x, y, -23.2), (x, y, -22.55), [(0, 0.6), (0.6, 0.55), (1, 0.3)], 8)


def build():
    b = Remake("SalvageReverseLeg", (12, 20, 50), PAINTS, MESHES)
    b.shine = dict(Primary=(0.3, 0.35), Secondary=(0.25, 0.4), Hardware=(0.5, 0.45), Detail=(0.9, 0.22))
    thigh(b.node("thigh"))
    shin(b.node("shin"))
    foot(b.node("foot"))
    return b
