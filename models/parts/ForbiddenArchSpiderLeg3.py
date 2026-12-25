"""Banned Verse: an arched spider leg out of a sealed book that breaks open, black shards of its verse that burst away from magenta light.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20).

The light runs along the thigh and over the knee, where the broken seal sits with its lock. A chain still holds the thigh. The
great bow in front of the shin is broken too, and every piece carries lines of the verse."""

from mathutils import Matrix

from parts.ForbiddenArchSpiderLeg import *  # noqa: F403

GRADE = "Forbidden"
PLAIN = 10480
PAINTS = dict(
    Primary="#1c161f",  # black glass
    Secondary="#4e1a4a",  # plum enamel
    Accent="#d6ac62",  # gold
    Copper="#8f6c48",
    Hardware="#100e13",
    Detail="#7f7a86",
    Glow="#ffe2f8",
)
GLOW = "#ffe2f8"
MESHES = meshes_()
SHADES = {"Glow": tinted(GLOW)}
VOID, PLUM, MAG, PINK, WHITE = (hex_(c) for c in ("#22021e", "#5c0650", "#c808a0", "#ff40c8", "#ffe2f8"))


def ink(at, size=0.6):
    """A window full of magenta smoke."""
    n = 0.5 + 0.9 * noise.noise(V(at) * size) + 0.4 * noise.noise(V(at) * size * 2.6)
    return blend([PLUM, MAG, MAG, MAG, PINK], n * 0.8)


# ---------------------------------------------------------------- shards


def plane(at, x, n):
    """A plane from its way along and its way out."""
    n = V(n).normalized()
    x = (V(x) - n * V(x).dot(n)).normalized()
    f = Matrix((x, n.cross(x), n)).transposed().to_4x4()
    f.translation = V(at)
    return f


def tilted(f, up=0.0, turn_=0.0, roll=0.0):
    """The plane with its far end lifted, then turned on itself."""
    return f @ Matrix.Rotation(-up, 4, "Y") @ Matrix.Rotation(roll, 4, "X") @ Matrix.Rotation(turn_, 4, "Z")


def flipped(o):
    return [(x, -y) for x, y in o][::-1]


def middle(o):
    return sum(p[0] for p in o) / len(o), sum(p[1] for p in o) / len(o)


def reach(o, y):
    """How far an outline goes to both sides at a height."""
    xs = []
    for (x0, y0), (x1, y1) in zip(o, o[1:] + o[:1]):
        if (y0 <= y) != (y1 <= y):
            xs.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return (min(xs), max(xs)) if len(xs) > 1 else (0, 0)


def bar(q, f, x0, y0, x1, y1, ch="Glow", high=0.07):
    skin(q, ch, [[f @ V((x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))] for z in (-0.05, high)], False, True)


def verse(k, m, f, o, lines, seed, gap=0.2, tall=0.12):
    """Lines of writing that burn in a plate: a bar for each word, and close up the letters that hang from it."""
    dice = random.Random(seed)
    low, top = min(p[1] for p in o), max(p[1] for p in o)
    with tint(lambda at: blend([MAG, PINK, WHITE, PINK], 0.5 + 0.9 * noise.noise(at * 0.7))):
        for i in range(lines):
            y = low + (top - low) * (i + 0.62) / (lines + 0.2)
            x0, x1 = reach(o, y)
            x0, x1 = x0 + gap, x1 - gap
            if x1 - x0 < 0.5:
                continue
            cut = x0 + (x1 - x0) * dice.uniform(0.62, 0.86)
            for j, (a, b) in enumerate(((x0, cut - 0.12), (cut + 0.12, x1))):
                if b - a < 0.12:
                    continue
                bar(m if j else k, f, a, y, b, y + tall)
                x = a + 0.06
                while x < b - 0.06:
                    deep = dice.choice((0.14, 0.2, 0.28))
                    bar(m, f, x, y - deep, x + 0.07, y + 0.01, high=0.06)
                    if dice.random() < 0.45:
                        bar(m, f, x, y - deep - 0.05, x + dice.uniform(0.12, 0.2), y - deep + 0.02, high=0.06)
                    elif dice.random() < 0.4:
                        bar(m, f, x, y + tall - 0.01, x + 0.07, y + tall + 0.13, high=0.06)
                    x += dice.uniform(0.17, 0.3)


def shard(k, m, f, o, seed, ch="Primary", peak=0.5, top=0.64, lines=3, base=0.4, tip=0, light=True):
    """A piece of black glass in a gold edge: broad cuts up to a flat face with the verse on it, a gold claw on its point, and a
    burning belly on the side it broke from."""
    cx, cy = middle(o)
    small = [(cx + (x - cx) * top, cy + (y - cy) * top) for x, y in o]
    skin(k, "Accent", [[f @ V((*p, z)) for p in inset(o, -0.15)] for z in (0.0, 0.28)], False, True)
    skin(k, ch, [[f @ V((*p, z)) for p in q] for q, z in ((o, 0.2), (o, base), (small, base + peak))], False, True)
    if light:
        with tint(lambda at: blend([PINK, PINK, MAG, PLUM, VOID], (at - f @ V((cx, cy, -0.4))).length / 2.2)):
            skin(k, "Glow", [[f @ V((cx + (x - cx) * g, cy + (y - cy) * g, z)) for x, y in o] for g, z in ((1.0, 0.02), (0.42, -0.45))], True, True)
        for x, y in o[::2]:  # black veins where it broke, close up
            a, b = V((x, y)), V((cx, cy))
            bar_ = [f @ V((*a.lerp(b, t), -0.48 * t - 0.02)) for t in (0.06, 0.3, 0.62)]
            pipe(m, "Hardware", bar_, lambda t: 0.13 - 0.1 * t, 4, 1)
    else:
        skin(k, "Hardware", [[f @ V((*p, z)) for p in o] for z in (0.1, 0.0)], True, True)
    g = f @ Matrix.Translation((0, 0, base + peak))
    verse(k, m, g, small, lines, seed)
    rimmed(m, g, small, -0.02, 0.05, 0.06, "Copper")
    # the claw on the point, and studs on the cuts
    a, b, c = (V(o[(tip + i) % len(o)]) for i in (-1, 0, 1))
    claw = [b + (a - b).normalized() * min(0.85, (a - b).length * 0.5), b, b + (c - b).normalized() * min(0.85, (c - b).length * 0.5), b + ((a - b).normalized() + (c - b).normalized()) * 0.2]
    out = (b - V((cx, cy))).normalized() * 0.2
    slab_(k, "Accent", f, [tuple(p + out) for p in claw], -0.08, base + 0.16)
    for i in range(len(o)):
        if i != tip % len(o):
            p, q = V(o[i]), V(small[i])
            r = p.lerp(q, 0.42)
            nut(m, f, r.x, r.y, base + peak * 0.36, 0.12)


def splinter(q, ch, a, b, r, flat=0.6):
    """A thin sliver, thickest in its first third."""
    a, b = V(a), V(b)
    f, n = along(a, b), (b - a).length
    solid(q, ch, [[f @ V((x * r * g, y * r * flat * g, n * t)) for x, y in ((1, 0), (0.1, 1), (-0.8, 0.2), (0, -1))] for t, g in ((0, 0.35), (0.3, 1.0), (1, 0.04))])


def beam(k, a, b, r=0.36, far=0.2):
    """A beam that holds a shard: white where it leaves the light."""
    a, b = V(a), V(b)
    with tint(lambda at: blend([WHITE, PINK, PINK], (at - a).length / max(1.0, (b - a).length))):
        husk(k, "Glow", a, b, [(0, r), (1, far)], 5)


def chain(k, m, pts, hot=None):
    """Heavy links, each one standing across the last. One of them burns through."""
    path = curve([V(p) for p in pts], 5)
    long = sum((b - a).length for a, b in zip(path, path[1:]))
    n = int(long / 0.98)
    spots = []
    for i in range(n + 1):
        gone, want = 0.0, long * i / n
        for a, b in zip(path, path[1:]):
            d = (b - a).length
            if gone + d >= want - 1e-6:
                spots.append((a.lerp(b, (want - gone) / d), (b - a).normalized()))
                break
            gone += d
    s = 1 if spots[0][0].y > 0 else -1
    for i, (c, d) in enumerate(spots):
        f = plane(c, d, SIDE * s)
        if i % 2 == 0:
            o = [(-0.9, 0), (-0.5, -0.5), (0.5, -0.5), (0.9, 0), (0.5, 0.5), (-0.5, 0.5)]
            b = inset(o, 0.24)
            rows = [[f @ V((*p, z)) for p in q] for q, z in ((o, -0.1), (inset(o, 0.08), 0.17), (b, -0.1))]
            bm = k.mesh["Accent" if i % 4 == 0 else "Copper"]
            made = [[bm.verts.new(p) for p in r] for r in rows]
            for j, r in enumerate(made):
                up = made[(j + 1) % 3]
                for x in range(6):
                    bm.faces.new((r[x], r[(x + 1) % 6], up[(x + 1) % 6], up[x]))
        elif i == hot:
            with tint(lambda at: blend([PINK, WHITE], 0.5 + d.dot(at - c))):
                slab_(k, "Glow", f, box(-0.66, -0.15, 0.66, 0.15), -0.32, 0.32)
        else:
            slab_(k, "Detail", f, box(-0.66, -0.12, 0.66, 0.12), -0.3, 0.3)


# ---------------------------------------------------------------- the thigh

# The light: along the bone, up over the knee, and out in a point.
CORE = Way([th(2.8, 1.75), th(8.6, 1.95), th(14.2, 2.2), th(18.6, 3.1), th(21.8, 3.3), th(24.6, 2.9)], [(1.1, 0.85), (1.2, 0.95), (1.15, 0.9), (0.95, 0.75), (0.75, 0.6), (0.04, 0.04)], CROWN)


def heart(at):
    """Hot along the middle of the light, almost black at its top and its floor, and dying toward both of its ends."""
    p = V((at.x, 0, at.z))
    off = min((p - c).length for c in CORE.path)
    return blend([PINK, MAG, PLUM, VOID], off / 1.1 + (p - th(13.0, 2.0)).length / 60 + 0.25 * noise.noise(V(at) * 0.9))


BIG = [(-2.5, -0.8), (-1.7, -2.1), (0.7, -2.2), (1.9, -1.2), (3.0, 0.1), (1.7, 1.1), (0.5, 2.25), (-1.5, 1.8), (-2.7, 0.6)]
WIDE = [(-2.3, -1.2), (-0.8, -2.3), (1.3, -1.7), (2.9, -0.5), (1.6, 0.9), (1.0, 2.1), (-0.9, 2.3), (-2.4, 1.0)]
SIDEWAYS = [(-1.9, -0.8), (-0.5, -1.35), (1.1, -0.95), (2.5, 0.2), (0.9, 0.85), (-0.2, 1.3), (-1.7, 0.8)]
SLIM = [(-1.7, -0.6), (0.2, -1.1), (2.2, -0.3), (1.0, 0.7), (-0.6, 1.05), (-1.9, 0.5)]


def around(w, t, phi):
    """The way out of the light at an angle from its top."""
    return w.up(t) * math.cos(phi) + SIDE * math.sin(phi)


def thigh(k, m):
    bearing(k, m)
    bone(k, m, th(2.6), th(18.8), 0.95, 1.0, 4)
    for s in (-1, 1):  # the fork that holds the knee
        f = flank(th(18.4, 0, s * 1.45), s, CROWN)
        lean = 1 if f.to_3x3().col[0].dot(CLIMB) > 0 else -1
        trimmed(k, f, turn([(-1.6, -0.95), (1.6, -1.55), (2.6, -0.6), (2.6, 0.6), (1.6, 1.55), (-1.6, 0.95)], lean), 0.5)
        for x, y in ((-1.0, 0.7), (-1.0, -0.7)):
            nut(m, f, x * lean, y, 0.5, 0.17)
    # the light itself: a rough crystal with a white vein down both flanks
    n = 11
    with tint(heart):
        rows = []
        for i in range(n + 1):
            t, g = i / n, 1.0 + (0.16 if i % 2 else -0.1)
            c, u, (a, b) = CORE.at(t), CORE.up(t), CORE.size(t)
            rows.append([c + SIDE * x * a * g + u * z * b * g for x, z in ((-1.0, -0.1), (-0.55, 0.9), (0.55, 0.9), (1.0, -0.1), (0.6, -1.0), (-0.6, -1.0))])
        solid(k, "Glow", rows)
    with tint(lambda at: blend([WHITE, WHITE, PINK, MAG], (V((at.x, 0, at.z)) - th(13.0, 2.0)).length / 13)):
        for s in (-1, 1):
            pipe(k, "Glow", [CORE.at(i / n) + SIDE * s * CORE.size(i / n)[0] * (1.16 if i % 2 else 0.9) - CORE.up(i / n) * 0.1 for i in range(0, n, 2)], 0.12, 3, 1)
    dice = random.Random(5)
    for i in range(64):  # small crystals grow out of it, and dark hoops cut it into cells, close up
        t, s = 0.04 + 0.84 * (i // 2) / 32, 1 if i % 2 else -1
        r = around(CORE, t, s * dice.uniform(0.9, 2.1))
        a = CORE.at(t) + r * CORE.size(t)[0] * 0.75
        with tint(dice.choice((MAG, PINK, PINK, WHITE))):
            splinter(m, "Glow", a, a + (r + CORE.way(t) * dice.uniform(0.6, 1.6)).normalized() * dice.uniform(0.6, 1.05), dice.uniform(0.12, 0.2), 1.0)
    for i in range(20):
        t = 0.05 + 0.86 * i / 19
        c, u, (a, b) = CORE.at(t), CORE.up(t), CORE.size(t)
        pipe(m, "Hardware", [c + SIDE * x * a * 1.13 + u * z * b * 1.13 for x, z in ((0.6, -1.0), (1.0, -0.1), (0.55, 0.9), (-0.55, 0.9), (-1.0, -0.1), (-0.6, -1.0))], 0.07, 4, 1)
    # gold ribs around it
    for t in (0.1, 0.29, 0.49, 0.68):
        c, u, (a, b) = CORE.at(t), CORE.up(t), CORE.size(t)
        d = CORE.way(t)
        for q, ch, r, e in ((k, "Accent", 0.2, 0.0), (m, "Hardware", 0.13, 0.24), (m, "Hardware", 0.13, -0.24)):
            pipe(q, ch, [c + d * e + SIDE * x * (a + 0.42) + u * z * (b + 0.32) for x, z in ((1, -1.25), (1.02, 0.1), (0.6, 0.95), (-0.6, 0.95), (-1.02, 0.1), (-1, -1.25))], r, 3 if q is k else 6, 1)
    # the shards of the verse: a great one over each stretch of light, a smaller one on both flanks, 
    great = ((0.105, BIG, 0.85, 0.26, 0.1), (0.3, flipped(WIDE), 1.15, 0.34, -0.12), (0.5, BIG, 1.35, 0.36, 0.1), (0.7, WIDE, 0.85, 0.26, -0.1), (0.875, flipped(SIDEWAYS), 0.45, 0.12, 0.0))
    for i, (t, o, lift, up, turn_) in enumerate(great):
        c, u, d = CORE.at(t), CORE.up(t), CORE.way(t)
        f = tilted(plane(c + u * (CORE.size(t)[1] + lift), d, u), up, turn_, 0.1 * (-1) ** i)
        shard(k, m, f, o, 20 + i, "Secondary" if i in (1, 3) else "Primary", lines=4 if i < 4 else 2, tip=max(range(len(o)), key=lambda j: o[j][0]))
        beam(k, CORE.at(t) + u * 0.4, f @ V((0, 0, -0.2)), 0.44, 0.3)
        for e in (-1, 1):  # thin ones beside it, close up
            beam(m, CORE.at(t + e * 0.02) + u * 0.4, f @ V((e * 1.1, 0.7 * e, -0.2)), 0.2, 0.08)
    for i, (t, o, phi) in enumerate(((0.17, SIDEWAYS, 1.2), (0.38, SLIM, 1.25), (0.575, SIDEWAYS, 1.2), (0.78, SLIM, 1.2))):
        for s in (-1, 1):
            r = around(CORE, t, s * phi)
            f = tilted(plane(CORE.at(t) + r * (CORE.size(t)[0] + 0.85), CORE.way(t), r), 0.34, 0.12 * s)
            q = o if s > 0 else flipped(o)
            shard(k, m, f, q, 40 + 2 * i + (s > 0), "Primary" if i in (1, 3) else "Secondary", 0.36, lines=2, base=0.34, tip=max(range(len(q)), key=lambda j: q[j][0]))
            beam(k, CORE.at(t) + r * 0.5, f @ V((0.2, 0, -0.2)), 0.34)
    # the chain that still holds it, along both flanks
    for s in (-1, 1):
        chain(k, m, [th(4.0, 0.35, s * 1.42), th(7.5, -0.15, s * 1.42), th(11.5, -0.1, s * 1.42), th(15.6, 0.4, s * 1.42)], 5)
        for t, h in ((3.9, 0.35), (15.9, 0.42)):
            lathe(k, "Accent", th(t, h, s * 0.8), th(t, h, s * 1.85), [(0, 0.5), (0.7, 0.5), (1, 0.34)], 8)
    a, b = th(4.2, -2.5), th(16.4, -3.0)
    for s in (-1, 1):
        ram_(k, m, a + SIDE * s * 1.25, b + SIDE * s * 1.25, 0.55)
    for p, q in ((th(4.4, -0.6), a), (th(16.2, -0.6), b)):
        stay_(k, m, p, q, 0.5)
        husk(k, "Detail", q - SIDE * 2.1, q + SIDE * 2.1, [(0, 0.3), (1, 0.3)], 6, True, True)
    for t in (7.2, 10.4, 13.6):  # a keel plate on the floor of the bone, between the rams
        f = face(th(t, -0.98), CLIMB, SIDE, -CROWN)
        trimmed(k, f, box(-1.2, -0.62, 1.2, 0.62, 0.3), 0.36, 0.1, back=False)
        for x in (-0.8, 0.8):
            nut(m, f, x, 0, 0.36, 0.14)


# ---------------------------------------------------------------- the seal


def seal(k, m, s):
    """The seal on one flank of the knee: a black star with eight points that has cracked in two over the light, and its lock."""
    c = KNEE
    husk(k, "Hardware", c + SIDE * s * 1.85, c + SIDE * s * 2.45, [(0, 2.1), (0.5, 2.7), (1, 2.7)], 12)
    for i in range(16):  # ribs on its back
        a = TAU * i / 16
        pipe(m, "Detail", [pol(c, 2.0, a, s * 1.88), pol(c, 2.6, a, s * 2.12)], 0.09, 6, 1)
    f = flank(c + SIDE * s * 2.5, s)
    with tint(lambda at: blend([WHITE, PINK, MAG, MAG], (at - f.translation).length / 2.9)):
        slab_(k, "Glow", f, poly(12, 2.62), -0.12, 0.14)
    star = [(math.cos(TAU * (i + 0.5) / 16) * r, math.sin(TAU * (i + 0.5) / 16) * r) for i, r in ((i, 3.5 if i % 2 else 2.72) for i in range(16))]
    start = 1
    ring = star[start:] + star[:start]
    a, b = V(ring[0]), V(ring[8])
    d = (b - a).normalized()
    n = V((-d.y, d.x))
    jag = [a.lerp(b, t) + n * j for t, j in ((0.14, 0.34), (0.3, -0.3), (0.45, 0.42), (0.6, -0.28), (0.76, 0.36), (0.88, -0.2))]
    for side, piece, out in ((1, ring[0:9], 0.0), (-1, ring[8:] + ring[:1], 0.32)):
        edge = [p for p in (jag[::-1] if side > 0 else jag)]
        inner = V(ring[4 if side > 0 else 12]).normalized()
        gap = inner * 0.2
        o = [tuple(V(p) + gap) for p in piece] + [tuple(p + gap) for p in edge]
        if sum(o[i][0] * o[(i + 1) % len(o)][1] - o[(i + 1) % len(o)][0] * o[i][1] for i in range(len(o))) < 0:
            o = o[::-1]
        g = f @ Matrix.Translation((*(inner * out), 0.16 + out))
        trimmed(k, g, o, 0.42, 0.13)
        for p in piece[1:-1]:  # a rune under each point, and a stud in each corner
            p = V(p)
            r = g @ Matrix.Translation((*(p.normalized() * 2.05 + gap), 0.42)) @ Matrix.Rotation(math.atan2(p.y, p.x) - math.pi / 2, 4, "Z")
            if p.length > 3:
                with tint(PINK):
                    bar(k, r, -0.09, -0.36, 0.09, 0.42)
                    bar(m, r, -0.32, 0.18, 0.32, 0.3)
                    bar(m, r, 0.1, -0.36, 0.34, -0.24)
                nut(m, r, 0, 0.88, 0, 0.13)
            else:
                with tint(MAG):
                    bar(m, r, -0.24, -0.12, 0.24, 0.02)
                    bar(m, r, -0.24, -0.36, -0.12, -0.1)
                    bar(m, r, 0.12, -0.1, 0.24, 0.2)
    # the lock in its middle, with the keyhole
    p = f.translation
    husk(k, "Accent", p + SIDE * s * 0.2, p + SIDE * s * 1.2, [(0, 1.28), (0.75, 1.28), (1, 1.05)], 10, False, True)
    husk(k, "Hardware", p + SIDE * s * 1.0, p + SIDE * s * 1.3, [(0, 0.96), (1, 0.9)], 10, False, True)
    g = f @ Matrix.Translation((0, 0, 1.3))
    with tint(lambda at: blend([WHITE, PINK], (at - g.translation).length / 0.9)):
        slab_(k, "Glow", g, [(-0.3, -0.62), (0.3, -0.62), (0.13, -0.02), (0.3, 0.2), (0.17, 0.48), (-0.17, 0.48), (-0.3, 0.2), (-0.13, -0.02)], -0.05, 0.1)
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        nut(m, f, math.cos(a) * 1.12, math.sin(a) * 1.12, 1.02, 0.1, "Detail")


# ---------------------------------------------------------------- the shin

BOW = Way([P(3.6, 16.9), P(8.3, 13.3), P(11.8, 7.9), P(13.15, 1.8), P(12.7, -5.5)], [(0.25, 0.35), (0.95, 1.25), (1.25, 1.5), (1.2, 1.45), (0.95, 1.15), (0.2, 0.3)], (1, 0, 0.3))
SPINE = Way([sh(2.8, 0.75), sh(8.0, 0.8), sh(14.0, 0.8), sh(20.2, 0.7)], [(1.35, 0.75), (1.5, 0.85), (1.4, 0.8), (1.0, 0.6)], FRONT)


def bow_fire(at):
    return blend([PINK, MAG, MAG, PLUM, MAG], (V((at.x, 0, at.z)) - KNEE).length / 24 + 0.3 * noise.noise(V(at) * 0.8))


def arc(k, m, w, t0, t1, seed, jag):
    """A broken length of the bow: plum in front of its light, with gold on both breaks and lines of the verse on its cheeks."""
    shape = ((0, 1.12), (0.72, 0.5), (1.0, -0.35), (0.62, -0.75), (-0.62, -0.75), (-1.0, -0.35), (-0.72, 0.5))
    n = t1 - t0

    def ring(t, g, side=0):
        out = []
        for j, (x, z) in enumerate(shape):
            q = t + side * jag[j] * 0.016
            a, b = w.size(q)
            out.append(w.at(q) + SIDE * x * a * g + w.up(q) * z * b * g)
        return out

    skin(k, "Secondary", [ring(t0, 1.0, -1), ring(t0 + n / 2, 1.04), ring(t1, 1.0, 1)], True, True)
    for t, e, s in ((t0, 0.012, -1), (t1, -0.012, 1)):
        skin(k, "Accent", [ring(t + e * 0.8, 0.98, s), ring(t + e * 0.5, 1.13, s), ring(t - e * 0.35, 1.1, s), ring(t - e * 0.35, 0.8, s)][0 if e > 0 else 0:])
    pipe(k, "Accent", [w.at(t) + w.up(t) * w.size(t)[1] * 1.15 for t in (t0 + n * 0.02, t0 + n / 2, t1 - n * 0.02)], 0.16, 3, 1)
    mid = t0 + n / 2
    long = (w.at(t1) - w.at(t0)).length
    a, b = w.size(mid)
    for s in (-1, 1):
        for j, (p, q, lines, x) in enumerate((((0, 1.12), (0.72, 0.5), 2, 0.34), ((0.72, 0.5), (1.0, -0.35), 1, 0.3))):
            p, q = (V((SIDE * s * u[0] * a + w.up(mid) * u[1] * b) * 1.04) for u in (p, q))
            c, e = w.at(mid) + (p + q) / 2, p - q
            out = w.way(mid).cross(e).normalized()
            out = out if out.dot(c - w.at(mid)) > 0 else -out
            f = plane(c, w.way(mid) * (1 if s > 0 else -1), out)
            h = e.length / 2
            if j and seed == 120:  # the last piece is too thin for a window
                continue
            if j == 0:
                o = box(-long * x, -h * 0.68, long * x, h * 0.68)
                skin(k, "Hardware", [[f @ V((*p, z)) for p in o] for z in (-0.08, 0.07)], False, True)
                rimmed(k, f, inset(o, -0.06), 0.0, 0.1, 0.16)
                verse(k, m, f @ Matrix.Translation((0, 0, 0.08)), o, 2, seed + (s > 0), 0.2, 0.13)
            else:
                pane(k, m, f, [(-long * 0.24, -h * 0.4), (long * 0.24, -h * 0.4), (long * 0.17, h * 0.45), (-long * 0.17, h * 0.45)], 0, stars=4, seed=seed + 5 + (s > 0), frame_=False)
                rimmed(m, f, [(-long * 0.26, -h * 0.5), (long * 0.26, -h * 0.5), (long * 0.18, h * 0.55), (-long * 0.18, h * 0.55)], 0, 0.1, 0.18)
                for y in (-0.38, 0.38):
                    nut(m, f, long * y, 0, 0, 0.14)


def page(k, m, w, t0, t1, seed, lit):
    """One scale over the bone of the shin, a page with two columns of the verse and a gold clasp down its fold."""
    n, rise = t1 - t0, 0.35
    scale_(k, m, w, arrow(t0, t1, 1.0, 0.2), "Primary", 0.5, bow_fire if lit else None, rise)
    long = (w.at(t1) - w.at(t0)).length
    a = w.size(t0 + n * 0.45)[0]
    for s in (-1, 1):
        f, lean = seat(w, t0 + n * 0.42, s * 0.34, 0.5 + rise * 0.42)
        h = a * 0.25
        o = box(-long * 0.27, -h, long * 0.27, h)
        verse(k, m, f, o, 1, seed + (s > 0), 0.0, 0.13)
        rimmed(m, f, inset(o, -0.12), 0, 0.06, 0.09, "Copper")
        f, lean = seat(w, t0 + n * 0.4, s * 0.84, 0.48 + rise * 0.4)
        inlay(m, f, [(-long * 0.24, 0.2), (-long * 0.1, -0.12), (long * 0.16, -0.12), (long * 0.26, 0.12)], 0, 0.07)
        for q in (0.2, 0.6):
            nut(m, seat(w, t0 + n * q, s * 0.9, 0.48 + rise * q)[0], 0, 0, 0, 0.14)
    spot = lambda q, h: w.at(t0 + n * q) + w.up(t0 + n * q) * (w.size(t0 + n * q)[1] + 0.36 + rise * q + h)
    solid(k, "Accent", [[spot(q, 0) + SIDE * x, spot(q, h), spot(q, 0) - SIDE * x] for q, x, h in ((0.1, 0.12, 0.26), (0.55, 0.26, 0.42), (0.9, 0.08, 0.24))])


def shin(k, m):
    husk(k, "Hardware", KNEE - SIDE * 1.95, KNEE + SIDE * 1.95, [(0, 1.75), (1, 1.75)], 12)
    with tint(PINK):
        for s in (-1, 1):
            belt_(k, "Glow", KNEE, s * 0.8, s * 1.15, 2.0)
    belt_(k, "Primary", KNEE, -0.68, 0.68, 2.3, 0.7)
    belt_(k, "Accent", KNEE, -0.2, 0.2, 2.45, 0.9)
    for i in range(18):
        a = TAU * i / 18
        nut(m, face(pol(KNEE, 2.3, a, 0.44), SIDE, V((-math.sin(a), 0, math.cos(a))), V((math.cos(a), 0, math.sin(a)))), 0, 0, 0, 0.13)
    for s in (-1, 1):
        seal(k, m, s)
    bone(k, m, sh(1.6), sh(20.8), 0.85, 0.9, 4)
    for i, (t0, t1) in enumerate(((0.015, 0.29), (0.27, 0.53), (0.51, 0.77), (0.75, 0.985))):
        page(k, m, SPINE, t0, t1, 60 + 3 * i, i < 3)
    # the bow: its light runs through all five pieces and burns in the breaks
    with tint(lambda at: blend([VOID, PLUM, MAG, PINK], min((V((at.x, 0, at.z)) - c).length for c in BOW.path) / 1.35 + 0.15 * noise.noise(V(at)))):
        solid(k, "Glow", [[BOW.at(t) + SIDE * x * BOW.size(t)[0] * 0.62 + BOW.up(t) * (z * BOW.size(t)[1] * 0.5 - BOW.size(t)[1] * 0.62) for x, z in ((1, 0), (0.5, 1), (-0.5, 1), (-1, 0), (0, -1))] for t in [i / 12 for i in range(13)]])
    for i in range(26):  # dark hoops around it, close up
        t = 0.05 + 0.9 * i / 25
        x, z = BOW.size(t)
        pipe(m, "Hardware", [BOW.at(t) + SIDE * p * x * 0.68 + BOW.up(t) * (q * z * 0.56 - z * 0.62) for p, q in ((0.95, 0.2), (0.6, -0.42), (0, -1), (-0.6, -0.42), (-0.95, 0.2))], 0.07, 4, 1)
    cuts = ((0.03, 0.17), (0.215, 0.385), (0.43, 0.6), (0.645, 0.8), (0.85, 0.955))
    jags = ((0.6, -0.5, 0.7, -0.3, 0.5, -0.6, 0.4), (-0.7, 0.5, -0.4, 0.6, -0.5, 0.6, -0.3), (0.5, -0.7, 0.4, -0.5, 0.3, 0.6, -0.5), (-0.5, 0.6, -0.6, 0.2, -0.6, 0.4, 0.6), (0.6, -0.4, 0.5, -0.3, 0.6, -0.5, -0.2))
    for i, (t0, t1) in enumerate(cuts):
        arc(k, m, BOW, t0, t1, 80 + 10 * i, jags[i])
    for i, ((_, a), (b, _)) in enumerate(zip(cuts, cuts[1:])):
        t = (a + b) / 2
        c, d, u, (x, z) = BOW.at(t), BOW.way(t), BOW.up(t), BOW.size(t)
        with tint(lambda at: blend([WHITE, WHITE, PINK, MAG], (at - c).length / 1.5)):
            solid(k, "Glow", [[c + d * e + SIDE * p * x * g + u * q * z * g for p, q in ((0, 1), (0.8, 0.2), (0.5, -0.7), (-0.5, -0.7), (-0.8, 0.2))] for e, g in ((-0.7, 0.4), (0, 0.86), (0.7, 0.4))])
    for t, q, r in ((4.6, 0.3, 0.42), (9.6, 0.52, 0.55), (15.0, 0.72, 0.42)):
        a, b = sh(t, 0.7), BOW.at(q) - BOW.up(q) * BOW.size(q)[1] * 0.9
        stay_(k, m, a, b, r)
        d = (b - a).normalized()
        clamp_(k, "Accent", a.lerp(b, 0.55), d, 0.3, r * 1.7, 8, True)
    # a plum blade on both flanks
    for s in (-1, 1):
        y = SIDE * s * 1.75
        blade(k, m, [P(x, z) + y for x, z in ((1.9, 9.2), (3.2, 7.8), (4.5, 6.0), (5.8, 3.8), (7.1, 1.3), (8.3, -1.3), (9.4, -4.0))], lambda t: 0.05 + 1.02 * math.sin(math.pi * min(1, t * 0.93 + 0.07)) ** 0.8, FRONT,
              lambda at: blend([PINK, WHITE, PINK, MAG], (10 - at.z) / 13), "Secondary", 0.34, smooth=1)
        for t in (7.4, 13.6):
            c = sh(t, -0.2)
            lathe(k, "Accent", c + SIDE * s * 0.7, c + SIDE * s * 2.25, [(0, 0.5), (0.7, 0.5), (1, 0.32)], 8)
    a, b = sh(3.4, -2.6), sh(15.4, -2.1)
    for s in (-1, 1):
        ram_(k, m, a + SIDE * s * 1.1, b + SIDE * s * 1.1, 0.5)
    for p, q in ((sh(3.4, -0.6), a), (sh(15.4, -0.6), b)):
        stay_(k, m, p, q, 0.42)
        husk(k, "Detail", q - SIDE * 1.85, q + SIDE * 1.85, [(0, 0.27), (1, 0.27)], 6, True, True)


# ---------------------------------------------------------------- the foot


def foot(k, m):
    """A spike of black glass, cracked at the top, with a plum leaf over both sides of the ankle."""
    hinge(k, m, ANKLE, 1.8, 2.35)
    down = (TIP - ANKLE).normalized()
    front = V((-down.z, 0, down.x))
    long = (TIP - ANKLE).length
    at = lambda t, x=0.0, y=0.0: ANKLE + down * t * long + front * x + SIDE * y
    rows = []
    for t, x, y in ((0.06, 1.0, 1.1), (0.22, 1.15, 1.3), (0.42, 1.2, 1.25), (0.68, 0.8, 0.8), (0.86, 0.42, 0.42), (1.0, 0.05, 0.05)):
        rows.append([at(t, x), at(t, x * 0.5, y), at(t, -x * 0.5, y), at(t, -x), at(t, -x * 0.5, -y), at(t, x * 0.5, -y)])
    solid(k, "Hardware", rows)
    # the light in its cracks
    with tint(lambda q: blend([PINK, MAG, MAG, PLUM], (-q.z - 8) / 8)):
        solid(k, "Glow", [[at(t, x * 1.12), at(t, x * 0.6, x * 1.2), at(t, -x * 0.6, x * 1.2), at(t, -x * 1.12), at(t, -x * 0.6, -x * 1.2), at(t, x * 0.6, -x * 1.2)] for t, x in ((0.14, 0.9), (0.3, 1.22), (0.5, 1.12), (0.66, 0.78))])
    for t, x in ((0.2, 1.05), (0.26, 1.18), (0.38, 1.22), (0.46, 1.18), (0.56, 1.04)):  # dark hoops over them, close up
        x *= 1.03
        r = [at(t, x * 1.12), at(t, x * 0.6, x * 1.2), at(t, -x * 0.6, x * 1.2), at(t, -x * 1.12), at(t, -x * 0.6, -x * 1.2), at(t, x * 0.6, -x * 1.2)]
        pipe(m, "Hardware", [*r, r[0]], 0.09, 4, 1)
    # the splinters around it, each one over the next
    lance = [(-2.6, -0.5), (-1.6, -1.1), (0.4, -0.95), (3.4, 0.05), (0.8, 0.8), (-1.2, 1.15), (-2.4, 0.6)]
    for i, (t, phi, x, up, o) in enumerate(((0.32, 0.0, 1.35, -0.1, lance), (0.34, math.pi, 1.3, -0.08, flipped(lance)), (0.5, 1.45, 1.2, -0.12, lance), (0.5, -1.45, 1.2, -0.12, flipped(lance)))):
        r = front * math.cos(phi) + SIDE * math.sin(phi)
        f = tilted(plane(at(t) + r * x, down, r), up)
        shard(k, m, f, o, 140 + i, "Primary", 0.3, 0.66, 2, 0.34, tip=max(range(len(o)), key=lambda j: o[j][0]), light=False)
    leaf = [(-2.7, 0.0), (-1.3, -1.0), (0.6, -1.15), (3.2, 0.0), (0.6, 1.15), (-1.3, 1.0)]
    for s in (-1, 1):
        f = tilted(plane(at(0.17) + SIDE * s * 2.5, down, SIDE * s), -0.16)
        shard(k, m, f, leaf, 150 + s, "Secondary", 0.36, 0.6, 2, 0.34, tip=3)
        lathe(k, "Accent", at(0.2) + SIDE * s * 0.9, at(0.2) + SIDE * s * 2.5, [(0, 0.6), (1, 0.5)], 8)
    for t, r in ((0.075, 1.5), (0.64, 1.15)):
        clamp_(k, "Accent", at(t), down, 0.28, r, 8, True)


def build():
    return make("ForbiddenArchSpiderLeg3", PAINTS, thigh, shin, foot, ink, WHITE, PLUM)
