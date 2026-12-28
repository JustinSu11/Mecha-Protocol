"""CataclysmCloak, "Fata Morgana". The mirage cloak: thin sheets heated until the air bends light, stacked white hot in two frames of
teal steel and brass. Behind each slit hangs a mirage: a bright banded sky with a violet castle upside down in it, the horizon, and
under it the castle's pale upright twin. Current climbs the copper bus bars from the transformer in the
foot through stacks of white insulators into the sheets. Loose sheets float around the part. The mech is at -z, y is forward."""

from kit.remake import *  # noqa: F403
from kit.remake import coded_neon, linear

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#14646c",
    Accent="#d8a648",
    Copper="#d0774a",
    Ivory="#cfc3ac",
    Red="#ff3d70",
    Detail="#bdb6ac",
    Hardware="#14151a",
    Rock="#54434c",
)
ALL = ("Primary", "Accent", "Copper", "Ivory", "Red", "Detail", "Hardware", "Rock")
MESHES = {
    "Glow.HaloA": [("loose*", ("Glow",))],
    # every other band of the sky slides, so the air seems to waver
    "Glow.LawA": [("waver*", ("Glow",))],
    "Primary": [("*", ("Primary",))],
    "Accent": [("*", ("Accent", "Copper", "Ivory", "Red", "Detail"))],
    "Hardware": [("*", ("Hardware", "Rock"))],
    "Glow": [("*", ("Glow",))],
}
GLOW = "#ffffff"
PLAIN = 12000
# The frames of a stack: at these heights, and the three bays of sheets between them.
RINGS = (-4.55, -1.3, 2.35, 5.95)
HALF = 47


def mixed(steps, way):
    way = min(max(way, 0.0), 1.0) * (len(steps) - 1)
    i = min(int(way), len(steps) - 2)
    return tuple(a + (b - a) * (way - i) for a, b in zip(steps[i], steps[i + 1]))


# The picture of the mirage hangs behind each slit, at y = +-PANE. The horizon is its middle.
PANE, HORIZON, FOOT_Z, TOP_Z, WIDE = 1.55, 0.2, -4.0, 5.0, 2.7
# The sky from the horizon up, and the false water from the horizon down.
SKY = ((1.0, 0.97, 0.74), (1.0, 0.84, 0.36), (1.0, 0.64, 0.30), (1.0, 0.46, 0.46), (0.96, 0.38, 0.62))
WATER = ((0.93, 0.34, 0.36), (0.68, 0.14, 0.38), (0.46, 0.08, 0.40))
# The castle that hangs, from its rock down to its spires, and its twin that stands in the water.
HANGING = ((0.27, 0.05, 0.40), (0.50, 0.05, 0.36))
TWIN = ((1.0, 0.90, 0.80), (1.0, 0.70, 0.68))
# A hot sheet from its middle to its ends.
FOIL = ((1.0, 0.95, 0.66), (1.0, 0.76, 0.28), (1.0, 0.36, 0.36), (0.92, 0.10, 0.30), (0.45, 0.02, 0.18))


def heat(at):
    """The colors of everything that glows, as they look by day."""
    y = abs(at.y)
    if abs(at.x) < 3.2 and PANE - 0.2 < y < PANE + 0.6 and FOOT_Z - 0.2 < at.z < TOP_Z + 0.2:
        if y > PANE + 0.43:  # windows and gate
            return (1.0, 0.93, 0.55)
        up = at.z - HORIZON
        if y > PANE + 0.33:  # the line of the horizon
            return (1.0, 0.98, 0.84)
        if y > PANE + 0.09:
            return mixed(HANGING, 1 - up / 4.6) if up > 0 else mixed(TWIN, 1 + up / 4.2)
        return mixed(SKY, up / 5.0) if up > 0 else mixed(WATER, -up / 4.4)
    r = math.hypot(at.x, at.y)
    deep = radius(at.z) - r
    grain = noise.noise(Vector((at.x * 0.9, at.y * 0.9, at.z * 1.3)))
    if deep < -0.75 and at.z < 6.9:  # the loose sheets
        return mixed(FOIL, 0.34 + 1.1 * grain)
    off = abs(math.degrees(math.atan2(at.y, abs(at.x)))) / HALF
    # the lower edge of each sheet lies outside and glows, the upper edge is tucked away and darker
    return mixed(FOIL, off * 0.5 + min(max((deep - 0.3) / 0.7, 0), 1) * 0.55 + 0.1 * grain - 0.04)


SHADES = {"Glow": lambda at, _n: tuple(min(1, c) for c in linear(coded_neon(heat(at))))}


def radius(z):
    """A stack is waisted: the outline curves in, so it can never be mistaken for a ball."""
    return 5.3 + 0.95 * ((z - 0.7) / 5.4) ** 2


def at_(side, deg, r, z):
    a = math.radians(deg)
    return Vector((side * math.cos(a) * r, math.sin(a) * r, z))


def band(q, ch, side, a0, a1, r0, r1, z, high, n=20, wrinkle=0.0, seed=0.0, chamfer=0.06, follow=True):
    """A curved flat bar of a stack: from angle a0 to a1, from r0 to r1 studs inside the line of the stack, `high` thick."""
    rings_ = []
    for i in range(n + 1):
        deg = a0 + (a1 - a0) * i / n
        R = radius(z) if follow else 0.0
        dz = wrinkle * (noise.noise(Vector((i * 0.55, seed, 0.3))) * 2 + (0.5 if i % 2 else -0.5) * 0.5)
        c = min(chamfer, high * 0.35)
        shape = (
            (r0, -high / 2 + c),
            (r0 + c, -high / 2),
            (r1 - c, -high / 2),
            (r1, -high / 2 + c),
            (r1, high / 2 - c),
            (r1 - c, high / 2),
            (r0 + c, high / 2),
            (r0, high / 2 - c),
        )
        rings_.append([tuple(at_(side, deg, R + r, z + u + dz * (1 if r < R else 1))) for r, u in shape])
    q.loft(ch, FLAT, rings_)


def outline(q, ch, points, y0, y1):
    """A flat silhouette in the picture of the mirage: (x, z) points, from y0 to y1."""
    q.loft(ch, FLAT, [[(x, y, z) for x, z in points] for y in (y0, y1)])


def castle(q, face_, base, up, tall, lit):
    """A castle on a rock in the picture on the side face_ of y: up = -1 hangs it upside down from `base`. It is drawn with
    wide gaps between the towers and open arches, so that the sky shows through and the outline stays clear."""
    y0, y1 = face_ * (PANE + 0.14), face_ * (PANE + 0.28)

    def pt(x, z):
        return (x * 0.95, base + up * z * tall)

    def shape(points, front=0.0):
        outline(q, "Glow", [pt(x, z) for x, z in points], y0, y1 + face_ * front)

    def window(x, z, w, h):
        outline(
            q,
            "Glow",
            [pt(x - w, z), pt(x + w, z), pt(x + w, z + h * 0.65), pt(x, z + h), pt(x - w, z + h * 0.65)],
            face_ * (PANE + 0.46),
            face_ * (PANE + 0.5),
        )

    def bridge(x0, x1, spring, rise, top):
        """A wall with one pointed arch cut out of it."""
        n = 8
        for i in range(n):
            ends = []
            for j in (i, i + 1):
                u = j / n
                ends.append((x0 + (x1 - x0) * u, spring + rise * (1 - abs(2 * u - 1) ** 1.7)))
            shape([ends[0], ends[1], (ends[1][0], top), (ends[0][0], top)])
        shape([(x0, top), (x1, top), (x1, top + 0.14), (x0, top + 0.14)], 0.02)
        for i in range(3):
            x = x0 + (x1 - x0) * (i + 0.5) / 3
            shape([(x - 0.08, top + 0.12), (x + 0.08, top + 0.12), (x + 0.08, top + 0.3), (x - 0.08, top + 0.3)])

    def tower(x, w, high, roof, windows):
        shape([(x - w * 1.12, 0.3), (x + w * 1.12, 0.3), (x + w * 0.92, high), (x - w * 0.92, high)], 0.03)
        shape([(x - w * 1.38, high - 0.02), (x + w * 1.38, high - 0.02), (x + w * 1.38, high + 0.18), (x - w * 1.38, high + 0.18)], 0.05)
        # a slender spire with a hollow curve
        e = high + 0.16
        shape(
            [
                (x - w * 1.2, e),
                (x + w * 1.2, e),
                (x + w * 0.5, e + roof * 0.34),
                (x + 0.05, e + roof),
                (x - 0.05, e + roof),
                (x - w * 0.5, e + roof * 0.34),
            ],
            0.03,
        )
        if lit:
            for z in windows:
                window(x, z, min(0.12, w * 0.45), 0.4)

    # the rock: a small floating island whose underside ends in one point
    shape(
        [
            (-2.95, 0.34),
            (-2.0, 0.12),
            (-1.0, -0.12),
            (-0.25, -0.34),
            (0.05, -0.62),
            (0.45, -0.28),
            (1.3, -0.06),
            (2.2, 0.14),
            (2.95, 0.34),
            (2.5, 0.42),
            (-2.5, 0.42),
        ],
        0.04,
    )
    bridge(-2.35, -1.55, 0.4, 0.6, 1.2)
    bridge(1.5, 2.3, 0.4, 0.6, 1.2)
    bridge(-1.3, -0.4, 0.75, 0.95, 2.05)
    bridge(0.4, 1.25, 0.75, 0.95, 2.05)
    for x0, x1 in ((-1.42, -1.25), (1.2, 1.37)):
        shape([(x0, 0.3), (x1, 0.3), (x1, 2.0), (x0, 2.0)])
    tower(0.0, 0.46, 3.0, 1.55, (1.2, 2.15))
    tower(-1.45, 0.24, 2.55, 1.15, (1.75,))
    tower(1.4, 0.24, 2.15, 1.2, (1.4,))
    tower(-2.52, 0.24, 1.6, 0.95, (0.85,))
    tower(2.5, 0.24, 1.85, 0.9, (1.05,))
    if lit:
        window(0.0, 0.34, 0.24, 0.66)


def build():
    b = Remake("CataclysmCloak", (14, 14, 14), PAINTS, MESHES)
    p = b.main
    # everything has its own chamfers, and a second bevel over them cost the triangles that the cap then took from the whole mesh
    p.bevel = 0
    rr = random.Random(9)
    foils = b.node("foils", (0, 0, 0), None, 0)
    fine = b.node("fine", (0, 0, 0), None, 0, ornament=True)
    for side in (1, -1):
        # ---- the hot sheets: broad pleated silk that overlaps like shingles, so each shell is a closed wall
        for bay in range(3):
            z0, z1 = RINGS[bay] + 0.1, RINGS[bay + 1] - 0.1
            step = (z1 - z0) / 3
            for k in range(3):
                lo_, hi_ = z0 + step * k - (0.12 if k else 0), z0 + step * (k + 1) + 0.14
                rows = []
                for i in range(33):
                    deg = -HALF + 1 + (2 * HALF - 2) * i / 32
                    pleat = 0.13 * math.sin(i * math.pi / 2 + bay + 0.7 * k)
                    hem = 0.09 * math.sin(i * 0.8 + k * 2 + bay * 4 + side)
                    a, c = radius(lo_) - 0.28 + pleat, radius(hi_) - 0.92 + pleat * 0.5
                    rows.append(
                        [
                            tuple(at_(side, deg, a, lo_ + hem)),
                            tuple(at_(side, deg, a - 0.14, lo_ + hem)),
                            tuple(at_(side, deg, c - 0.14, hi_)),
                            tuple(at_(side, deg, c, hi_)),
                        ]
                    )
                foils.loft("Glow", FLAT, rows)
        # ---- the frames: four calm girders of teal steel, brass only at the two ends
        for i, z in enumerate(RINGS):
            end = i in (0, 3)
            high = 0.66 if end else 0.3
            band(p, "Primary", side, -HALF - 5, HALF + 5, -0.7 if end else -0.3, 0.3, z, high, 24, chamfer=0.12)
            if end:
                band(p, "Primary", side, -HALF, HALF, -1.8, -0.6, z + (0.16 if i else -0.16), 0.26, 24)
                band(p, "Accent", side, -HALF - 3, HALF + 3, 0.2, 0.46, z + (1 if i else -1) * (high / 2 - 0.05), 0.15, 24, chamfer=0.04)
                for j in range(6):
                    deg = -HALF + 8 + j * (2 * HALF - 16) / 5
                    n = at_(side, deg, 1, 0)
                    c = at_(side, deg, radius(z) + 0.28, z)
                    spun(fine, "Detail", c, c + n * 0.18, [(0, 0.16), (0.6, 0.15), (1, 0.09)], 6)
                for deg in (-31, 31):
                    band(p, "Red", side, deg - 8, deg + 8, 0.24, 0.42, z, 0.26, 6, chamfer=0.04)
        # ---- posts: one on each edge of the slit and one at the back of the stack
        for deg in (-HALF - 2, 0, HALF + 2):
            path = [at_(side, deg, radius(z) + 0.1, z) for z in [RINGS[0] + (RINGS[3] - RINGS[0]) * i / 20 for i in range(21)]]
            wide = at_(side, deg + 90, 1, 0)
            p.bent("Primary", path, [0.8 if deg else 0.9] * 21, 0.34, wide, 0.09)
            if deg:
                p.bent("Accent", [v + at_(side, deg, 0.2, 0) for v in path], [0.2] * 21, 0.14, wide, 0.04)
                for z in (-2.9, 0.55, 4.15):
                    c = at_(side, deg, radius(z) + 0.28, z)
                    p.slab(
                        "Accent",
                        face(c, at_(side, deg + 90, 1, 0), Z, at_(side, deg, 1, 0)),
                        box(-0.55, -0.3, 0.55, 0.3, 0.14),
                        0.2,
                        0.06,
                    )
        # ---- one copper bus bar up each outer quarter, on a dark insulator at each end
        for deg in (-27, 27):
            path = [at_(side, deg, radius(z) + 0.5, z) for z in [-5.4 + 10.8 * i / 24 for i in range(25)]]
            p.bent("Copper", path, [0.42] * 25, 0.2, at_(side, deg + 90, 1, 0), 0.06)
            for z in (RINGS[0], RINGS[3]):
                c = at_(side, deg, radius(z) + 0.55, z)
                spun(
                    p,
                    "Rock",
                    c - Vector((0, 0, 0.62)),
                    c + Vector((0, 0, 0.62)),
                    [(0, 0.2), (0.14, 0.36), (0.3, 0.22), (0.48, 0.4), (0.66, 0.22), (0.86, 0.36), (1, 0.2)],
                    12,
                )
                for k in (-0.72, 0.72):
                    spun(p, "Hardware", c + Vector((0, 0, k - 0.14)), c + Vector((0, 0, k + 0.14)), [(0, 0.3), (0.5, 0.36), (1, 0.3)], 6)
        # ---- the heat shield at the back of each stack: teal plates with slots that the glow shines through
        for i in range(3):
            z0, z1 = RINGS[i] + 0.3, RINGS[i + 1] - 0.3
            for k, (lo_, hi_) in enumerate(((z0, z0 + 0.62), (z0 + 0.92, z1 - 0.92), (z1 - 0.62, z1))):
                band(p, "Primary", side, -17, 17, 0.0, 0.3, (lo_ + hi_) / 2, hi_ - lo_, 10, chamfer=0.14)
            for deg in (-18, 18):
                band(p, "Accent", side, deg - 1.6, deg + 1.6, 0.1, 0.45, (z0 + z1) / 2, z1 - z0 - 0.1, 2, chamfer=0.07)
                for z_ in (z0 + 0.3, z1 - 0.3):
                    n = at_(side, deg, 1, 0)
                    c = at_(side, deg, radius(z_) + 0.42, z_)
                    spun(fine, "Detail", c, c + n * 0.18, [(0, 0.15), (1, 0.09)], 6)
        # ---- on the back of each stack: a heat gauge, a rating plate, finned chokes on the bus
        n = at_(side, 0, 1, 0)
        t = at_(side, 90, 1, 0)
        z = 0.55
        c = at_(side, 0, radius(z) + 0.45, z)
        p.slab("Primary", face(c - n * 0.25, t, Z, n), box(-1.35, -1.3, 1.35, 1.3, 0.5), 0.34, 0.1)
        gauge(p, face(c + n * 0.2, t, Z, n), 0.78, "Accent", "Ivory", 1.9 if side > 0 else 0.5)
        boltring(p, c + n * 0.1, t, Z, 1.15, 4, 0.2, TAU / 8)
        for z_, ch_ in ((-2.9, "Red"), (4.15, "Accent")):
            c = at_(side, 0, radius(z_) + 0.2, z_)
            p.slab("Hardware", face(c, t, Z, n), box(-1.1, -0.85, 1.1, 0.85, 0.25), 0.3, 0.07)
            for k in range(5):
                p.slab(
                    ch_ if k == 2 else "Accent",
                    face(c + n * 0.3 + Vector((0, 0, -0.6 + 0.3 * k)), t, Z, n),
                    box(-0.92, -0.08, 0.92, 0.08),
                    0.3,
                    0.03,
                )
        for deg in (-27, 27):
            c = at_(side, deg, radius(0.55) + 0.5, 0.55)
            spun(p, "Hardware", c - Vector((0, 0, 0.55)), c + Vector((0, 0, 0.55)), [(0, 0.24), (0.1, 0.38), (0.9, 0.38), (1, 0.24)], 12)
            for k in (-0.3, 0, 0.3):
                spun(fine, "Copper", c + Vector((0, 0, k - 0.06)), c + Vector((0, 0, k + 0.06)), [(0, 0.47), (1, 0.47)], 12)
        # ---- the cap: a vented lid of the stack
        for deg in (-36, -12, 12, 36):
            band(p, "Hardware", side, deg - 8, deg + 8, -1.3, -0.35, RINGS[3] + 0.4, 0.24, 5)
            for k in (-4, 0, 4):
                band(fine, "Accent", side, deg + k - 1, deg + k + 1, -1.2, -0.45, RINGS[3] + 0.55, 0.14, 2, chamfer=0.02)
        for deg in (-HALF - 2, HALF + 2):
            c = at_(side, deg, radius(RINGS[3]) + 0.0, RINGS[3] + 0.3)
            spun(p, "Accent", c, c + Vector((0, 0, 0.55)), [(0, 0.42), (0.3, 0.46), (0.6, 0.26), (1, 0.2)], 10)
            spun(p, "Glow", c + Vector((0, 0, 0.5)), c + Vector((0, 0, 0.72)), [(0, 0.2), (1, 0.08)], 10)

    # ---- the mirage that hangs behind each slit: sky and false water in bands that shift against each other
    waver = b.node("waver", (0, 0, 0), None, 0)
    hung = b.node("keepcastle", (0, 0, 0), None, 0.02)
    for s in (1, -1):
        z, k = FOOT_Z, 0
        while z < TOP_Z - 0.05:
            sky = z >= HORIZON
            high = min(0.62 if sky else 0.5, TOP_Z - z, HORIZON - z if not sky else 9)
            # an arched window of air: narrower towards the top and the foot
            mid = z + high / 2
            wide = WIDE * (1 - max(0.0, (mid - 2.4) / 2.6) ** 2 * 0.85 - max(0.0, (-2.8 - mid) / 2.0) ** 2 * 0.5)
            shift = 0.24 * math.sin(k * 2.3)
            q = waver if k % 2 else foils
            rings_ = []
            for i in range(25):
                u = i / 24
                x = shift + wide * (2 * u - 1)
                wave = 0.05 * math.sin(x * 2.1 + k * 1.3)
                h = high * (1 if 0 < i < 24 else 0.45)
                z0, z1 = mid - h / 2 + wave, mid + h / 2 + wave - 0.085
                y = s * (PANE - 0.07 - 0.02 * (k % 2))
                rings_.append([(x, y - 0.07, z0), (x, y + 0.07, z0), (x, y + 0.07, z1), (x, y - 0.07, z1)])
            q.loft("Glow", FLAT, rings_)
            z, k = z + high, k + 1
        outline(
            foils,
            "Glow",
            [(-3.15, HORIZON), (-2.6, HORIZON - 0.1), (2.6, HORIZON - 0.1), (3.15, HORIZON), (2.6, HORIZON + 0.1), (-2.6, HORIZON + 0.1)],
            s * (PANE + 0.34),
            s * (PANE + 0.42),
        )
        # the castle in the sky, upside down, and its pale twin that stands upright under it
        castle(hung, s, TOP_Z - 0.62, -1, 0.86, True)
        castle(hung, s, FOOT_Z + 0.22, 1, 0.78, False)

    # ---- the foot: the transformer that heats the sheets
    def disc(q, ch, prof, n=8, turn=TAU / 16):
        q.loft(
            ch,
            FLAT,
            [[(math.cos(TAU * i / n + turn) * r, math.sin(TAU * i / n + turn) * r, z_) for i in range(n)] for z_, r in prof + prof[:1]],
            False,
        )

    disc(p, "Hardware", [(-7.0, 0.3), (-7.0, 4.4), (-6.75, 4.75), (-6.3, 4.75), (-6.05, 4.3), (-6.05, 0.3)])
    disc(p, "Accent", [(-6.1, 3.6), (-6.1, 4.05), (-5.88, 4.0), (-5.88, 3.65)], 40, 0)
    p.slab("Primary", frame((0, 0, -6.1), X, Y), box(-4.7, -1.7, 4.7, 1.7, 0.6), 0.7, 0.16)
    for i in range(8):
        a = TAU * i / 8 + TAU / 16
        p.bolt(frame((math.cos(a) * 4.3, math.sin(a) * 4.3, -6.05), X, Y), 0, 0, 0, 0.23)
    # the heater bar under the mirage
    p.slab("Accent", frame((0, 0, -5.42), X, Y), box(-3.3, -0.75, 3.3, 0.75, 0.25), 0.5, 0.1)
    for i in range(13):
        x = -3.0 + 0.5 * i
        spun(p, "Ivory", (x, -0.6, -4.8), (x, 0.6, -4.8), [(0, 0.1), (0.15, 0.17), (0.85, 0.17), (1, 0.1)], 8)
    pipe(p, "Glow", [(-3.1 + 0.155 * i, 0.42 * math.sin(i * math.pi / 3.22), -4.72) for i in range(41)], 0.1, 6, 1)
    for s in (1, -1):
        # two copper wound coils, front and back
        spun(p, "Hardware", (-2.2, s * 2.95, -5.45), (2.2, s * 2.95, -5.45), [(0, 0.4), (1, 0.4)], 12)
        coil(p, "Copper", (-1.8, s * 2.95, -5.45), (1.8, s * 2.95, -5.45), 0.6, 10, 0.14, 6, 12)
        for x in (-2.1, 2.1):
            spun(
                p,
                "Primary",
                (x - 0.25, s * 2.95, -5.45),
                (x + 0.25, s * 2.95, -5.45),
                [(0, 0.7), (0.2, 0.9), (0.8, 0.9), (1, 0.7)],
                8,
            )
            p.slab("Primary", frame((x, s * 2.95, -6.1), X, Y), box(-0.35, -0.45, 0.35, 0.45, 0.1), 0.5, 0.07)
        label(p, face(Vector((0, s * 1.74, -5.75)), Vector((-s, 0, 0)), Z, Vector((0, s, 0))), 1.9, 0.6, "Red", 3)
        for x in (1, -1):
            # the arms that carry the stacks
            a_ = at_(x, s * 27, radius(-4.55) - 0.1, -4.8)
            p.bent(
                "Primary",
                [Vector((x * 3.3, s * 1.2, -5.9)), Vector((x * 4.6, s * 2.3, -5.7)), a_],
                [0.9, 0.8, 0.7],
                0.55,
                Vector((-x * s * 0.6, 1, 0)),
                0.12,
            )
            p.hose(
                [Vector((x * 2.3, s * 2.95, -5.4)), Vector((x * 3.6, s * 3.9, -5.6)), at_(x, s * 27, radius(-5.3) + 0.5, -5.45)],
                0.22,
                "Hardware",
            )

    # ---- loose sheets that float around the part, crinkled and hot
    loose = b.node("loose", (0, 0, 0), None, 0)
    b.spots["loose"] = []
    # two thin skins with little air between them: the tool that takes hidden faces away would eat into them
    loose.trim_hidden = lambda: 0
    # each one peels off the edge or the back of a shell and curls outward: (angle round the part, way it curls, height, long, high)
    for i, (deg, turn, z_, long_, high) in enumerate(
        (
            (48, 1, 4.6, 3.4, 2.5),
            (132, -1, -1.6, 3.2, 2.7),
            (228, 1, 3.0, 3.5, 2.6),
            (312, -1, -2.8, 3.1, 2.5),
            (158, 1, 5.4, 3.0, 2.2),
            (338, -1, 2.0, 2.9, 2.3),
        )
    ):
        a = math.radians(deg)
        at = Vector((math.cos(a), math.sin(a), 0)) * (radius(z_) + 0.4)
        head = a + turn * math.radians(68)
        mids = [at.copy()]
        for m in range(10):
            h = head - turn * 2.3 * (m / 9) ** 1.7
            at = at + Vector((math.cos(h), math.sin(h), 0)) * long_ / 10
            at.x, at.y = max(-6.9, min(6.9, at.x)), max(-6.9, min(6.9, at.y))
            mids.append(at.copy())
        rows = []
        for j in range(7):
            v = j / 6 - 0.5
            row = []
            for m, c in enumerate(mids):
                u = m / 10
                out = Vector((c.x, c.y, 0)).normalized()
                z = z_ + v * high * (1 - 0.42 * u**2) + 0.9 * u**2 * (1 if i % 2 else -1) + 0.12 * math.sin(u * 7 + i) * u
                bulge = 0.34 * u * math.sin(v * 3.4 + u * 4 + i)
                x = c + out * bulge
                row.append(Vector((max(-6.95, min(6.95, x.x)), max(-6.95, min(6.95, x.y)), max(-6.9, min(6.9, z)))))
            rows.append(row)
        g = loose.mesh["Glow"]
        nrm = [[Vector((v_.x, v_.y, 0)).normalized() * 0.045 for v_ in row] for row in rows]
        front = [[g.verts.new(v_ + n_) for v_, n_ in zip(row, ns)] for row, ns in zip(rows, nrm)]
        back = [[g.verts.new(v_ - n_) for v_, n_ in zip(row, ns)] for row, ns in zip(rows, nrm)]
        last = len(mids) - 1
        for j in range(6):
            for m in range(last):
                g.faces.new((front[j][m], front[j][m + 1], front[j + 1][m + 1], front[j + 1][m]))
                g.faces.new((back[j][m], back[j + 1][m], back[j + 1][m + 1], back[j][m + 1]))
        for row in (0, 6):
            for m in range(last):
                g.faces.new((front[row][m], back[row][m], back[row][m + 1], front[row][m + 1]))
        for m in (0, last):
            for j in range(6):
                g.faces.new((front[j][m], front[j + 1][m], back[j + 1][m], back[j][m]))
        b.spots["loose"].append([round(x, 2) for x in mids[5] + Vector((0, 0, z_))])

    b.shine = dict(
        Primary=(0.55, 0.38),
        Accent=(0.85, 0.3),
        Copper=(0.85, 0.32),
        Ivory=(0.05, 0.35),
        Red=(0.3, 0.35),
        Detail=(0.85, 0.3),
        Hardware=(0.5, 0.45),
        Rock=(0.2, 0.6),
    )
    return b


def ease_(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)
