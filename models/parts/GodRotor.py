"""God rotor, "Sun Chariot", Sunrise. The wheel of the sun chariot: six blades of polished white armor and white gold that are
the rays of a sun, three long straight ones and three short ones that curl like flames, on a hub that holds a small sun behind a
golden lattice. It stands on the mech (-z)."""

from kit.specials import *  # noqa: F403

GRADE = "God"
PAINTS = dict(Primary="#e6e2d6", Accent="#8a4a02", Gold="#c47c00", Hardware="#3a2610", Detail="#d8b450")
GLOW = "#ffc80c"
MESHES = {
    "Primary.Fan": [("fan", ("Primary", "Accent", "Gold", "Hardware", "Detail")), ("keepfan", None)],
    "Glow.Fan": [("fan", ("Glow",))],
    "Primary": [("*", ("Primary", "Detail"))],
    "Accent": [("*", ("Accent", "Gold"))],
    "Hardware": [("*", ("Hardware",))],
    "Glow": [("*", ("Glow",))],
}
PLAIN = 11000

HIGH = 2.8  # the height of the blades
SUN = HIGH + 2.4  # the middle of the sun in the hub
P3 = lambda a, r, z=0: Vector((math.cos(a) * r, math.sin(a) * r, z))


def fire_at(at):
    """Sunlight in layers: a deep orange sun with gold over it and places that are nearly white."""
    steps = ((0.62, 0.13, 0.0), (0.98, 0.36, 0.0), (1.0, 0.66, 0.03), (1.0, 0.9, 0.5))
    way = 0.5 + 0.95 * noise.noise(at * 0.5) + 0.5 * noise.noise(at * 1.2)
    # On the blades the light stays gold: red spots there looked like damage.
    return steps, max(way, 0.55) if math.hypot(at.x, at.y) > 6.5 else way


SHADES = {"Glow": lit(GLOW, fire_at)}


def zring(q, ch, z0, z1, r0, r1, c=0.16, sides=48):
    """A thick ring round the mast."""
    prof = [(z0, r0 + c), (z0, r1 - c), (z0 + c, r1), (z1 - c, r1), (z1, r1 - c), (z1, r0 + c), (z1 - c, r0), (z0 + c, r0)]
    q.loft(
        ch,
        FLAT,
        [[(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z) for i in range(sides)] for z, r in prof + prof[:1]],
        False,
    )


def table(rows, x):
    if x <= rows[0][0]:
        return rows[0][1:]
    for a, b in zip(rows, rows[1:]):
        if x <= b[0]:
            k = (x - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * k for i in range(1, len(a))]
    return rows[-1][1:]


class Ray:
    """A blade that is a ray of the sun: (x, front edge y, ridge y, back edge y, ridge height) from root to tip."""

    def __init__(self, rows):
        self.rows = rows
        self.x0, self.x1 = rows[0][0], rows[-1][0]

    def at(self, x):
        return table(self.rows, x)

    def pt(self, x, v, lift=0.0):
        """v from -1 (back edge) over 0 (ridge) to 1 (front edge), lift studs over the skin."""
        front, ridge, back, high = self.at(x)
        y = ridge + (front - ridge) * v if v > 0 else ridge + (ridge - back) * v
        z = HIGH + high * (1 - abs(v)) ** 0.8 + 0.12 + lift
        return Vector((x, y, z))

    def facet(self, q, ch, v0, v1, x0=None, x1=None, lift=0.0, thick=0.0, steps=18):
        """A slab of the skin between two lines across the blade."""
        x0, x1 = x0 or self.x0, x1 or self.x1
        rings = []
        for k in range(steps + 1):
            x = x0 + (x1 - x0) * k / steps
            vs = [v0 + (v1 - v0) * i / 3 for i in range(4)]
            top = [self.pt(x, v, lift) for v in vs]
            if thick:
                low = [p - Vector((0, 0, thick)) for p in reversed(top)]
            else:
                low = [Vector((p.x, p.y, HIGH - 0.25 - 0.3 * (1 - abs(v)))) for p, v in zip(reversed(top), reversed(vs))]
            rings.append([tuple(p) for p in top + low])
        q.loft(ch, FLAT, rings)

    def line(self, q, ch, v, x0, x1, r0, r1, lift=0.0, n=14):
        pipe(q, ch, [self.pt(x0 + (x1 - x0) * i / n, v, lift) for i in range(n + 1)], lambda t: r0 + (r1 - r0) * t, 7, 1)


LONG = Ray(
    [
        (8.6, 1.9, 0.1, -1.9, 1.5),
        (11.5, 4.0, 0.2, -3.8, 1.55),
        (15.0, 4.1, 0.2, -3.9, 1.35),
        (20.0, 3.0, 0.2, -2.9, 1.0),
        (25.0, 1.6, 0.1, -1.6, 0.65),
        (29.6, 0.12, 0.0, -0.12, 0.2),
    ]
)


def bent(rows, bend):
    """A flame ray: the same kind of blade with its middle line swung into an S."""
    out = []
    for x, wide, high in rows:
        t = (x - rows[0][0]) / (rows[-1][0] - rows[0][0])
        mid = bend * math.sin(t * math.pi * 1.7) - bend * 1.5 * t**2.5
        out.append((x, mid + wide, mid, mid - wide, high))
    return Ray(out)


FLAME = bent(
    [
        (8.4, 1.7, 1.3),
        (10.4, 2.9, 1.35),
        (12.4, 3.5, 1.3),
        (14.4, 3.2, 1.15),
        (16.4, 2.6, 1.0),
        (18.4, 2.0, 0.8),
        (20.4, 1.3, 0.6),
        (22.8, 0.1, 0.2),
    ],
    1.9,
)


def root(q):
    """The hinge and pitch sleeve that every blade hangs on."""
    spun(q, "Detail", (4.8, 0, HIGH), (9.4, 0, HIGH), [(0, 0.85), (1, 0.85)], 16)
    for x, r, ch in ((6.0, 1.45, "Accent"), (7.0, 1.2, "Primary"), (8.4, 1.6, "Gold")):
        spun(q, ch, (x - 0.45, 0, HIGH), (x + 0.45, 0, HIGH), [(0, r - 0.25), (0.25, r), (0.75, r), (1, r - 0.25)], 24)
    lug(q, Vector((7.3, -1.8, HIGH)), Vector((7.3, 1.8, HIGH)), 0.8)
    q.slab("Primary", frame((0, 0, HIGH - 0.8), X, Y), [(5.2, 0.8), (7.6, 0.8), (6.0, 3.6), (4.8, 3.4)], 0.55, 0.14)


def long_blade(q):
    r = LONG
    root(q)
    # two faces of a ray: white towards the front, gold behind, meeting at the ridge
    r.facet(q, "Primary", 0.0, 1.0)
    r.facet(q, "Gold", -1.0, 0.0)
    # white armor in three stepped plates along the front, each a step over the next
    for k, (a, b) in enumerate(((9.6, 15.4), (15.0, 20.6), (20.2, 25.6))):
        g = 0.55 - 0.13 * k
        r.facet(q, "Primary", 0.16, 0.8, a, b, g, 0.45, 8)
        r.facet(q, "Gold", 0.13, 0.84, a, a + 0.45, g + 0.1, 0.5, 2)
        for x in (a + 1.3, (a + b) / 2 + 0.4, b - 0.7):
            at = r.pt(x, 0.68, g - 0.02)
            spun(q, "Detail", at, at + Vector((0, 0, 0.3)), [(0, 0.3), (0.7, 0.28), (1, 0.17)], 8)
    # the gold face carries white blades of its own, smaller rays inside the ray
    for k, x in enumerate((10.8, 15.0, 19.2)):
        pts = [r.pt(x, -0.1, 0.2), r.pt(x + 2.0, -0.45, 0.22), r.pt(x + 4.8 - 0.5 * k, -0.72, 0.18)]
        q.bent("Primary", pts, [1.5 - 0.3 * k, 1.0 - 0.2 * k, 0.15], 0.34, list(Vector((0.4, 1, 0)) for _ in pts))
    # open slots along the front armor and a seam behind the gold face
    r.line(q, "Hardware", 0.9, 9.8, 25.0, 0.2, 0.1, 0.05)
    r.line(q, "Hardware", -0.88, 9.8, 25.0, 0.22, 0.1, 0.05)
    # the edges, the ridge and the light that runs along it
    r.line(q, "Accent", 1.0, r.x0, r.x1, 0.36, 0.12)
    r.line(q, "Accent", -1.0, r.x0, r.x1, 0.36, 0.12)
    r.line(q, "Glow", 0.02, 9.6, 29.2, 0.5, 0.14, 0.2)
    r.line(q, "Gold", 0.13, 9.2, 26.0, 0.2, 0.08, 0.32)
    # the point: a jewel of light in a gold socket
    spun(q, "Gold", (27.4, 0, HIGH + 0.35), (29.0, 0, HIGH + 0.25), [(0, 0.3), (0.4, 0.85), (0.8, 0.6), (1, 0.3)], 8)
    spun(q, "Glow", (28.9, 0, HIGH + 0.25), (29.75, 0, HIGH + 0.2), [(0, 0.36), (0.4, 0.42), (1, 0.03)], 8)


def flame_blade(q):
    r = FLAME
    root(q)
    r.facet(q, "Gold", 0.0, 1.0, steps=26)
    r.facet(q, "Accent", -1.0, 0.0, steps=26)
    r.facet(q, "Primary", -0.34, 0.5, 9.4, 18.6, 0.32, 0.4, 16)
    r.line(q, "Detail", 1.0, r.x0, r.x1, 0.3, 0.1, n=24)
    r.line(q, "Detail", -1.0, r.x0, r.x1, 0.3, 0.1, n=24)
    r.line(q, "Glow", 0.08, 9.6, 22.4, 0.46, 0.12, 0.46, 24)
    # a second tongue of flame that licks off the back of the ray
    lick = [
        r.pt(11.6, -0.8, -0.15),
        r.pt(13.8, -1.0, -0.2) + Vector((0, -2.0, 0)),
        r.pt(16.6, -1.0, -0.3) + Vector((0, -2.5, 0)),
        r.pt(19.2, -1.0, -0.4) + Vector((0, -1.5, 0)),
    ]
    q.bent("Gold", lick, [2.4, 2.0, 1.1, 0.08], 0.5, list(Vector((-0.35, 1, 0)) for _ in lick))
    pipe(q, "Glow", [v + Vector((0, 0, 0.3)) for v in lick], lambda t: 0.3 - 0.22 * t, 6, 3)
    for v in (-0.62, 0.74):
        r.line(q, "Hardware", v, 9.6, 17.6, 0.2, 0.1, 0.06)
    for x in (10.6, 13.4, 16.2):
        at = r.pt(x, -0.18, 0.3)
        spun(q, "Gold", at, at + Vector((0, 0, 0.3)), [(0, 0.3), (0.7, 0.28), (1, 0.17)], 8)


def lattice(p):
    """The golden cage round the sun: ribs that wind both ways and cross, so that it is a net of diamonds."""
    R = 4.3
    for way in (-1, 1):
        for i in range(7):
            pts = []
            for k in range(11):
                lat = -0.62 + 2.0 * k / 10
                a = TAU * i / 7 + way * lat * 0.9
                pts.append(Vector((math.cos(a) * math.cos(lat) * R, math.sin(a) * math.cos(lat) * R, SUN + math.sin(lat) * R * 0.95)))
            pipe(p, "Gold", pts, 0.23, 6, 2)
    z = SUN + math.sin(1.38) * R * 0.95
    zring(p, "Gold", z - 0.25, z + 0.3, 0.55, 1.35, 0.1, 28)
    spun(p, "Primary", (0, 0, z + 0.2), (0, 0, z + 0.75), [(0, 0.9), (0.4, 0.75), (1, 0.12)], 16)
    zring(p, "Gold", SUN - 2.9, SUN - 2.2, 2.4, 4.0, 0.16)
    zring(p, "Primary", SUN - 3.4, SUN - 2.8, 1.0, 3.6, 0.16)


def build():
    b = Remake("GodRotor", (60, 60, 20), PAINTS, MESHES)
    p = b.main
    p.bevel = 0.05
    # ---- the foot, on the 10 stud cube
    p.slab("Primary", frame((0, 0, -10), X, Y), box(-5, -5, 5, 5, 1.8), 0.9, 0.26)
    p.slab("Gold", frame((0, 0, -9.2), X, Y), box(-4.5, -4.5, 4.5, 4.5, 1.6), 0.45, 0.12)
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            if x or y:
                p.bolt(frame((x * 4.0, y * 4.0, -8.75), X, Y), 0, 0, 0, 0.4, "Primary")
    # ---- the gearbox: the white body of the chariot's axle, eight gold rays running up it
    spun(p, "Primary", (0, 0, -8.9), (0, 0, -2.4), [(0, 3.9), (0.12, 3.5), (0.5, 2.4), (0.82, 2.5), (1, 3.1)], 32)
    for i in range(8):
        a = TAU * i / 8
        pts = [P3(a, 4.1, -8.8), P3(a, 3.25, -7.0), P3(a, 2.7, -5.2), P3(a, 2.75, -3.4)]
        p.bent("Gold", pts, [1.5, 1.0, 0.6, 0.15], 0.45, list(P3(a + math.pi / 2, 1) for _ in pts))
        a += TAU / 16
        pipe(
            p, "Glow", [P3(a, 3.5, -7.8), P3(a, 2.65, -5.6), P3(a, 2.55, -4.2)], lambda t: 0.34 * math.sin(math.pi * (0.15 + 0.7 * t)), 6, 4
        )
    for z, r in ((-8.9, 4.5), (-2.6, 3.6)):
        zring(p, "Gold", z - 0.1, z + 0.55, r - 1.0, r, 0.15)
    for i in range(16):
        p.bolt(frame(P3(TAU * i / 16, 3.05, -2.05), X, Y), 0, 0, 0, 0.24, "Gold")
    # ---- the lower swash plate on three jacks
    zring(p, "Primary", -1.0, -0.35, 1.8, 4.2, 0.2)
    zring(p, "Accent", -0.82, -0.52, 4.1, 4.45, 0.08)
    for i in range(3):
        a = TAU * i / 3 + 0.5
        p.piston(P3(a, 4.6, -4.8), P3(a, 3.8, -0.9), 0.48, 0.4)
        p.slab("Gold", frame(P3(a, 2.4, -5.1), P3(a, 1), Z), box(0, -0.5, 2.6, 0.6, 0.25), 0.7, 0.14, both=True)
    # ---- the sun: still, in the hollow of the hub, inside its golden net
    spun(p, "Hardware", (0, 0, -2.0), (0, 0, SUN - 2.8), [(0, 1.0), (1, 1.0)], 16)
    ball = b.node("keepsun", soft=0)  # fine all over, because its fire is painted on its points
    rows = ((0, 0.2), (0.08, 1.75), (0.15, 2.3), (0.22, 2.7), (0.3, 2.97), (0.38, 3.13), (0.5, 3.22), (0.62, 3.13), (0.7, 2.97), (0.78, 2.7), (0.85, 2.3), (0.92, 1.75), (1, 0.2))
    ball.loft("Glow", FLAT, [[tuple(P3(TAU * i / 36, r, SUN - 3.2 + 6.4 * e)) for i in range(36)] for e, r in rows])
    lattice(p)

    # ======== what spins ========
    f = b.node("fan", soft=0)
    zring(f, "Primary", 0.0, 0.6, 2.0, 4.1, 0.16)  # the upper swash plate
    zring(f, "Hardware", -0.2, HIGH - 0.6, 1.15, 1.7, 0.1, 32)  # the hollow mast
    zring(f, "Gold", 1.0, 1.35, 1.6, 2.05, 0.08, 32)
    # the nave of the wheel: white and gold rings round the sun
    zring(f, "Primary", HIGH - 1.2, HIGH + 0.9, 4.7, 6.3, 0.35, 60)
    zring(f, "Gold", HIGH + 0.85, HIGH + 1.3, 4.75, 5.3, 0.12, 60)
    zring(f, "Gold", HIGH - 0.25, HIGH + 0.2, 6.2, 6.7, 0.12, 60)
    zring(f, "Glow", HIGH + 0.88, HIGH + 1.08, 5.55, 5.85, 0.03, 60)
    zring(f, "Accent", HIGH - 1.75, HIGH - 1.15, 3.5, 5.6, 0.16, 60)
    for i in range(6):  # spokes of the chariot wheel under the sun
        a = TAU * i / 6 + TAU / 12
        f.bent("Gold", [P3(a, 1.5, HIGH - 1.7), P3(a, 4.9, HIGH - 1.2)], [0.7, 1.4], 0.6, (0, 0, 1))
    for i in range(6):  # small points of the corona between the blades
        a = TAU * (i + 0.5) / 6
        side = P3(a + math.pi / 2, 1)
        pts = [P3(a, 6.2, HIGH + 0.3), P3(a, 8.6, HIGH + 0.25), P3(a, 12.6, HIGH + 0.15)]
        f.bent("Gold", pts, [3.0, 1.7, 0.08], 0.55, list(side for _ in pts))
        pipe(f, "Glow", [P3(a, 6.6, HIGH + 0.68), P3(a, 10.6, HIGH + 0.55)], lambda t: 0.3 - 0.2 * t, 6, 1)
        for d in (-0.19, 0.19):
            f.bent(
                "Accent",
                [P3(a + d, 6.2, HIGH + 0.2), P3(a + d, 8.0, HIGH + 0.2), P3(a + d * 1.1, 9.6, HIGH + 0.1)],
                [1.1, 0.7, 0.05],
                0.34,
                side,
            )
            f.bolt(frame(P3(a + d, 5.9, HIGH + 0.9), X, Y), 0, 0, 0, 0.24, "Detail")
    for i in range(6):
        turn = Matrix.Rotation(TAU * i / 6, 4, "Z")
        with f.placed(turn):
            (long_blade if i % 2 == 0 else flame_blade)(f)
    for i in range(3):  # pitch links
        a = TAU * i / 3 + 0.45
        lo, hi = P3(a, 3.7, 0.55), P3(a + 0.12, 5.1, HIGH - 1.0)
        spun(f, "Detail", lo, hi, [(0, 0.3), (1, 0.3)], 8)
        for v in (lo, hi):
            spun(f, "Accent", v - Vector((0, 0, 0.35)), v + Vector((0, 0, 0.35)), [(0, 0.3), (0.3, 0.5), (0.7, 0.5), (1, 0.3)], 8)
    balance(b, "fan")
    b.spots["sun"] = [0, 0, SUN]
    b.spots["tips"] = [[29.7, 0, HIGH], [22.8, list(FLAME.at(22.8))[1], HIGH]]
    b.shine = dict(Primary=(0.15, 0.46), Accent=(0.9, 0.4), Gold=(0.9, 0.44), Hardware=(0.8, 0.4), Detail=(0.85, 0.3))
    return b
