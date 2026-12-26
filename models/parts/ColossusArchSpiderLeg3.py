"""Caldera Strider: a thin, high arched spider leg of black basalt: a thigh of six-sided columns that climbs to a volcano with lava
in its mouth over the knee, and a shin of cracked basalt plates down to a broad wedge.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0),
knee (1.5,0,13.6), ankle (11.2,0,-6.5), tip (14.2,0,-20)."""

from parts.ColossusArchSpiderLeg import *  # noqa: F403

GRADE = "Colossus"
PLAIN = 10300
PAINTS = dict(
    Primary="#4a403e",  # basalt
    Secondary="#7e6a5c",  # weathered rock
    Accent="#a44e2c",  # rusted iron
    Hardware="#141519",
    Detail="#8b847e",
    Glow="#ff5a14",
)
GLOW = "#ff5a14"


def column(k, m, seg, t, y, h0, h1, r, lean=0.0, ch="Primary", lit_=False, turn=0.0):
    """A six-sided basalt column that stands out of the leg, with a weathered top that is cut at a slant."""
    def ring_(h, rr, slant, shift):
        return [tuple(seg(t + shift + math.cos(a) * rr, h + math.cos(a) * slant, y + math.sin(a) * rr)) for a in (TAU * i / 6 + turn for i in range(6))]

    k.loft(ch, FLAT, [ring_(h0, r, 0, 0), ring_(h1, r * 0.94, 0.3, lean)])
    k.loft("Glow" if lit_ else "Secondary", FLAT, [ring_(h1 - 0.15, r * 0.7, 0.23, lean), ring_(h1 + 0.4, r * 0.6, 0.23, lean)])
    a = TAU * 1.5 / 6 + turn
    bar(m, "Hardware", seg(t + math.cos(a) * r, h0, y + math.sin(a) * r), seg(t + math.cos(a) * r + lean, h1 - 0.5, y + math.sin(a) * r), 0.09, 0.09)


def vein(k, seg, points, half=0.3, high=0.3, ch="Glow"):
    """A crack with lava in it: a zigzag ridge along (t, h, y) points, on a face that looks sideways or out."""
    k.loft(ch, FLAT, [[tuple(seg(t + a, h + b, y + c)) for a, b, c in ((0, -half, -high), (0, half, -high), (0, half * 0.45, high), (0, -half * 0.45, high))]
                      for t, h, y in points])


def stump(k, seg, t, y, h0, h1, r, turn=0.0):
    """A short basalt column of the shin: six dark sides and a weathered top cut at a slant. Its foot is buried, so it has none."""
    low, top = ([seg(t + math.cos(a) * r * q, h + math.cos(a) * slant, y + math.sin(a) * r * q) for a in (TAU * i / 6 + turn for i in range(6))]
                for h, q, slant in ((h0, 1.0, 0.0), (h1, 0.92, 0.32)))
    bm = k.mesh["Primary"]
    for i in range(6):
        j = (i + 1) % 6
        bm.faces.new([bm.verts.new(p) for p in (low[i], low[j], top[j], top[i])])
    bm = k.mesh["Secondary"]
    bm.faces.new([bm.verts.new(p) for p in top])


# the volcano: how far out of the thigh, and its radius there
CONE = ((2.1, 3.3), (3.1, 4.75), (4.5, 3.8), (5.0, 4.15), (6.4, 3.0), (6.9, 3.35), (8.2, 2.7))
MOUTH = 17.1


STREAMS = (1, 4, 6, 9)


def cone_point(T, i, h, r, sides=11):
    a = TAU * i / sides
    f = (1.04, 0.74, 1.08, 1.03, 0.74, 1.07, 0.74, 1.05, 1.02, 0.74, 1.06)[int(i) % sides]
    if int(i) % sides not in STREAMS:
        f *= 1.0 + 0.07 * math.sin(int(i) * 7.3 + h * 4.1)  # crags, not a turned cone
    h += 0.35 * math.sin(int(i) * 3.7 + h * 2.3) if h > 3.5 else 0.0
    return T(MOUTH + math.cos(a) * r * f, h, math.sin(a) * r * f)


def cone_radius(h):
    for (h0, r0), (h1, r1) in zip(CONE, CONE[1:]):
        if h <= h1:
            return r0 + (r1 - r0) * (h - h0) / (h1 - h0)
    return CONE[-1][1]


def ledge(k, T, i, h, wide, tall):
    """A shelf of rock on the slope of the mountain, with a flat top and hard edges."""
    r = cone_radius(h) + 0.25
    rings = []
    for hh, rr, w in ((h, r - 0.45, wide * 0.7), (h + tall * 0.45, r + 0.2, wide), (h + tall, r, wide * 0.8)):
        ring = []
        for a, q in ((i - w / 2, -1.6), (i - w / 2, 0.0), (i + w / 2, 0.0), (i + w / 2, -1.6)):
            ang = TAU * a / 11
            ring.append(tuple(T(MOUTH + math.cos(ang) * (rr + q), hh, math.sin(ang) * (rr + q))))
        rings.append(ring)
    k.loft("Secondary", FLAT, rings)


def volcano(k, m):
    T = THIGH
    n = 11
    top = [cone_point(T, i, CONE[-1][0] + (-0.5 if i in STREAMS else 0.8 if i % 2 else 0.35), CONE[-1][1]) for i in range(n)]
    outer = [[cone_point(T, i, h, r) for i in range(n)] for h, r in CONE[:-1]] + [top]
    inner = [cone_point(T, i, CONE[-1][0] + (0.3 if i % 2 else -0.45), 2.0) for i in range(n)]
    floor = [cone_point(T, i, 5.9, 1.7) for i in range(n)]
    k.loft("Primary", FLAT, [[tuple(p) for p in ring] for ring in (*outer, inner, floor)])
    # the lava: a pool that stands in the mouth, a dome on it and a few drops that fly
    k.turned("Glow", T(MOUTH, 5.7), T(MOUTH, 8.2), [(0, 1.85), (0.75, 2.05), (1, 1.5)], 11)
    k.turned("Glow", T(MOUTH, 8.0), T(MOUTH, 9.2), [(0, 1.3), (0.6, 0.9), (1, 0.25)], 8)
    for t, y in ((0.5, 1.0), (-0.8, -0.6)):
        crystal(k, T(MOUTH + t, 8.2, y), T.n + T.u * t * 0.4 + SIDE * y * 0.3, 1.7, 0.4, 4)
    # streams of lava that lie deep in the creases, with rock standing on both sides, and end under the collar
    for i in STREAMS:
        rings = []
        for n, (h, r) in enumerate(CONE[1:]):
            last = n == len(CONE) - 2
            left, mid, right = (cone_point(T, j, h, r) for j in (i - 1, i, i + 1))
            if last:
                left, mid, right = top[i - 1], top[i], top[(i + 1) % 11]
            out = (mid - T(MOUTH, h)).normalized()
            rings.append([tuple(mid.lerp(left, 0.3)), tuple(mid.lerp(right, 0.3)), tuple(mid - out * 0.3)])
        k.loft("Glow", FLAT, rings)
    # ledges of rock on the slopes between the streams
    for i, h, wide, tall in ((2.5, 3.5, 1.7, 1.3), (2.3, 5.5, 1.3, 1.2), (8.0, 3.6, 1.7, 1.3), (7.7, 5.6, 1.3, 1.2), (0.0, 4.6, 1.1, 1.2), (5.0, 4.4, 1.1, 1.2), (10.3, 5.9, 0.9, 1.0),
                             (5.1, 6.4, 0.9, 1.0)):
        ledge(k, T, i, h, wide, tall)
    # an iron collar with bolts holds the mountain, on a saddle over the knee
    k.turned("Accent", T(MOUTH, 2.75), T(MOUTH, 3.45), [(0, 4.55), (0.5, 5.1), (1, 4.75)], 11)
    for i in range(11):
        p = cone_point(T, i + 0.5, 3.1, 4.95)
        bolt(m, p, p - T(MOUTH, 3.1), 0.4, "Detail")
    prism(k, "Hardware", T, [(13.2, -0.4), (17.6, -0.4), (18.0, 2.4), (13.6, 2.4)], -2.2, 2.2, 0.2)
    for s in (1, -1):
        prism(k, "Accent", T, [(13.6, -0.7), (15.6, -0.7), (16.2, 2.9), (14.0, 2.9)], s * 2.1, s * 2.75, 0.14)
        bolt(k, T(14.8, 0.4, s * 2.75), SIDE * s, 0.42, "Detail")
    # crumbs of rock on the slopes, only close up
    rnd = random.Random(7)
    for i in range(34):
        j = rnd.randrange(3)
        (h0, r0), (h1, r1) = CONE[1 + j], CONE[2 + j]
        u, a = rnd.random(), rnd.uniform(0, 11)
        p = cone_point(T, a, h0 + (h1 - h0) * u, r0 + (r1 - r0) * u - 0.2)
        s = rnd.uniform(0.25, 0.5)
        m.turned("Secondary", p, p + T.n * s * 1.2, [(0, s), (0.6, s * 0.8), (1, s * 0.25)], 5)


def thigh(k, m):
    mount(k, m)
    T = THIGH
    bar(k, "Hardware", T(0.3, -0.2), T(19.4, -0.2), 1.0, 1.3)
    # lava that shows between the columns
    prism(k, "Glow", T, oct2(2.0, 13.2, 0.1, 1.15, 0.3), -2.9, 2.9, 0.1)
    prism(k, "Primary", T, oct2(1.6, 13.6, -0.9, 0.4, 0.4), -3.5, 3.5, 0.2)
    # three rows of columns that climb toward the volcano
    for y, spots in ((0.0, ((2.7, 2.7), (5.15, 4.3), (7.6, 3.9), (10.05, 5.0), (12.3, 4.2))),
                     (2.45, ((3.9, 2.4), (6.35, 3.4), (8.8, 2.8), (11.25, 3.8))),
                     (-2.45, ((3.9, 3.0), (6.35, 2.6), (8.8, 3.9), (11.25, 3.1)))):
        for i, (t, h) in enumerate(spots):
            column(k, m, T, t, y, 0.0, h, 1.36, -0.25, lit_=(y == 0.0 and i in (1, 3)), turn=0.0)
    # an iron strap along each flank
    for s in (1, -1):
        prism(k, "Accent", T, oct2(1.7, 13.4, -0.55, 0.8, 0.3), s * 3.4, s * 4.0, 0.14)
        for t in (2.8, 6.3, 9.8, 12.4):
            prism(k, "Hardware", T, oct2(t - 0.7, t + 0.7, -1.0, 1.3, 0.3), s * 3.75, s * 4.3, 0.1)
            bolt(m, T(t, 0.15, s * 4.3), SIDE * s, 0.46, "Detail")
        for t in (4.5, 8.1, 11.1):
            vein(k, T, [(t - 0.7, -0.5, s * 3.95), (t, 0.55, s * 3.95), (t + 0.3, -0.05, s * 3.95), (t + 0.9, 0.6, s * 3.95)], 0.22, 0.22)
    volcano(k, m)
    # the ram across the inside of the bend, on lugs under both ends
    ram(k, T(2.6, -4.0), T(15.6, -3.2), 0.66)
    for s in (1, -1):
        prism(k, "Accent", T, [(1.8, -0.2), (4.4, -0.2), (3.3, -4.3), (2.0, -4.3)], s * 0.82, s * 1.35, 0.14)
        prism(k, "Accent", T, [(14.2, -0.2), (17.0, -0.2), (16.2, -3.6), (15.0, -3.6)], s * 0.82, s * 1.35, 0.14)
        hose(k, [T(1.8, -0.9, s * 2.1), T(5.6, -2.2, s * 2.2), T(10.4, -2.1, s * 2.0), T(16.2, -0.7, s * 1.9)], 0.3)
        for t in (7.6, 11.8):
            prism(k, "Secondary", T, oct2(t - 0.8, t + 0.8, -1.6, 0.1, 0.3), s * 1.1, s * 1.9, 0.14)
            bolt(m, T(t, -0.8, s * 1.9), SIDE * s, 0.34)


# the plates of the shin, each over the next: rings of (t, h of the middle, half height, half width)
PLATES = (
    [(2.3, 1.5, 0.9, 1.7), (3.6, 1.8, 1.5, 2.4), (7.4, 2.2, 2.0, 2.9), (8.6, 2.2, 1.8, 2.7)],
    [(8.0, 2.0, 1.4, 2.4), (9.2, 2.2, 1.9, 2.9), (13.2, 2.4, 2.35, 3.5), (14.4, 2.4, 2.1, 3.2)],
    [(13.8, 2.1, 1.6, 2.8), (15.0, 2.3, 2.0, 3.2), (18.6, 2.3, 2.3, 3.4), (19.8, 2.1, 2.0, 3.0)],
    [(19.2, 1.8, 1.4, 2.4), (20.3, 1.7, 1.7, 2.6), (22.4, 1.2, 1.4, 2.2), (23.8, 0.7, 0.7, 1.3)],
)


def shin(k, m):
    S = SHIN
    drum(k, m, KNEE, 3.0, 2.6, "Secondary", 6)
    bar(k, "Hardware", S(0.0, 0.2), S(22.4, 0.4), 0.95, 1.2)
    for i, rings in enumerate(PLATES):
        rock(k, S, rings, 81 + i, "Primary", 0.07)
    for i, (rings, ch) in enumerate(zip(PLATES[:3], ("Secondary",) * 3)):
        t0, t1 = rings[1][0], rings[2][0]
        mid, h, hh, hy = (t0 + t1) / 2, (rings[1][1] + rings[2][1]) / 2, (rings[1][2] + rings[2][2]) / 2, (rings[1][3] + rings[2][3]) / 2
        for s in (1, -1):
            # a weathered slab on each flank, split by a crack of lava
            prism(k, "Hardware", S, oct2(t0 - 0.3, t1 - 0.1, h - 1.5, h + 1.0, 0.6), s * (hy - 0.6), s * (hy + 0.35), 0.1)
            prism(k, ch, S, [(t0 - 0.05, h - 1.25), (t1 - 1.2, h - 1.25), (t1 - 0.35, h - 0.35), (t1 - 0.9, h - 0.05), (t0 + 0.2, h - 0.35)], s * (hy + 0.3), s * (hy + 0.8), 0.14)
            prism(k, ch, S, [(t0 + 0.1, h + 0.25), (t0 + 1.4, h + 0.15), (t1 - 0.45, h + 0.45), (t1 - 1.0, h + 0.85), (t0 + 0.6, h + 0.8)], s * (hy + 0.3), s * (hy + 0.8), 0.14)
            vein(k, S, [(t0 - 0.1, h - 0.3, s * (hy + 0.45)), (mid - 0.8, h + 0.25, s * (hy + 0.45)), (mid + 0.3, h - 0.15, s * (hy + 0.45)), (t1 - 0.2, h + 0.2, s * (hy + 0.45))], 0.27, 0.22)
            for t, dh in ((t0 + 0.55, -0.8), (t1 - 1.5, -0.8)):
                bolt(m, S(t, h + dh, s * (hy + 0.8)), SIDE * s, 0.33, "Detail")
    # basalt columns of different heights over the whole outer face, down to the lower end, with lava between their feet
    for i, rings in enumerate(PLATES):
        (ta, ha, hha, hya), (tb, hb, hhb, hyb) = rings[1], rings[2]
        h, hy = (ha + hha + hb + hhb) / 2, (hya + hyb) / 2
        if i < 3:
            prism(k, "Glow", S, oct2(ta, tb - 0.4, h - 0.7, h + 0.12, 0.2), -hy * 0.42, hy * 0.42, 0.1)
            spots = ((0.1, -0.66, 0.5), (0.02, 0.0, 1.0), (0.3, 0.64, 0.2), (0.62, -0.62, 0.9), (0.76, 0.04, 0.45), (0.86, 0.68, 0.7))
        else:
            spots = ((0.05, -0.55, 0.6), (0.12, 0.4, 0.95), (0.8, -0.05, 0.45), (1.55, 0.1, 0.25))
        for j, (u, y, high) in enumerate(spots):
            t = ta + (tb - ta) * u
            top = h if i < 3 or u < 0.5 else h - (u - 0.5) * 1.7
            side = abs(y) > 0.3
            stump(k, S, t, y * hy, top - (2.0 if side else 1.0), top + high - (0.45 if side else 0.0), 1.2 if i < 3 else 0.95, (i + j) * 0.4)
    for t, h, hh, hy in ((8.25, 2.2, 1.95, 2.95), (14.1, 2.35, 2.15, 3.3), (19.2, 2.0, 1.95, 2.95)):
        band(k, m, S, t, h, hh, hy, 0.75)
    for s in (1, -1):
        vein(k, S, [(19.9, 1.3, s * 2.55), (21.0, 2.1, s * 2.45), (21.9, 1.0, s * 2.25), (22.8, 1.3, s * 1.75)], 0.25, 0.22)
    # the ram and the hoses on the inner side
    ram(k, S(2.4, -3.0), S(18.8, -2.9), 0.55)
    for t0, t1, h in ((1.0, 3.9, -3.3), (17.4, 20.2, -3.2)):
        prism(k, "Accent", S, [(t0, 0.0), (t1, 0.0), (t1 - 0.6, h), (t0 + 0.6, h)], -0.45, 0.45, 0.12)
    for s in (1, -1):
        hose(k, [S(0.9, -0.9, s * 2.2), S(5.5, -1.8, s * 2.2), S(11.0, -1.6, s * 2.3), S(16.0, -1.8, s * 2.2), S(20.6, -0.1, s * 1.7)], 0.3)
        for t in (7.0, 12.0, 16.6):
            prism(k, "Secondary", S, oct2(t - 0.8, t + 0.8, -1.3, 0.6, 0.3), s * 0.9, s * 1.75, 0.14)
            bolt(m, S(t, -0.4, s * 1.75), SIDE * s, 0.34)


def foot(k, m):
    drum(k, m, ANKLE, 2.7, 1.9, "Secondary", 5)
    F = Seg(ANKLE, TIP)
    long = F.long

    def wedge(ch, rows):
        """Rings of (t, half thickness, half width)."""
        k.loft(ch, FLAT, [[tuple(F(t, b * h, a * w)) for a, b in ((-1, -0.5), (-0.6, -1), (0.6, -1), (1, -0.5), (1, 0.5), (0.6, 1), (-0.6, 1), (-1, 0.5))] for t, h, w in rows])

    wedge("Primary", ((0.6, 1.1, 1.3), (2.6, 1.6, 1.9), (7.0, 1.25, 2.4), (10.8, 0.65, 2.7)))
    wedge("Detail", ((10.5, 0.5, 2.45), (long - 0.8, 0.2, 2.1), (long, 0.04, 1.5)))
    wedge("Accent", ((9.7, 0.95, 2.8), (10.2, 1.0, 3.0), (11.1, 0.75, 2.95)))
    wedge("Accent", ((2.0, 1.8, 2.0), (2.5, 2.0, 2.25), (3.4, 1.9, 2.3)))
    for s in (1, -1):
        way = F.n * s
        for y, t1, t0 in ((-1.35, 7.3, 3.6), (0.0, 8.4, 3.8), (1.35, 6.4, 3.6)):
            # basalt ribs on both broad faces, stepped like the columns above
            prism(k, "Secondary", F, [(t0, s * 0.9), (t1, s * 0.75), (t1 - 0.5, s * (1.65 + (y == 0) * 0.25)), (t0 + 0.15, s * (1.95 + (y == 0) * 0.25))], y - 0.5, y + 0.5, 0.12)
        for y in (-0.68, 0.68):
            k.loft("Glow", FLAT, [[tuple(F(t, s * (h + b), y + a + dy)) for a, b in ((-0.22, -0.3), (0.22, -0.3), (0.12, 0.3), (-0.12, 0.3))]
                                  for t, h, dy in ((3.7, 1.55, 0.0), (5.0, 1.45, 0.14), (6.2, 1.35, -0.12), (8.2, 1.1, 0.1), (9.6, 0.9, 0.0))])
        for a in (-1.7, 0.0, 1.7):
            bolt(m, F(10.45, s * 1.0, a), way, 0.34, "Detail")
            rivet_(m, F(2.95, s * 1.98, a * 0.8), way, 0.28, "Detail")


def build():
    return make("ColossusArchSpiderLeg3", PAINTS, thigh, shin, foot)
