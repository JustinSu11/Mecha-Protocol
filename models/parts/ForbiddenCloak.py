"""ForbiddenCloak, "Never Was". Forbidden cloak. A small world floats between two shells and is being erased: half of it is land, sea, woods
and a town with lit windows, the other half only the lines of a globe. The same happens to the part: one shell is black glass with gold,
the other is drawn in light with faint panes and a few last plates. The world is cut open where it is taken: earth, rock and a hot
core. The mech is at -z, the world turns on its own."""

import itertools

from mathutils import kdtree

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#151024", Secondary="#2b1c4a", Accent="#d7a94e", Hardware="#0b0912", Detail="#9a93b4", Gold="#e3c58a",
    Ivory="#eceaf8", Copper="#1f9e46", Rock="#5d4f74", Foam="#22c4d4", Red="#e0553c", Void="#1249c4",
)  # fmt: skip
ALL = ("Primary", "Secondary", "Accent", "Hardware", "Detail", "Gold", "Ivory", "Copper", "Rock", "Foam", "Red", "Void")
MESHES = {
    # the little world and its moon turn together, land and light
    "Secondary.HaloA": [("planet", ALL), ("moonlet", ALL)],
    "Glow.HaloA": [("pwire*", ("Glow",)), ("pedge*", ("Glow",)), ("pcore", ("Glow",)), ("pwin", ("Glow",))],
    # the faint panes of the erased shell: a mesh of their own, so that the game can make them see-through
    "Detail": [("pane", ALL)],
    "Glow": [("*", ("Glow",))],
    "Accent": [("*", ("Accent", "Gold", "Copper", "Red"))],
    "Primary": [("*", ("Primary", "Secondary", "Hardware", "Detail", "Ivory", "Rock", "Foam", "Void"))],
}
GLOW = "#f2e8ff"
# In Roblox the panes are thin neon that one can see through. Anything less clear turns the drawn shell into a solid sheet.
MATERIALS = {"Detail": "Neon"}
CLEAR = {"Detail": 0.86}
PLAIN = 12000

CENTER = Vector((0.0, 0.0, 0.7))
R = 3.75
CYAN, MAGENTA, WARM = (0.08, 0.66, 1.0), (1.0, 0.1, 0.85), (1.0, 0.76, 0.36)
# The faint grid of what is gone from the world. Brighter, it looks like a cage around it.
GRID = (0.12, 0.5, 0.68)
# The way the erasing comes from, and how far from the middle it has got
TAKEN = Vector((0.88, 0.2, 0.42)).normalized()
REACHED = 0.3
WHITE = (1.0, 0.97, 1.0)


# The points of the lines that are drawn in magenta, and how much the build squeezed them. `build` fills both.
_magenta, _squeeze = None, [1, 1, 1]


def _shade(at, _normal):
    built = Vector([at[i] / _squeeze[i] for i in range(3)])
    d = built - CENTER
    if d.length < 4.62:
        deep = d.dot(TAKEN) - REACHED
        if d.length < 2.2 and 0.0 < deep < 0.3:  # the core in the cut
            r = d.length
            color = (1.0, 0.97, 0.75) if r < 0.85 else (1.0, 0.76, 0.2) if r < 1.4 else (1.0, 0.36, 0.06)
        elif deep < -0.1:
            color = WARM  # the town
        elif d.length > 3.4 and deep < 0.62:  # the cut: white where it burns, then magenta, then cyan
            color = WHITE if deep < 0.09 else MAGENTA if deep < 0.3 else CYAN
        elif 3.7 < d.length < 3.84:
            color = GRID
        else:
            color = CYAN
    else:
        color = MAGENTA if _magenta.find(built)[2] < 0.004 else CYAN
    return tuple(min(1, a / b) for a, b in zip(linear(coded_neon(color)), linear(GLOW)))


SHADES = {"Glow": _shade}


def D(deg):
    return math.radians(deg)


def aim(x, y, z):
    return Vector((x, y, z)).normalized()


# Where the things on the world are
PEAKS, TOWN, TOWN2, WOODS = aim(-0.42, -0.3, 0.86), aim(-0.76, -0.64, 0.08), aim(-0.55, 0.8, 0.12), aim(-0.3, -0.65, -0.7)


def land(d):
    """How high above the sea the world is at a direction. Below zero is water."""
    c = noise.noise(d * 1.7 + Vector((3.1, 7.7, 1.3))) + 0.45 * noise.noise(d * 3.9 + Vector((9.0, 2.0, 5.0))) - 0.12
    for way, wide, much in ((PEAKS, 0.75, 0.7), (TOWN, 0.55, 0.6), (TOWN2, 0.5, 0.55), (WOODS, 0.6, 0.55)):
        c += much * max(0.0, 1 - d.angle(way) / wide)
    return c


def height(d):
    c = land(d)
    if c <= 0:
        return 0.0
    h = 0.07 + min(c, 0.5) * 0.18
    near = max(0.0, 1 - d.angle(PEAKS) / 0.82)
    if near:
        ridge = 1 - abs(noise.noise(d * 5.2 + Vector((1.0, 4.0, 2.0))))
        h += near**0.7 * 0.5 * max(0.0, ridge - 0.4) * 1.8
    return h


def ground(d, lift=0.0):
    return d * (R + height(d) + lift)


def erased(at):
    """Whether a spot of the world (from its middle) is gone: one clean cut."""
    return at.dot(TAKEN) > REACHED


def kept(d):
    """A spot of the ground: where it was cut off, it is pulled back onto the cut."""
    at = ground(d)
    if not erased(at):
        return at
    side = (d - TAKEN * d.dot(TAKEN)).normalized()
    r = R + height(side * math.sqrt(1 - (REACHED / R) ** 2) + TAKEN * (REACHED / R))
    return side * math.sqrt(r * r - REACHED * REACHED) + TAKEN * REACHED


def peak(q, d, high, wide, seed):
    """A crag: a ragged cone of rock with a cap of snow."""
    r = random.Random(seed)
    f = surface_frame(d, r.uniform(0, 6), -0.12)
    n = 9
    jag = [r.uniform(0.7, 1.3) for _ in range(n)]
    lean = (r.uniform(-0.1, 0.1), r.uniform(-0.1, 0.1))

    def ring_(k, extra=0.0):
        w = wide * (1 - k) ** 1.15 + 0.012
        return [
            (
                lean[0] * k + math.cos(TAU * i / n) * w * (jag[i] + (extra if i % 2 else -extra)),
                lean[1] * k + math.sin(TAU * i / n) * w * (jag[i] + (extra if i % 2 else -extra)),
                high * k,
            )
            for i in range(n)
        ]

    q.loft("Rock", f, [ring_(0), ring_(0.3, 0.14), ring_(0.62)])
    q.loft("Ivory", f, [ring_(0.56, 0.3), ring_(0.66, 0.12), ring_(1.0)])


def surface_frame(d, turn=0.0, lift=0.0):
    u = Vector((0, 0, 1)).cross(d)
    u = u.normalized() if u.length > 0.1 else Vector((1, 0, 0))
    v = d.cross(u)
    return frame(ground(d, lift), u, v) @ Matrix.Rotation(turn, 4, "Z")


def house(q, glow, f, w, l_, h, roof="Red", wall="Ivory"):
    """A house with a pitched roof and lit windows. In the frame `f`, z is up."""
    q.loft(
        wall,
        f,
        [
            [(x * w * k, y * l_ * k, z) for x, y in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
            for k, z in ((1.06, -0.12), (1.0, h))
        ],
    )
    q.loft(
        roof,
        f,
        [
            [(x * w * 0.62, y * l_ * k, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for k, z in ((0.6, h - 0.02), (0.03, h + w * 0.85))
        ],
    )
    q.loft(
        "Hardware",
        f,
        [
            [(x + w * 0.22, y + l_ * 0.2, z) for x, y in ((-0.04, -0.04), (0.04, -0.04), (0.04, 0.04), (-0.04, 0.04))]
            for z in (h, h + w * 0.7)
        ],
    )
    for sg in (1, -1):
        # a lit window in each slope of the roof, so that the town shines from above too
        glow.loft(
            "Glow",
            f,
            [
                [
                    (sg * (w * x + 0.0), l_ * y, h + w * 0.85 * (1 - x / 0.372) + d)
                    for x, y in ((0.13, -0.17), (0.25, -0.17), (0.25, 0.17), (0.13, 0.17))
                ]
                for d in (0.0, 0.05)
            ],
        )
        for x in (-0.23, 0.23):
            glow.loft(
                "Glow",
                f,
                [
                    [
                        (x * w + a, sg * (l_ * 0.5 + d), z)
                        for a, z in ((-w * 0.17, h * 0.18), (w * 0.17, h * 0.18), (w * 0.17, h * 0.8), (-w * 0.17, h * 0.8))
                    ]
                    for d in (0.0, 0.035)
                ],
            )
        glow.loft(
            "Glow",
            f,
            [
                [
                    (sg * (w * 0.5 + d), y, z)
                    for y, z in ((-l_ * 0.14, h * 0.28), (l_ * 0.14, h * 0.28), (l_ * 0.14, h * 0.7), (-l_ * 0.14, h * 0.7))
                ]
                for d in (0.0, 0.035)
            ],
        )


def world(b):
    rr = random.Random(12)
    q = b.node("planet", CENTER, soft=0)
    wc = b.node("pwire", CENTER, soft=0)
    win = b.node("pwin", CENTER, soft=0)
    edge = b.node("pedge", CENTER, soft=0)
    core = b.node("pcore", CENTER, soft=0)
    # ---- the ground and the sea, as far as they are still there
    ico = bmesh.new()
    bmesh.ops.create_icosphere(ico, subdivisions=6, radius=1)
    made = {}

    def vert(ch, d):
        key = (ch, round(d.x, 4), round(d.y, 4), round(d.z, 4))
        if key not in made:
            made[key] = q.mesh[ch].verts.new(kept(d))
        return made[key]

    for f in ico.faces:
        ds = [v.co.normalized() for v in f.verts]
        mid = sum(ds, Vector()).normalized()
        if all(erased(ground(d)) for d in ds):
            continue
        c, h = land(mid), height(mid)
        if c <= 0:
            ch = "Foam" if c > -0.09 else "Void"
        elif h > 0.72:
            ch = "Ivory"  # snow
        elif h > 0.3:
            ch = "Rock"
        elif c < 0.07:
            ch = "Gold"  # sand
        else:
            ch = "Copper"
        q.mesh[ch].faces.new([vert(ch, d) for d in ds])
    ico.free()
    # ---- the cut: the world sliced open, with the crust, the rock, the mantle and the hot core
    u = TAKEN.cross(Vector((0, 0, 1))).normalized()
    v = TAKEN.cross(u)
    n = 72

    def way(i):
        return u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n)

    def rim(i):
        d = way(i) * math.sqrt(1 - (REACHED / R) ** 2) + TAKEN * (REACHED / R)
        return math.sqrt((R + height(d)) ** 2 - REACHED**2)

    rims = [rim(i) for i in range(n)]

    def at(i, r, deep):
        return way(i) * r + TAKEN * (REACHED + deep)

    def annulus(part, ch, inner, outer, deep):
        bm = part.mesh[ch]
        rows = [[bm.verts.new(at(i, rr_(i), deep)) for i in range(n)] for rr_ in (inner, outer)]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((rows[0][i], rows[1][i], rows[1][j], rows[0][j]))

    def wavy(r, much, k):
        return lambda i: r + much * math.sin(i * TAU * k / n + r * 3)

    annulus(q, "Copper", lambda i: rims[i] - 0.14, lambda i: rims[i], 0.035)  # the grass on top
    annulus(q, "Gold", lambda i: rims[i] - 0.4, lambda i: rims[i] - 0.14, 0.03)  # earth
    annulus(q, "Hardware", lambda i: rims[i] - 0.5, lambda i: rims[i] - 0.4, 0.028)
    annulus(q, "Rock", wavy(2.72, 0.09, 9), lambda i: rims[i] - 0.5, 0.025)  # rock
    annulus(q, "Red", wavy(2.05, 0.06, 7), wavy(2.72, 0.09, 9), 0.03)  # mantle
    annulus(q, "Hardware", wavy(1.92, 0.04, 7), wavy(2.05, 0.06, 7), 0.035)
    annulus(core, "Glow", lambda i: 1.4, wavy(1.92, 0.04, 7), 0.1)
    annulus(core, "Glow", lambda i: 0.85, lambda i: 1.4, 0.14)
    annulus(core, "Glow", lambda i: 0.02, lambda i: 0.85, 0.18)
    for k in range(3):  # stones in the rock, seams of fire in the mantle
        for i in range(k * 3, n, 12):
            r = 2.95 + 0.17 * k
            if r < rims[i] - 0.65:
                bead_(q, "Primary", at(i, r, 0.04), 0.1)
    for i in range(2, n, 8):
        pipe(core, "Glow", [at(i, 1.92, 0.08), at(i + 1, 2.3, 0.08), at(i, 2.55 + 0.1 * (i % 3), 0.08)], 0.04, 3, 1)
    # the burning edge: a thick white line, a magenta one and a thin cyan one
    for k, (deep, r, out) in enumerate(((0.04, 0.1, 0.02), (0.2, 0.06, 0.12), (0.4, 0.028, 0.2))):
        pipe(edge, "Glow", [at(i % n, rims[i % n] + out, deep) for i in range(n + 1)], r, 6, 1)
    # ---- the pieces that have just broken off: big at the edge, small further out
    count = 0
    while count < 20:
        i = rr.randrange(n)
        far = (count / 20) ** 1.3
        c_ = at(i, rims[i] * (1.0 - 0.08 * far) + rr.uniform(-0.2, 0.15), 0.55 + 1.0 * far + rr.uniform(-0.1, 0.1))
        if (c_.length > 4.55) or way(i).x < -0.95:
            continue
        count += 1
        size = 0.26 * (1 - far) + 0.07
        ch = ("Copper", "Gold", "Rock", "Copper", "Void")[count % 5]
        fr = Matrix.Translation(c_) @ Matrix.Rotation(rr.uniform(0, 1.2), 4, aim(rr.gauss(0, 1), rr.gauss(0, 1), rr.gauss(0, 1)))
        q.slab(ch, fr @ Matrix.Translation((0, 0, -size)), box(-size, -size, size, size), size * 2, size * 0.22, True)
    # ---- the lines of what is gone: a clean globe grid
    for lon in range(0, 360, 30):
        run = []
        for k in range(61):
            lat = -88 + 176 * k / 60
            d = Vector((math.cos(D(lat)) * math.cos(D(lon)), math.cos(D(lat)) * math.sin(D(lon)), math.sin(D(lat))))
            if d.dot(TAKEN) * R > REACHED + 0.75:
                run.append(d * (R + 0.02))
            else:
                if len(run) > 1:
                    pipe(wc, "Glow", run, 0.024, 3, 1)
                run = []
        if len(run) > 1:
            pipe(wc, "Glow", run, 0.024, 3, 1)
    for lat in (-60, -30, 0, 30, 60):
        run = []
        for k in range(121):
            lon = k * 3
            d = Vector((math.cos(D(lat)) * math.cos(D(lon)), math.cos(D(lat)) * math.sin(D(lon)), math.sin(D(lat))))
            if d.dot(TAKEN) * R > REACHED + 0.75:
                run.append(d * (R + 0.02))
            else:
                if len(run) > 1:
                    pipe(wc, "Glow", run, 0.024, 3, 1)
                run = []
        if len(run) > 1:
            pipe(wc, "Glow", run, 0.024, 3, 1)
    # ---- the range
    r2 = random.Random(14)
    u = Vector((0, 0, 1)).cross(PEAKS).normalized()
    v = PEAKS.cross(u)
    for i, (a, c_, high, wide) in enumerate(
        (
            (0, 0, 1.3, 0.62),
            (0.3, -0.1, 0.95, 0.48),
            (-0.3, 0.08, 0.9, 0.5),
            (0.12, 0.3, 0.8, 0.45),
            (-0.16, -0.28, 0.65, 0.4),
            (0.5, 0.12, 0.55, 0.34),
            (-0.52, -0.06, 0.5, 0.34),
            (-0.05, -0.45, 0.4, 0.28),
        )
    ):
        d = (PEAKS + u * a + v * c_).normalized()
        if not erased(ground(d)):
            peak(q, d, high, wide, i + 3)
    # ---- the two towns
    for way, count, seed in ((TOWN, 11, 3), (TOWN2, 7, 8)):
        r2 = random.Random(seed)
        placed = [way]
        u = Vector((0, 0, 1)).cross(way).normalized()
        v = way.cross(u)
        tries = 0
        while len(placed) <= count and tries < 600:
            tries += 1
            d = (way + u * r2.uniform(-0.55, 0.55) + v * r2.uniform(-0.4, 0.4)).normalized()
            if erased(ground(d)) or land(d) < 0.04 or any(d.angle(o) < 0.16 for o in placed):
                continue
            placed.append(d)
            house(
                q,
                win,
                surface_frame(d, r2.uniform(-0.3, 0.3)),
                r2.uniform(0.3, 0.38),
                r2.uniform(0.46, 0.62),
                r2.uniform(0.34, 0.54),
                r2.choice(("Red", "Red", "Secondary", "Gold")),
                "Gold" if len(placed) % 3 else "Ivory",
            )
        # the church in the middle, with its tower
        f = surface_frame(way)
        house(q, win, f, 0.46, 0.8, 0.6)
        t = f @ Matrix.Translation((0, 0.55, 0))
        house(q, win, t, 0.3, 0.3, 1.35, "Secondary")
    # lamps along the streets
    r3 = random.Random(31)
    for way, count in ((TOWN, 26), (TOWN2, 14)):
        u = Vector((0, 0, 1)).cross(way).normalized()
        v = way.cross(u)
        for i in range(count):
            d = (way + u * r3.uniform(-0.5, 0.5) + v * r3.uniform(-0.34, 0.34)).normalized()
            if not erased(ground(d)) and land(d) > 0.02:
                bead_(win, "Glow", ground(d, 0.09), 0.055)
    # ---- woods of firs
    r2 = random.Random(5)
    placed = []
    tries = 0
    while len(placed) < 108 and tries < 9000:
        tries += 1
        d = aim(r2.gauss(0, 1), r2.gauss(0, 1), r2.gauss(0, 1))
        if d.angle(WOODS) > 0.8 and (noise.noise(d * 2.6 + Vector((4, 4, 4))) < 0.22):
            continue
        if (
            erased(ground(d))
            or land(d) < 0.08
            or height(d) > 0.55
            or d.angle(TOWN) < 0.55
            or d.angle(TOWN2) < 0.44
            or d.angle(PEAKS) < 0.42
            or any(d.angle(o) < 0.09 for o in placed)
        ):
            continue
        placed.append(d)
        s = r2.uniform(0.9, 1.4)
        foot = ground(d, -0.05)
        q.turned("Copper", foot, foot + d * 0.52 * s, [(0, 0.05), (0.2, 0.17 * s), (0.52, 0.07 * s), (0.55, 0.13 * s), (1, 0.008)], 5)
    # ---- boats on what is left of the sea
    r2 = random.Random(9)
    boats = []
    tries = 0
    while len(boats) < 5 and tries < 4000:
        tries += 1
        d = aim(r2.gauss(0, 0.5), r2.gauss(-1, 0.5), r2.gauss(0, 0.6))
        if erased(ground(d, 0.2)) or land(d) > -0.14 or any(d.angle(o) < 0.3 for o in boats):
            continue
        boats.append(d)
        f = surface_frame(d, r2.uniform(0, 6))
        q.loft(
            "Red",
            f,
            [
                [(-0.07 * k, -0.2 * k, z), (0.07 * k, -0.2 * k, z), (0.08 * k, 0.08 * k, z), (0, 0.24 * k, z), (-0.08 * k, 0.08 * k, z)]
                for k, z in ((0.7, 0.0), (1.0, 0.09))
            ],
        )
        q.loft(
            "Ivory",
            f,
            [
                [(-0.012, y, z), (0.012, y, z), (0.012, y + w, z), (-0.012, y + w, z)]
                for y, w, z in ((-0.14, 0.27, 0.11), (-0.02, 0.04, 0.42))
            ],
        )


def bead_(q, ch, c, r):
    """A small cut stud: round enough at its size, at a fraction of a ball's triangles."""
    q.turned(
        ch, c - Vector((0, 0, r)), c + Vector((0, 0, r)), [(0, r * 0.25), (0.18, r * 0.82), (0.5, r), (0.82, r * 0.82), (1, r * 0.25)], 7
    )


def shell_point(side, az, z, off=0.0):
    """A point of one of the two shells, at an angle from its middle (in degrees, plus is forward) and a height."""
    k = min(1.0, max(0.0, (z + 5.2) / 12.0))
    r = 5.05 + 1.15 * math.sin(math.pi * k**0.85) + off
    return Vector((side * math.cos(D(az)) * r, math.sin(D(az)) * r, z))


# The plates of a shell: their corners as (angle, height), from the lower left around, and how far they stand out
PLATES = [
    ([(-44, -4.3), (-18, -5.2), (-18, -2.3), (-46, -1.7)], 0.0),
    ([(-15, -5.3), (15, -5.3), (15, -2.9), (0, -1.8), (-15, -2.9)], 0.16),
    ([(18, -5.2), (44, -4.3), (46, -1.7), (18, -2.3)], 0.0),
    ([(-46, -1.4), (-18, -2.0), (-18, 3.0), (-46, 2.2)], 0.0),
    ([(-15, -2.5), (0, -1.4), (15, -2.5), (15, 3.3), (0, 4.4), (-15, 3.3)], 0.18),
    ([(18, -2.0), (46, -1.4), (46, 2.2), (18, 3.0)], 0.0),
    ([(-45, 2.5), (-18, 3.3), (-18, 5.9), (-34, 4.9)], 0.0),
    ([(-15, 3.7), (0, 4.8), (15, 3.7), (10, 5.7), (0, 6.85), (-10, 5.7)], 0.14),
    ([(18, 3.3), (45, 2.5), (34, 4.9), (18, 5.9)], 0.0),
]


def loop_of(corners, per=5):
    out = []
    for i, a in enumerate(corners):
        b_ = corners[(i + 1) % len(corners)]
        out += [(a[0] + (b_[0] - a[0]) * k / per, a[1] + (b_[1] - a[1]) * k / per) for k in range(per)]
    return out


def glass_plate(q, side, corners, out, origin=None):
    """A thick pane of black glass with its faces cut like a stone, gold along the cuts and a gold frame."""
    origin = origin or Vector((0, 0, 0))
    edge = loop_of(corners)
    n = len(edge)
    mid = (sum(c[0] for c in corners) / len(corners), sum(c[1] for c in corners) / len(corners))

    def at(k, i, off):
        return shell_point(side, mid[0] + (edge[i][0] - mid[0]) * k, mid[1] + (edge[i][1] - mid[1]) * k, out + off) - origin

    def band(ch, rows):
        bm = q.mesh[ch]
        rings = [[bm.verts.new(at(k, i, off)) for i in range(n)] for k, off in rows]
        for low, high in itertools.pairwise(rings):
            for i in range(n):
                face_ = (low[i], low[(i + 1) % n], high[(i + 1) % n], high[i])
                bm.faces.new(face_)

    band("Primary", [(0.03, -0.3), (0.5, -0.3), (1.0, -0.3), (1.0, 0.18), (0.93, 0.34), (0.5, 0.46), (0.03, 0.6)])
    pipe(q, "Accent", [at(0.99, i % n, 0.3) for i in range(n + 1)], 0.115, 6, 1)
    pipe(q, "Gold", [at(0.72, i % n, 0.44) for i in range(n + 1)], 0.045, 5, 1)
    for c in range(len(corners)):
        i = c * 5
        pipe(q, "Accent", [at(k, i, o) for k, o in ((0.05, 0.63), (0.5, 0.5), (0.93, 0.39), (1.0, 0.33))], 0.05, 5, 1)
        bead_(q, "Gold", at(0.93, i, 0.34), 0.17)
        for k in (0.33, 0.67):  # ribs and rivets inside
            bead_(q, "Detail", at(0.82, i + int(5 * k), -0.31), 0.1)
    for i in range(0, n, 5):
        pipe(q, "Secondary", [at(k, i, -0.36) for k in (0.02, 0.5, 0.97)], 0.11, 6, 1)
    pipe(q, "Secondary", [at(0.62, i % n, -0.34) for i in range(n + 1)], 0.09, 5, 1)
    # a jewel in the middle
    c0 = shell_point(side, mid[0], mid[1], out + 0.56) - origin
    way = Vector((c0.x + origin.x, c0.y + origin.y, 0)).normalized()
    q.turned("Gold", c0, c0 + way * 0.2, [(0, 0.34), (0.5, 0.36), (1, 0.24)], 6)
    q.turned("Glow", c0 + way * 0.16, c0 + way * 0.3, [(0, 0.17), (1, 0.05)], 6)


def drawn_plate(wc, wm, pane, side, corners, out, solid):
    """A pane that is gone: its edges and its cuts are left in light, and a faint sheet between them."""
    edge = loop_of(corners)
    n = len(edge)
    mid = (sum(c[0] for c in corners) / len(corners), sum(c[1] for c in corners) / len(corners))

    def at(k, i, off):
        return shell_point(side, mid[0] + (edge[i % n][0] - mid[0]) * k, mid[1] + (edge[i % n][1] - mid[1]) * k, out + off)

    pipe(wc, "Glow", [at(0.97, i, 0.3) for i in range(n + 1)], 0.065, 5, 1)
    for c in range(len(corners)):
        pipe(wm, "Glow", [at(k, c * 5, o) for k, o in ((0.04, 0.3), (0.5, 0.3), (0.97, 0.3))], 0.022, 3, 1)
        bead_(wc, "Glow", at(0.97, c * 5, 0.3), 0.13)
    if not solid:
        bm = pane.mesh["Void"]
        rows = [[bm.verts.new(at(k, i, 0.12)) for i in range(n)] for k in (0.93, 0.62, 0.31)]
        middle = bm.verts.new(shell_point(side, mid[0], mid[1], out + 0.12))
        for low, high in itertools.pairwise(rows):
            for i in range(n):
                bm.faces.new((low[i], low[(i + 1) % n], high[(i + 1) % n], high[i]))
        for i in range(n):
            bm.faces.new((rows[-1][i], rows[-1][(i + 1) % n], middle))


# The outline of a whole shell, as (angle, height)
RIM = [(-46, -1.7), (-44, -4.3), (-18, -5.3), (0, -5.45), (18, -5.3), (44, -4.3), (46, -1.7), (46, 2.2), (34, 4.9), (18, 5.9), (10, 5.8),
       (0, 6.9), (-10, 5.8), (-18, 5.9), (-34, 4.9), (-46, 2.2)]  # fmt: skip


def drawn_rim(wc, wm, side):
    """The main edge of the erased shell, thick and doubled so that it has a body from every side."""
    edge = loop_of(RIM, 4)
    outer = [shell_point(side, a, z, 0.42) for a, z in edge]
    inner = [shell_point(side, a, z, -0.3) for a, z in edge]
    pipe(wc, "Glow", outer + outer[:1], 0.17, 7, 1)
    pipe(wm, "Glow", inner + inner[:1], 0.1, 5, 1)
    for i in range(0, len(edge), 4):
        pipe(wc, "Glow", [inner[i], outer[i]], 0.08, 5, 1)


def build():
    b = Remake("ForbiddenCloak", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    rr = random.Random(7)
    V_ = Vector
    world(b)
    wc = b.node("swireC", soft=0)
    wm = b.node("swireM", soft=0)

    # ---- the shell that is still there
    for corners, out in PLATES:
        glass_plate(p, -1, corners, out)
    # ---- the shell that is only drawn: three last plates hold, the rest are faint panes
    pane = b.node("pane", soft=0)
    for i, (corners, out) in enumerate(PLATES):
        solid = i in (1, 2, 5)
        drawn_plate(wc, wm, pane, 1, corners, out, solid)
        if solid:
            glass_plate(p, 1, corners, out)
    drawn_rim(wc, wm, 1)

    # ---- the stand of the globe: a brass meridian with its scale. Past the top it goes on only in light
    def mer(deg, r):
        return CENTER + V_((math.sin(D(deg)) * r, 0, math.cos(D(deg)) * r))

    pipe(p, "Accent", [mer(-180 + 180 * i / 36, 4.68) for i in range(37)], 0.18, 8, 1)
    pipe(p, "Gold", [mer(-180 + 180 * i / 36, 4.92) for i in range(37)], 0.07, 6, 1)
    for i in range(1, 24):
        a = -180 + 7.5 * i
        pipe(p, "Ivory", [mer(a, 4.66), mer(a, 4.96 if i % 3 == 0 else 4.87)], 0.045, 5, 1)
    pipe(wc, "Glow", [mer(180 * i / 36, 4.66) for i in range(37)], 0.05, 5, 1)
    pipe(wm, "Glow", [mer(180 * i / 36, 4.92) for i in range(37)], 0.03, 4, 1)
    for a in (0, 180):
        p.turned("Gold", mer(a, 3.55), mer(a, 5.0), [(0, 0.12), (0.45, 0.14), (0.55, 0.4), (0.72, 0.4), (0.8, 0.2), (1, 0.1)], 12)
    # the arms that hold the two shells to the meridian and the plate
    for side in (1, -1):
        for az in (-30, 30):
            foot = shell_point(side, az, -4.6, -0.1)
            path = [V_((side * 2.2, foot.y * 0.6, -6.1)), V_((foot.x * 0.8, foot.y * 0.95, -5.6)), foot]
            if side < 0:
                p.horn("Primary", path, [0.55, 0.42, 0.3], 6, 0.75)
                pipe(p, "Accent", [v + V_((0, 0, 0.36)) for v in path], 0.08, 6, 4)
            else:
                pipe(wc, "Glow", path, 0.16, 6, 4)
                pipe(wm, "Glow", [v + V_((0, 0.35 if az > 0 else -0.35, 0.1)) for v in path], 0.04, 4, 4)
    spun(p, "Primary", (0, 0, -6.2), (0, 0, -4.0), [(0, 1.5), (0.18, 1.5), (0.3, 0.8), (0.5, 0.5), (0.62, 0.75), (0.72, 0.4), (1, 0.3)], 8)
    spun(p, "Accent", (0, 0, -5.75), (0, 0, -5.55), [(0, 1.05), (0.5, 1.2), (1, 0.95)], 16)
    spun(p, "Accent", (0, 0, -5.0), (0, 0, -4.82), [(0, 0.65), (0.5, 0.82), (1, 0.6)], 16)

    # ---- splinters of the black shell hang loose over the slit, where it is coming apart
    for i, (x, y, z, w) in enumerate(
        (
            (-2.6, -3.4, 6.0, 0.55),
            (-1.5, 3.6, 6.3, 0.42),
            (-3.4, -5.4, -3.6, 0.5),
            (-3.2, 5.6, -3.2, 0.42),
            (0.9, -2.2, 6.55, 0.3),
            (-6.1, -3.9, 4.6, 0.36),
        )
    ):
        q = b.node(f"backsh{i}", (x, y, z), soft=0)
        f = frame((0, 0, 0), aim(1, 0.3 * (i % 3 - 1), 0.4), aim(-0.3, 0.6, 1))
        outline = [(-w, -w * 0.2), (-w * 0.1, -w * 0.8), (w * 0.9, -w * 0.3), (w * 0.4, w * 1.3), (-w * 0.6, w * 0.5)]
        q.slab("Primary", f, outline, 0.3, 0.09, True)
        pipe(q, "Accent", [f @ Vector((a, c_, 0.3)) for a, c_ in outline + outline[:1]], 0.055, 5, 1)
        q.turned("Glow", f @ Vector((0, 0, 0.27)), f @ Vector((0, 0, 0.36)), [(0, w * 0.2), (1, w * 0.05)], 5)
    # ---- the plate that goes on the mech: half black glass and gold, half only lines
    outline = [
        (-4.9, -3.3),
        (-3.6, -4.6),
        (0.4, -4.6),
        (1.4, -3.0),
        (0.3, -1.5),
        (1.9, 0.2),
        (0.6, 1.9),
        (1.7, 3.2),
        (0.8, 4.6),
        (-3.6, 4.6),
        (-4.9, 3.3),
    ]
    p.slab("Primary", frame((0, 0, -7), X, Y), outline, 0.8, 0.16)
    p.band("Accent", frame((0, 0, -7), X, Y), outline, 0.22, 0.52, 0.8, 0.14)
    p.slab("Secondary", frame((-1.9, 0, -6.2), X, Y), box(-2.1, -3.4, 2.0, 3.4, 0.9), 0.16, 0.05)
    for y in (-3.0, -1.0, 1.0, 3.0):
        p.bolt(frame((-3.55, y, -6.04), X, Y), 0, 0, 0, 0.24)
        pipe(p, "Gold", [(-3.1, y, -6.0), (-1.2, y * 0.6, -6.0), (-0.2, y * 0.3, -6.0)], 0.06, 6, 1)
    # the lines of the plate keep their shape in the plain model too, or they break up into dashes there
    kc, km = b.node("keeplc", soft=0), b.node("keeplm", soft=0)
    for k, (y0, y1) in enumerate(((-4.6, -1.6), (0.3, 4.6))):
        for side_y in (y0, y1):
            pipe(kc, "Glow", [(0.6 if k else 0.8, side_y, -6.6), (3.7, side_y, -6.6), (4.9, side_y * 0.72, -6.6)], 0.055, 4, 1)
    pipe(kc, "Glow", [(4.9, -3.3, -6.6), (4.9, 3.3, -6.6)], 0.055, 4, 1)
    for x in (1.9, 3.1, 4.2):
        pipe(km, "Glow", [(x, -4.3 + max(0, x - 3.7), -6.6), (x, 4.3 - max(0, x - 3.7), -6.6)], 0.03, 4, 1)
    for y in (-3.0, -1.0, 1.0, 3.0):
        pipe(km, "Glow", [(1.2, y, -6.6), (4.9, y, -6.6)], 0.03, 4, 1)
    for i in range(9):  # the last cubes of the plate
        x, y, s = rr.uniform(0.6, 4.4) * (1 - 0.3 * rr.random()), rr.uniform(-4.2, 4.2), rr.uniform(0.2, 0.42)
        p.slab("Primary", frame((x, y, -7), X, Y), box(-s, -s, s, s), 0.4 + rr.random() * 0.4, 0.07)

    # ---- the little moon of the little world, half of it lines too
    m = b.node("moonlet", CENTER, soft=0)
    at = V_((1.0, -2.6, -3.6)).normalized() * 5.0
    m.ball("Ivory", at, 0.42, 12)
    for i in range(7):
        d = aim(rr.gauss(0, 1), rr.gauss(-1, 0.5), rr.gauss(0, 1))
        m.turned("Detail", at + d * 0.36, at + d * 0.45, [(0, 0.1), (0.7, 0.13), (1, 0.07)], 6)

    global _magenta, _squeeze
    points = [v.co.copy() for q in (wm, km) for v in q.mesh["Glow"].verts]
    # the jewels of the black shell glow magenta too
    points += [v.co.copy() for v in p.mesh["Glow"].verts]
    _magenta = kdtree.KDTree(len(points))
    for i, at_ in enumerate(points):
        _magenta.insert(at_, i)
    _magenta.balance()
    _squeeze = b.squeezed

    for n_ in b.nodes:
        n_[1].bevel = 0
    u = TAKEN.cross(Vector((0, 0, 1))).normalized()
    v = TAKEN.cross(u)
    takes = []
    for i in range(24):
        a = TAU * i / 24 + rr.uniform(-0.1, 0.1)
        takes.append(list(CENTER + (u * math.cos(a) + v * math.sin(a)) * math.sqrt(R * R - REACHED**2) + TAKEN * (REACHED + 0.3)))
    b.round = (0, 1)
    b.spots.update(
        mid=list(CENTER),
        taken=list(TAKEN),
        takes=takes,
        shell=[list(shell_point(1, rr.uniform(-42, 42), rr.uniform(-4, 5.5), 0.3)) for _ in range(40)],
    )
    b.shine = dict(
        Primary=(0.45, 0.14),
        Secondary=(0.35, 0.3),
        Accent=(0.95, 0.24),
        Gold=(0.8, 0.3),
        Detail=(0.9, 0.25),
        Hardware=(0.4, 0.4),
        Ivory=(0.02, 0.5),
        Copper=(0.05, 0.6),
        Rock=(0.1, 0.65),
        Foam=(0.1, 0.25),
        Void=(0.2, 0.15),
        Red=(0.1, 0.45),
    )
    return b
