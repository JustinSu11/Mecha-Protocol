"""Collapsed Star: a leg of broken black shells that a violet star in the thigh holds in place, with three broken rings around the shin.

The star is a pulsar with its disk and its two beams (https://en.wikipedia.org/wiki/Pulsar), and the shells are the shattered layers
that a supernova leaves around it (https://en.wikipedia.org/wiki/Supernova_remnant), mended along their edges with gold like broken
pottery (https://en.wikipedia.org/wiki/Kintsugi). The bent mech leg follows Phantom Brigade
(https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and MechWarrior Online
(https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18),
sole z = -25."""

from kit.remake import *  # noqa: F403
from parts.ForbiddenLeg import ANKLE, HIP, KNEE, MESHES, PLAIN, Limb, V, Xv, Yv, Zv, blend, clouds, hex_, tinted  # noqa: F401

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#1c1a2a",  # black shell
    Secondary="#432e8c",  # deep violet
    Accent="#d6b06a",  # gold
    Hardware="#0d0c12",
    Detail="#807c98",
    Glow="#f3eaff",
)
GLOW = "#f3eaff"

# ---------------------------------------------------------------- the light

INK, DEEP, VIOLET, BRIGHT, PALE, HOT = (hex_(c) for c in ("#0c0620", "#2a0e6a", "#6a24e0", "#a468ff", "#dcc4ff", "#fcf6ff"))
STAR, SIZE = V((0, 1.8, 13.4)), 2.65


def sky(at):
    return blend([INK, INK, DEEP, VIOLET, BRIGHT], (clouds(at, 0.42, 6.0) - 0.1) * 1.05)


def crust(at):
    """The face of the star: white fire in a net of violet cracks."""
    q = (V(at) - STAR).normalized()
    n = abs(noise.noise(q * 2.1 + V((3, 1, 5)))) * 1.5 + abs(noise.noise(q * 4.6 + V((8, 2, 1)))) * 0.9
    return blend([INK, DEEP, VIOLET, VIOLET, BRIGHT, BRIGHT, PALE], n * 1.12)


def fire(at):
    n = abs(noise.noise(V(at) * 0.55)) * 1.5 + abs(noise.noise(V(at) * 1.3)) * 0.8
    return blend([INK, DEEP, VIOLET, VIOLET, BRIGHT, PALE], n * 1.05)


def rift(at):
    return blend([VIOLET, BRIGHT, PALE], clouds(at, 0.8, 1.0))


def jewel(c, r):
    c = V(c)
    return lambda at: blend([HOT, PALE, BRIGHT, VIOLET, DEEP], V((0, at.y - c.y, at.z - c.z)).length / r)


# ---------------------------------------------------------------- broken shells


def around(table):
    """A round shell from a table of (z, (middle y, half its width, half its depth)). Gives at(angle from the front, z, lift)."""

    def at(a, z, d):
        rows = sorted(table, reverse=True)
        for (z0, p), (z1, q) in zip(rows, rows[1:]):
            if z >= z1 or z1 == rows[-1][0]:
                t = (z0 - z) / (z0 - z1)
                y, rx, ry = (i + (j - i) * t for i, j in zip(p, q))
                break
        a = math.radians(a)
        return V((math.sin(a) * (rx + d), y + math.cos(a) * (ry + d), z))

    return at


def shard(g, at, cols, n=2, t=0.5, lip=0.15, ch="Primary", rim="Accent", push=0.0, tilt=(0, 0), low=0.12, whole=False):
    """One piece of a broken shell with a gold edge. `cols` are (across, start, end), so both ends can be jagged. Returns
    place(u, v, lift) for what sits on it."""
    c = len(cols) - 1
    mid = sum((at(a, (p + q) / 2, 0) for a, p, q in cols), V((0, 0, 0))) / (c + 1)
    a, p, q = cols[c // 2]
    out = (at(a, (p + q) / 2, 1) - at(a, (p + q) / 2, 0)).normalized()
    along_ = (at(a, q, 0) - at(a, p, 0)).normalized()
    turn = Matrix.Translation(mid + out * push) @ Matrix.Rotation(math.radians(tilt[0]), 4, along_.cross(out)) @ Matrix.Rotation(math.radians(tilt[1]), 4, along_) @ Matrix.Translation(-mid)

    def pt(i, j, d):
        a, p, q = cols[i]
        return turn @ at(a, p + (q - p) * j / n, d)

    rows = []
    for j in range(n + 1):
        top = [pt(i, j, t - (0.16 if i in (0, c) else 0)) for i in range(c + 1)]
        rows.append(top + [pt(i, j, -low) for i in (range(c, -1, -1) if whole or c > 2 and n > 1 else (c, 0))])
    g.rows(g.k, ch, rows)
    if rim:
        loop = [(i, 0) for i in range(c + 1)] + [(c, j) for j in range(1, n)] + [(i, n) for i in range(c, -1, -1)] + [(0, j) for j in range(n - 1, 0, -1)]
        wide = []
        for k, (i, j) in enumerate(loop):
            before, after = loop[k - 1], loop[(k + 1) % len(loop)]
            p, up = pt(i, j, 0), pt(i, j, 1) - pt(i, j, 0)
            e1, e2 = (p - pt(*before, 0)).normalized().cross(up).normalized(), (pt(*after, 0) - p).normalized().cross(up).normalized()
            if e1.dot(p - (mid + out * push)) < 0:
                e1, e2 = -e1, -e2
            o = (e1 + e2).normalized()
            wide.append(o * lip / max(0.5, o.dot(e1)))
        high = t * 0.5
        g.net(g.k, rim, [[pt(i, j, -low * 0.6) + w for (i, j), w in zip(loop, wide)], [pt(i, j, high) + w for (i, j), w in zip(loop, wide)], [pt(i, j, high) - w * 0.4 for (i, j), w in zip(loop, wide)]])

    def place(u, v, lift=0.0):
        a = cols[0][0] + (cols[c][0] - cols[0][0]) * (u + 1) / 2
        i = max(k for k in range(c) if (cols[k][0] - a) * (1 if cols[c][0] > cols[0][0] else -1) <= 1e-9 or k == 0)
        x = (a - cols[i][0]) / (cols[i + 1][0] - cols[i][0])
        y = min(max(v, 0), 0.99999) * n
        j = int(y)
        spots = [pt(i, j, t), pt(i + 1, j, t), pt(i, j + 1, t), pt(i + 1, j + 1, t)]
        p = spots[0].lerp(spots[1], x).lerp(spots[2].lerp(spots[3], x), y - j)
        up = (pt(i, j, 1) - pt(i, j, 0)).lerp(pt(i + 1, j, 1) - pt(i + 1, j, 0), x).normalized()
        return p + up * lift

    place.folds = [j / n for j in range(1, n)]
    place.sides = [2 * (a - cols[0][0]) / (cols[c][0] - cols[0][0]) - 1 for a, _, _ in cols[1:-1]]
    place.wide = (pt(0, n // 2, t) - pt(c, n // 2, t)).length / 2
    return place


def crack(g, place, path, w=0.16, tone=rift, veins=2, seed=1):
    """Light in a jagged crack, in a dark groove, with gold veins that run out from it close up. `path` are (u, v)."""
    n = len(path) - 1
    size = lambda i: w * (0.25 + 0.75 * math.sin(math.pi * min(1, (i + 0.55) / (n + 0.8)))) / place.wide
    strip = lambda k, low, high: [[place(u - size(i) * k, v, low), place(u + size(i) * k, v, low), place(u + size(i) * k, v, high), place(u - size(i) * k, v, high)] for i, (u, v) in enumerate(path)]
    g.rows(g.o, "Hardware", strip(1.8, -0.1, 0.05))
    with g.tint(tone):
        g.rows(g.k, "Glow", strip(1.0, -0.1, 0.1))
    dice = random.Random(seed)
    for _ in range(veins):
        u, v = path[dice.randrange(1, n)] if n > 1 else path[0]
        s = dice.choice((-1, 1))
        line = [(u, v)]
        for _ in range(3):
            u, v = u + s * dice.uniform(0.1, 0.26), v + dice.uniform(-0.1, 0.12)
            if abs(u) < 0.86 and 0.06 < v < 0.94:
                line.append((u, v))
        if len(line) > 1:
            pipe(g.o, "Accent", [place(*p, 0.02) for p in line], 0.055, 4, 1)


def pane(g, place, line, tone=None, stars=5, frame=0.14):
    g.dome(place, line, tone, stars, frame, snap=True, high=0.1)


# ---------------------------------------------------------------- thigh

UPPER = around([(23.4, (0.0, 3.0, 2.9)), (21.4, (0.5, 4.2, 4.1)), (18.6, (0.8, 4.85, 4.9)), (13.8, (1.2, 5.2, 5.4))])
LOWER = around([(13.2, (1.6, 5.15, 5.3)), (9.0, (2.0, 4.15, 4.5)), (4.4, (2.4, 2.1, 2.3))])


def sun(g):
    """The star, its bright edge, its disk of light with a broken gold ring around it, and the two beams that hold the shells."""
    with g.tint(crust):
        g.ball(g.k, "Glow", STAR, SIZE, 16, 8)
        g.ball(g.o, "Glow", STAR, SIZE + 0.045, 72, 42)
    with g.tint(BRIGHT):
        g.ball(g.air, "Glow", STAR, SIZE * 1.09, 14, 6)
    disk = Matrix.Translation(STAR) @ Matrix.Rotation(math.radians(13), 4, "X") @ Matrix.Rotation(math.radians(9), 4, "Y")

    def swirl(at):
        p = disk.inverted() @ V(at)
        r, a = p.to_2d().length, math.atan2(p.y, p.x)
        return blend([HOT, PALE, BRIGHT, VIOLET, DEEP], (r - 3.1) / 1.35 + 0.35 * noise.noise(V((math.cos(a + r) * 2.4, math.sin(a + r) * 2.4, r * 2.2))))

    with g.tint(swirl):
        for q, sides, cut in ((g.k, 16, [(3.1, 0), (3.7, 0.1), (4.42, 0), (3.7, -0.1)]), (g.o, 72, [(3.08, 0), (3.4, 0.12), (3.7, 0.15), (4.05, 0.12), (4.4, 0.04), (4.4, -0.04), (4.05, -0.12), (3.7, -0.15), (3.4, -0.12)])):
            rings = [[disk @ V((math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, z)) for r, z in cut] for i in range(sides)]
            g.rows(q, "Glow", rings + rings[:1], False)
    for a0, a1 in ((-60, 38), (52, 118), (131, 236), (248, 290)):
        g.arc(g.k, "Accent", disk, 4.36, 4.74, a0, a1, -0.2, 0.2, max(2, round((a1 - a0) / 20)))
        for i in range(int((a1 - a0) / 9)):
            a = math.radians(a0 + 4.5 + 9 * i)
            m = disk @ V((math.cos(a) * 4.74, math.sin(a) * 4.74, 0))
            g.bolt(m, disk.to_3x3() @ V((math.cos(a), math.sin(a), 0)), 0.09, "Hardware")
    for s, end in ((1, 17.4), (-1, 9.4)):
        with g.tint(lambda at: blend([HOT, PALE, BRIGHT], abs(at.z - STAR.z) / 4.4)):
            spun(g.k, "Glow", STAR + Zv * s * (SIZE - 0.35), (0, STAR.y - 0.1 * s, end), [(0, 1.1), (0.4, 0.62), (1, 0.75)], 8)


def cradle(g, z, r, way):
    """The black dish that a beam ends in."""
    y = STAR.y - 0.1 * way
    g.turn("Accent", (0, y, z), (0, y, z + way * 0.55), [(0, r - 0.45), (0, r), (0.6, r + 0.12), (1, r)], 16)
    with g.tint(lambda at: blend([PALE, BRIGHT, VIOLET, DEEP, INK], V((at.x, at.y - y)).length / r)):
        g.net(g.k, "Glow", [[(math.cos(TAU * i / 14) * x, math.sin(TAU * i / 14) * x + y, z + way * h) for i in range(14)] for x, h in ((r - 0.3, 0.12), (0.7, 0.45), (0.7, 0.9))])
    for i in range(20):
        a = TAU * i / 20
        g.bolt((math.cos(a) * (r + 0.05), y + math.sin(a) * (r + 0.05), z + way * 0.3), (math.cos(a), math.sin(a), 0), 0.13, "Hardware")


def ribbed(g, a, b, r0, r1, n, sides=30):
    """Fins around a dark cone, close up."""
    a, b = V(a), V(b)
    for i in range(n):
        t = (i + 0.5) / n
        c, d = a.lerp(b, t), (b - a).normalized() * 0.11
        r = r0 + (r1 - r0) * t
        spun(g.o, "Detail" if i % 4 == 1 else "Hardware", c - d, c + d, [(0, r), (0.5, r + 0.13), (1, r)], sides)


def thigh(g):
    g.on("thigh", STAR)
    g.mount()
    g.drum(HIP, 2.0, 5.05, "Glow", jewel(HIP, 0.85), 18)
    sun(g)
    # The dark sockets above and below the star, that everything is bolted to.
    g.turn("Hardware", (0, 0.2, 22.0), (0, 1.6, 17.2), [(0, 2.8), (0.5, 3.4), (1, 3.35)], 12)
    ribbed(g, (0, 0.3, 21.4), (0, 1.6, 17.8), 3.1, 3.4, 9)
    cradle(g, 17.4, 3.5, 1)
    g.turn("Hardware", (0, 1.9, 9.5), (0, 2.5, 2.4), [(0, 3.4), (0.45, 2.6), (1, 1.7)], 12)
    ribbed(g, (0, 2.0, 8.9), (0, 2.45, 3.4), 3.3, 1.9, 11)
    for z, r in ((7.4, 2.95), (4.6, 2.2)):
        g.turn("Accent", (0, 2.0 + (9 - z) * 0.07, z - 0.25), (0, 2.0 + (9 - z) * 0.07, z + 0.25), [(0, r), (0.5, r + 0.12), (1, r)], 12)
    cradle(g, 9.4, 3.55, -1)

    # The upper shell. Between its pieces the light of the star comes out.
    front = shard(g, UPPER, [(-31, 22.9, 16.6), (-12, 23.1, 14.5), (9, 22.8, 17.2), (31, 23.0, 15.4)], 3, tilt=(0, 0))
    pane(g, front, [(-0.62, 0.3), (-0.1, 0.24), (-0.16, 0.52), (-0.5, 0.62)][::-1])
    pane(g, front, [(0.12, 0.22), (0.66, 0.28), (0.6, 0.5), (0.16, 0.56)][::-1])
    crack(g, front, [(-0.25, 0.98), (-0.12, 0.84), (-0.3, 0.74), (-0.02, 0.62), (0.02, 0.4), (-0.02, 0.12)], 0.2, veins=0, seed=2)
    crack(g, front, [(0.7, 0.97), (0.5, 0.84), (0.6, 0.74), (0.34, 0.64)], 0.15, veins=0, seed=3)
    g.studs(front, [(-0.84, 0.12), (0.84, 0.12), (-0.84, 0.72), (0.84, 0.7), (-0.5, 0.1), (0.5, 0.1)], 0.17)
    for s in (-1, 1):
        k = 0.0 if s > 0 else 0.55  # the two sides broke in different ways
        side = shard(g, UPPER, [(s * 37, 22.8, 16.9 - k), (s * 54, 22.5, 14.4 + k), (s * 68, 22.6, 16.6), (s * 84, 22.3, 14.5 + k)], 3, push=0.12, tilt=(2, -2 * s))
        pane(g, side, [(-0.6, 0.24), (0.1, 0.22), (0.3, 0.42), (-0.2, 0.58), (-0.62, 0.5)][:: 1 if s < 0 else -1] if s < 0 else [(-0.6, 0.24), (-0.62, 0.5), (-0.2, 0.58), (0.3, 0.42), (0.1, 0.22)])
        crack(g, side, [(0.1, 0.98), (0.02, 0.85), (0.32, 0.74), (0.32, 0.62), (0.66, 0.46), (0.58, 0.2)], 0.2, veins=0, seed=4 + s)
        g.studs(side, [(-0.84, 0.12), (0.84, 0.1), (-0.82, 0.74), (0.82, 0.68), (0.4, 0.1)], 0.17)
        small = shard(g, UPPER, [(s * 91, 16.6, 15.2), (s * 110, 17.0, 14.0), (s * 128, 16.8, 15.4), (s * 144, 17.4, 14.5)], 1, push=0.1, tilt=(-3, 3 * s), whole=True)
        crack(g, small, [(-0.1, 0.03), (0.12, 0.28), (-0.12, 0.52), (0.06, 0.9)], 0.18, seed=8 + s)
        g.studs(small, [(-0.8, 0.2), (0.8, 0.22)], 0.15)
        with g.close():
            over = shard(g, UPPER, [(s * 92, 23.2, 22.4), (s * 112, 23.3, 22.2), (s * 140, 23.2, 22.3)], 1, push=0.05)
        g.studs(over, [(-0.6, 0.5), (0.6, 0.5)], 0.14)
        for a, z in ((60, 20.6), (60, 17.8), (118, 17.0)):
            g.post((math.sin(math.radians(s * a)) * 2.8, 0.9 + math.cos(math.radians(a)) * 2.8, z), UPPER(s * a, z - 0.6, 0.0), 0.36, 0, "Accent", 4)
    back = shard(g, UPPER, [(152, 22.3, 14.6), (172, 22.6, 16.0), (190, 22.2, 14.2), (208, 22.5, 15.4)], 3, push=0.05)
    pane(g, back, [(-0.6, 0.2), (0.55, 0.26), (0.4, 0.48), (-0.1, 0.56), (-0.6, 0.46)][::-1])
    crack(g, back, [(0.3, 0.98), (0.36, 0.84), (0.05, 0.74), (0.14, 0.6)], 0.2, veins=0, seed=12)
    crack(g, back, [(-0.74, 0.96), (-0.5, 0.82), (-0.6, 0.66), (-0.3, 0.6)], 0.15, seed=13)
    g.studs(back, [(-0.84, 0.1), (0.84, 0.1), (-0.84, 0.56), (0.84, 0.6), (0, 0.1)], 0.17)
    for a, z in ((0, 20.8), (0, 18.0), (180, 20.4), (180, 17.6)):
        g.post((0, 1.0 + math.cos(math.radians(a)) * 2.6, z), UPPER(a, z - 0.4, 0.0), 0.4, 0, "Accent", 4)

    # The lower shell. A piece is missing at the back, so the ram and the socket show.
    front = shard(g, LOWER, [(-31, 10.4, 5.4), (-10, 12.3, 4.6), (12, 9.9, 5.2), (31, 12.0, 4.9)], 2, push=0.05)
    pane(g, front, [(-0.62, 0.42), (-0.12, 0.36), (-0.16, 0.74), (-0.5, 0.7)][::-1])
    crack(g, front, [(0.3, 0.02), (0.14, 0.16), (0.34, 0.3), (0.12, 0.46), (0.3, 0.66), (0.2, 0.86)], 0.2, veins=1, seed=20)
    g.studs(front, [(-0.84, 0.2), (0.84, 0.16), (-0.8, 0.84), (0.8, 0.84), (0.66, 0.5)], 0.17)
    for s in (-1, 1):
        k = 0.0 if s > 0 else 0.6
        side = shard(g, LOWER, [(s * 37, 11.9 - k, 5.2), (s * 56, 10.0 + k, 4.8), (s * 72, 12.5, 5.6), (s * 88, 10.6 + k, 5.0)], 2, push=0.12, tilt=(-2, 2 * s))
        crack(g, side, [(-0.36, 0.02), (-0.2, 0.18), (-0.42, 0.34), (-0.1, 0.52), (-0.24, 0.7), (0.02, 0.9)], 0.2, veins=1, seed=22 + s)
        pane(g, side, [(0.06, 0.24), (0.64, 0.2), (0.6, 0.56), (0.24, 0.62)][::-1 if s > 0 else -1] if s > 0 else [(0.06, 0.24), (0.24, 0.62), (0.6, 0.56), (0.64, 0.2)][::-1])
        g.studs(side, [(-0.82, 0.2), (0.84, 0.12), (-0.8, 0.84), (0.8, 0.82)], 0.17)
        rear = shard(g, LOWER, [(s * 95, 12.6, 6.4), (s * 110, 11.4, 5.0), (s * 124, 12.4 + k * 0.6, 7.0)], 2, push=0.1, tilt=(1, -2 * s))
        crack(g, rear, [(0.1, 0.02), (-0.1, 0.2), (0.16, 0.38), (-0.06, 0.6), (0.1, 0.8)], 0.17, seed=26 + s)
        g.studs(rear, [(-0.76, 0.14), (0.76, 0.14), (-0.7, 0.76)], 0.15)
        for a, z in ((62, 9.0), (62, 6.4), (113, 8.4)):
            g.post((math.sin(math.radians(s * a)) * 1.8, 2.2 + math.cos(math.radians(a)) * 1.8, z), LOWER(s * a, z + 0.2, 0.0), 0.36, 0, "Accent", 4)
    for z in (9.4, 6.6):
        g.post((0, 3.6, z), LOWER(0, z, 0.0), 0.4, 0, "Accent", 4)

    # Behind the star: the pair of rams, and a strut on both sides.
    g.slab(g.k, "Hardware", Matrix.Translation((0, 0, 18.0)), [(-2.9, -3.6), (2.9, -3.6), (2.9, -1.4), (-2.9, -1.4)], 0, 1.4, 0.2)
    g.lug((0, -0.7, 6.0), 2.7, 0.6)
    for s in (-1, 1):
        g.ram((s * 2.0, -2.9, 18.2), (s * 2.0, -0.7, 6.0), 0.66, 0.5)
        g.post((s * 4.3, -1.15, 17.6), (s * 4.12, -1.3, 8.8), 0.42, 1, feet=False)
        g.post((s * 1.8, 0.4, 8.5), (s * 4.1, -1.3, 8.5), 0.4, 1, feet=False)
        g.turn("Hardware", (s * 4.1, -1.3, 7.9), (s * 4.12, -1.3, 9.2), [(0, 0.4), (0.2, 0.62), (1, 0.62)], 8, True, True)
        g.turn("Accent", (s * 4.12, -1.3, 8.95), (s * 4.12, -1.3, 9.35), [(0, 0.76), (1, 0.76)], 8, True, True)
        g.bolt((s * 4.1, -1.3, 7.95), -Zv, 0.3)
        g.slab(g.k, "Hardware", Matrix.Translation((s * 3.4, -0.9, 17.0)), box(-1.3, -0.6, 1.3, 0.6, 0.2), 0, 1.0, 0.1)
        g.hose([(s * 1.0, -1.5, 18.4), (s * 0.8, -3.7, 15.4), (s * 0.9, -3.0, 11.0), (s * 0.7, -0.8, 7.0)], 0.27, far=False)
    with g.close():
        g.post((0, 0.6, 6.0), (0, -0.7, 6.0), 0.6, 0)


# ---------------------------------------------------------------- shin


def crescent(g, z, r, turn, ch, seed):
    """A broken ring: pieces of shell on a gold rail that a post holds, each one turned a little out of place."""
    y = 1.5 - (-z - 3) * 0.28
    at = lambda a, h, d: V((math.sin(turn + math.radians(a)) * (r + d), y + math.cos(turn + math.radians(a)) * (r + d), z + math.radians(a) * 0.5 + h))
    dice = random.Random(seed)
    high = lambda a: 2.65 * max(0.02, math.cos(math.radians(a) / 2.3 * math.pi / 2)) ** 0.7
    edges = [-124, -84, -44, 4, 46, 84, 122]
    g.rib([at(a, 0, -0.42) for a in range(-114, 115, 38)], 0.28, sides=3)
    for i, (a, b) in enumerate(zip(edges, edges[1:])):
        a, b = a + 2.4, b - 2.4
        cols = []
        for k in range(4 if b - a > 36 else 3):
            x = a + (b - a) * k / (3 if b - a > 36 else 2)
            h = high(x)
            jag = min(0.55, h * 0.3)
            cols.append((x, h + dice.uniform(-jag, jag * 0.4), -h + dice.uniform(-jag * 0.4, jag)))
        end = i in (0, len(edges) - 2)
        piece = shard(g, at, cols, 1, 0.45, ch=ch, push=dice.uniform(0, 0.25), tilt=(dice.uniform(-3, 3), dice.uniform(-3, 3)))
        if i in (1, 3, 5) and not end:
            line = [(-0.62, 0.3), (0.56, 0.24), (0.64, 0.62), (-0.1, 0.74), (-0.56, 0.68)]
            pane(g, piece, line if i == 3 else [(-u, v) for u, v in line[::-1]], sky, 6)
            g.studs(piece, [(-0.82, 0.2), (0.82, 0.8), (-0.8, 0.84), (0.82, 0.14)], 0.14)
        else:
            if end:
                crack(g, piece, [(0.1, 0.06), (-0.16, 0.34), (0.12, 0.58), (-0.05, 0.94)], 0.16, veins=1, seed=seed + i)
            else:
                crack(g, piece, [(-0.1, 0.02), (0.16, 0.22), (-0.2, 0.44), (0.12, 0.66), (-0.04, 0.97)], 0.24, veins=3, seed=seed + i)
                with g.close():
                    crack(g, piece, [(0.72, 0.03), (0.5, 0.2), (0.66, 0.38)], 0.15, veins=1, seed=seed + i + 3)
            g.studs(piece, [(-0.78, 0.2), (0.8, 0.8), (-0.78, 0.8)] if not end else [(-0.6, 0.5), (0.6, 0.5)], 0.14)
        m = (a + b) / 2
        g.bolt(at(m, 0, -0.5), at(m, 0, 1) - at(m, 0, 0), 0.3, "Hardware")
    return at


def shin(g):
    path = [V((0, 1.9, -1.8)), V((0, 1.4, -5.6)), V((0, 0.5, -9.4)), V((0, -0.8, -13.2)), V((0, -2.0, -16.8))]
    g.on("shin", path[2])
    g.drum(KNEE, 2.5, 4.3, "Glow", jewel(KNEE, 1.1))

    # The knee guard: a spear of black crystal that split down its middle. The light holds its halves together.
    line = around([(12, (7.9, 0, 0)), (8.8, (6.85, 0, 0)), (4.8, (5.9, 0, 0)), (0.4, (5.2, 0, 0)), (-3.0, (4.3, 0, 0))])
    
    def at(x, z, d):
        bend = 0.36 * (abs((z * 0.62) % 2 - 1) * 2 - 1) * (1 - min(1, abs(x) / 1.6))  # the split runs in a zigzag
        return line(0, z, 0) + V((x + bend, d - 0.12 * x * x, 0))

    left = shard(g, at, [(-2.15, 2.0, 0.2), (-1.2, 5.0, -1.7), (-0.34, 8.9, -2.6)], 4, 0.6)
    right = shard(g, at, [(0.34, 7.0, -2.9), (1.25, 4.0, -1.9), (2.15, 1.6, -0.4)], 4, 0.6, ch="Secondary", push=0.15, tilt=(0, 3))
    tip = shard(g, at, [(0.2, 8.6, 7.7), (0.62, 7.9, 6.9), (0.95, 6.4, 5.6)], 1, 0.5, push=0.1)
    g.studs(tip, [(0.1, 0.5)], 0.13)
    with g.tint(lambda at: blend([PALE, BRIGHT, BRIGHT, VIOLET, DEEP], abs(at.z - 2.2) / 6.6)):
        g.rib([at(0, z, 0.12) for z in (8.0, 5.4, 2.6, 0, -2.4)], 0.5, "Glow", 5)
        g.rib([at(x, z, 0.2) for x, z in ((0.1, 7.3), (0.5, 6.8), (0.9, 5.4))], 0.16, "Glow", 4)
    for p, s in ((left, 1), (right, -1)):
        crack(g, p, [(s * -0.55, 0.3), (s * -0.2, 0.42), (s * -0.42, 0.56), (s * 0.0, 0.7), (s * -0.16, 0.86)], 0.17, seed=31 + s)
        g.studs(p, [(s * 0.5, 0.78), (s * 0.3, 0.3), (s * 0.4, 0.55)], 0.16)
    g.slab(g.k, "Hardware", Matrix.Translation((0, 0, -0.4)), box(-1.5, 3.2, 1.5, 5.1, 0.3), 0, 3.0, 0.2)
    g.slab(g.k, "Hardware", lambda y, z, d: V((d, y, z)), [(4.3, 2.0), (5.4, 2.0), (5.9, 4.8), (6.6, 7.4), (5.9, 5.8), (5.0, 4.0)], -0.45, 0.45, 0.15, both=True)

    # The light in the shin, between two gold nozzles.
    g.core(path, [0.9, 1.7, 2.15, 1.7, 0.8], fire, 9, 10, HOT)
    for a, b, r in ((path[0] + Zv * 0.2, path[0].lerp(path[1], 0.3), 1.45), (path[4] - Zv * 0.2, path[4].lerp(path[3], 0.3), 1.35)):
        g.turn("Hardware", a, b, [(0, r + 0.3), (0.7, r + 0.15), (1, r)], 10, True)
        g.turn("Accent", a.lerp(b, 0.72), a.lerp(b, 1.04), [(0, r + 0.32), (0.5, r + 0.36), (1, r + 0.05)], 12)
    for s in (-1, 1):
        g.post(KNEE + V((s * 2.9, -0.8, -1.4)), ANKLE + V((s * 2.4, 0.3, 1.0)), 0.6, 4, sink=(1.4, 1.2))

    for i, (z, r, turn, ch) in enumerate(((-4.6, 4.2, 0.5, "Primary"), (-9.8, 4.75, 2.5, "Secondary"), (-14.6, 4.3, 4.5, "Primary"))):
        at = crescent(g, z, r, turn, ch, 40 + i * 9)
        y = 1.5 - (-z - 3) * 0.28
        bone = KNEE.lerp(ANKLE, (1 - z) / 19.6)
        for a in (-62, 62):  # arms from the bone to the rail
            end = at(a, 0, -0.4)
            side = 1 if end.x > 0 else -1
            root = V((side * 2.65, bone.y - 0.3, end.z))
            g.post(root, end, 0.36, 0, "Hardware", feet=False)
        end = at(0, 0, -0.4)
        root = V((max(-2.65, min(2.65, end.x)), bone.y - 0.3, end.z))
        if abs(end.x) > 1.5:
            g.post(root, end, 0.42, 0, "Hardware", feet=False)

    g.lug((0, -1.7, -2.6), 1.4, 0.62)
    g.post((0, 0.6, -1.4), (0, -1.7, -2.6), 0.6, 0)
    g.ram((0, -1.7, -2.6), (0, -4.3, -16.4), 0.7)
    g.lug((0, -4.3, -16.4), 1.3, 0.55)
    g.post((0, -4.3, -16.4), (0, -2.8, -17.6), 0.55, 0)


# ---------------------------------------------------------------- foot


def toe(g, a, b, c, wide, seed):
    """A black hook with a gold tip, under two pieces of broken shell with light between them."""
    a, b, c = V(a), V(b), V(c)
    way = V((b.x - a.x, b.y - a.y, 0)).normalized()
    side = V((way.y, -way.x, 0))
    knee = a.lerp(b, 0.7)
    g.spike(g.k, "Hardware", [a, knee, b.lerp(c, 0.45) + Zv * 0.3 + way * 0.25, c.lerp(b, 0.2)], [1.45, 1.35, 0.95, 0.5], 6)
    g.spike(g.k, "Accent", [b.lerp(c, 0.5) + Zv * 0.2 + way * 0.2, c.lerp(b, 0.16) + way * 0.1, c], [0.98, 0.52, 0.1], 6)
    line = [a + Zv * 0.95, knee + Zv * 1.25, b + Zv * 0.95 + way * 0.35, b.lerp(c, 0.55) + Zv * 0.5 + way * 0.75]
    outs = [Zv, (Zv + way * 0.25).normalized(), (Zv + way * 0.8).normalized(), (Zv + way * 1.4).normalized()]

    def at(x, s, d):
        s = min(max(s, 0), 0.9999) * 3
        i, t = int(s), s - int(s)
        k = 1 - 0.42 * max(0, (s - 1.4) / 1.6)
        return line[i].lerp(line[i + 1], t) + side * x * k + outs[i].lerp(outs[i + 1], t).normalized() * (d - 0.2 * x * x)

    dice = random.Random(seed)
    j = [dice.uniform(-0.05, 0.05) for _ in range(6)]
    one = shard(g, at, [(-wide, 0.2 + j[0], 0.72 + j[1]), (-wide * 0.6, 0.04, 0.9), (-0.3, 0.12 + j[2], 0.99)], 3, 0.42, push=0.05)
    two = shard(g, at, [(0.3, 0.02 + j[3], 0.9 + j[4]), (wide * 0.6, 0.12, 0.96), (wide, 0.26 + j[5], 0.76)], 3, 0.42, push=0.1)
    with g.tint(rift):
        g.rib([at(0, s, 0.1) for s in (0.08, 0.34, 0.66, 0.94)], 0.34, "Glow", 4)
    for p, s in ((one, 1), (two, -1)):
        g.studs(p, [(-s * 0.5, 0.2), (-s * 0.55, 0.52), (-s * 0.4, 0.8)], 0.15)
    d = (b - a).normalized()
    g.collar(a.lerp(b, 0.26), d, 1.62, 0.26, "Accent", 8)


def foot(g):
    g.on("foot", (0, 0, -21.6))
    g.drum(ANKLE, 1.95, 3.3, "Glow", jewel(ANKLE, 0.9))
    g.turn("Hardware", (0, -0.9, -19.6), (0, -0.9, -23.0), [(0, 1.8), (0.35, 2.6), (0.8, 2.4), (1, 1.7)], 12, True, True)
    g.turn("Accent", (0, -0.9, -21.6), (0, -0.9, -22.1), [(0, 2.6), (0.2, 2.72), (0.8, 2.72), (1, 2.55)], 12)
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        g.bolt((math.cos(a) * 2.6, math.sin(a) * 2.6 - 0.9, -21.85), (math.cos(a), math.sin(a), 0), 0.13, "Hardware")
    # A shell over the instep, broken in two, and the light of the sole.
    line = [V((0, -0.2, -19.7)), V((0, 1.5, -19.9)), V((0, 3.0, -20.8))]

    def at(x, s, d):
        i, t = min(int(s * 2), 1), s * 2 - min(int(s * 2), 1)
        return line[i].lerp(line[i + 1], t) + V((x, 0, 0)) + (Zv + Yv * (0.15 + 0.5 * s)).normalized() * (d - 0.14 * x * x)

    one = shard(g, at, [(-2.1, 0.3, 0.7), (-1.2, 0.05, 0.95), (-0.34, 0.0, 0.86)], 2, 0.42)
    two = shard(g, at, [(0.34, 0.06, 0.98), (1.2, 0.0, 0.88), (2.1, 0.24, 0.74)], 2, 0.42, push=0.1)
    with g.tint(rift):
        g.rib([at(0, s, 0.08) for s in (0.04, 0.5, 0.92)], 0.36, "Glow", 4)
    for p, s in ((one, 1), (two, -1)):
        g.studs(p, [(-s * 0.6, 0.3), (-s * 0.6, 0.72), (s * 0.4, 0.5)], 0.16)
    under = lambda x, y, z: V((x, y - 0.9, -22.95 - z))
    g.hoop(g.k, "Accent", under, (0, 0), 1.2, 1.75, -0.1, 0.25, 14)
    with g.tint(lambda at: blend([HOT, PALE, BRIGHT, VIOLET, DEEP], V((at.x, at.y + 0.9)).length / 1.3)):
        g.disc(g.k, "Glow", under, (0, 0), 1.25, -0.1, 0.12, 14, 0.5)
    for i, (x, ahead) in enumerate(((0, 7.8), (3.8, 5.7), (-3.8, 5.7))):
        toe(g, (x * 0.3, 0.2, -21.4), (x * 0.92, ahead * 0.62, -21.6), (x * 1.18, ahead, -24.95), 1.45 if x == 0 else 1.35, 60 + i * 5)
    toe(g, (0, -2.2, -21.2), (0, -5.3, -21.6), (0, -7.45, -24.9), 1.4, 80)


def build():
    g = Limb("ForbiddenLeg3", PAINTS, sky)
    g.b.shine["Primary"] = (0.3, 0.4)
    thigh(g)
    shin(g)
    foot(g)
    return g.b


SHADES = {"Glow": tinted(GLOW)}
