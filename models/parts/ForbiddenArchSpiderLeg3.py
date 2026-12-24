"""Banned Verse: an arched spider leg out of a sealed book that breaks open, black shards of its verse that burst away from magenta light.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20).

The light runs along the thigh and over the knee, where it bursts the black seal into five thick shards around its lock. A chain
still holds the thigh. The great bow in front of the shin is broken too, and every piece carries a few large signs of the verse."""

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


# The signs of the verse: strokes and dots in a box from -0.5 to 0.5. They are our own and belong to no alphabet.
SIGNS = (
    ((((0, 0.5), (0.42, 0.0), (0, -0.5), (-0.42, 0.0), (0, 0.5)),), ((0, 0.0),)),  # an eye
    ((((-0.42, 0.48), (-0.36, -0.02), (0, -0.24), (0.36, -0.02), (0.42, 0.48)),), ((0, 0.24), (0, -0.44))),  # a bowl
    ((((-0.42, -0.48), (0.42, -0.48), (0, 0.16), (-0.42, -0.48)),), ((0, 0.4),)),  # a mountain with a star
    ((((-0.42, 0.02), (0, 0.46), (0.42, 0.02)), ((-0.42, -0.46), (0, -0.02), (0.42, -0.46))), ()),  # two waves
    ((), ((0, 0.3), (-0.3, -0.22), (0.3, -0.22))),  # three tears
)


def stroke(k, m, f, pts, w, high):
    """One thick line that turns. Its walls are only there close up."""
    shut = pts[0] == pts[-1]
    left, right = [], []
    for i, p in enumerate(pts):
        a = (p - pts[i - 1]).normalized() if i else ((p - pts[-2]).normalized() if shut else None)
        b = (pts[i + 1] - p).normalized() if i < len(pts) - 1 else ((pts[1] - p).normalized() if shut else None)
        a, b = a or b, b or a
        n = V((-a.y - b.y, a.x + b.x)).normalized()
        n = n * min(1.7, 1 / max(0.3, n.dot(V((-a.y, a.x)))))
        left.append(p + n * w)
        right.append(p - n * w)
    r, bm, fine = f.to_3x3(), k.mesh["Glow"], m.mesh["Glow"]
    for (a, b), (c, d) in zip(zip(left, left[1:]), zip(right, right[1:])):
        facing(bm, bm.faces.new([bm.verts.new(f @ V((*p, high))) for p in (a, b, d, c)]), r @ V((0, 0, 1)))
        for (p, q), o in (((a, b), a - c), ((c, d), c - a)):
            facing(fine, fine.faces.new([fine.verts.new(f @ V((*e, z))) for e, z in ((p, high), (q, high), (q, -0.05), (p, -0.05))]), r @ V((*o, 0)))


def sign(k, m, f, which, h):
    lines, dots = SIGNS[which % len(SIGNS)]
    r = h * (0.15 if lines else 0.24)
    with tint(PINK):
        for line in lines:
            stroke(k, m, f, [V(p) * h for p in line], h * 0.105, 0.13)
        for x, y in dots:
            bm = k.mesh["Glow"]
            o = [(x * h + r, y * h), (x * h, y * h + r), (x * h - r, y * h), (x * h, y * h - r)]
            facing(bm, bm.faces.new([bm.verts.new(f @ V((*p, 0.13))) for p in o]), f.to_3x3() @ V((0, 0, 1)))
            skin(m, "Glow", [[f @ V((*p, z)) for p in o] for z in (-0.05, 0.13)])


def verse(k, m, f, o, count, seed, start=-99.0, big=1.2):
    """A few large signs in a row along a plate, all of one size: the largest that fits. Another piece may cover it up to `start`."""
    lo, hi = max(start, min(p[0] for p in o)), max(p[0] for p in o)
    turned = [(y, x) for x, y in o]

    def room(x, h):
        spans = [reach(turned, x + d * h * 0.4) for d in (-1, 0, 1)]
        return max(q[0] for q in spans), min(q[1] for q in spans)

    h = big
    while h > 0.3:
        spots = [[lo + (hi - lo) * c / 20 + (i - (count - 1) / 2) * h * 1.14 for i in range(count)] for c in range(6, 15)]
        fits = [(min(room(x, h)[1] - room(x, h)[0] for x in xs), xs) for xs in spots if xs[0] - h * 0.44 > lo and xs[-1] + h * 0.44 < hi]
        if fits and max(fits)[0] > h * 1.08:
            for i, x in enumerate(max(fits)[1]):
                sign(k, m, f @ Matrix.Translation((x, sum(room(x, h)) / 2, 0)), seed + i * 2 + seed // 5, h)
            return
        h *= 0.95


def shard(k, m, f, o, seed, ch="Primary", peak=0.5, top=0.64, lines=3, base=0.4, tip=0, light=True, start=-99.0):
    """A piece of black glass in a gold edge: broad cuts up to a flat face with the verse on it, a gold claw on its point, and a
    burning belly on the side it broke from."""
    cx, cy = middle(o)
    small = [(cx + (x - cx) * top, cy + (y - cy) * top) for x, y in o]
    skin(k, "Accent", [[f @ V((*p, z)) for p in inset(o, -0.15)] for z in (0.0, 0.28)], False, True)
    cuts = ((o, 0.2), (o, base), (small, base + peak)) if peak > 0.4 else ((o, 0.22), (small, base + peak))  # small ones have no wall
    skin(k, ch, [[f @ V((*p, z)) for p in q] for q, z in cuts], False, True)
    if light:
        with tint(lambda at: blend([PINK, MAG, MAG, PLUM, VOID], (at - f @ V((cx, cy, -0.4))).length / 2.2)):
            bm, low = k.mesh["Glow"], f @ V((cx, cy, -0.5))
            for a, b in zip(o, o[1:] + o[:1]):
                facing(bm, bm.faces.new([bm.verts.new(p) for p in (f @ V((*a, 0.02)), f @ V((*b, 0.02)), low)]), f.to_3x3() @ V((0, 0, -1)))
        for x, y in o[::2]:  # black veins where it broke, close up
            a, b = V((x, y)), V((cx, cy))
            bar_ = [f @ V((*a.lerp(b, t), -0.52 * t - 0.02)) for t in (0.06, 0.3, 0.62)]
            pipe(m, "Hardware", bar_, lambda t: 0.13 - 0.1 * t, 4, 1)
    else:
        bm = k.mesh["Hardware"]
        facing(bm, bm.faces.new([bm.verts.new(f @ V((*p, 0.0))) for p in inset(o, -0.12)]), f.to_3x3() @ V((0, 0, -1)))
    g = f @ Matrix.Translation((0, 0, base + peak))
    verse(k, m, g, small, lines, seed, start)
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
    """A beam that holds a shard: hot where it leaves the light."""
    a, b = V(a), V(b)
    with tint(lambda at: blend([PINK, MAG, MAG], (at - a).length / max(1.0, (b - a).length))):
        husk(k, "Glow", a, b, [(0, r), (1, far)], 4)


def chain(k, m, pts, hot=None):
    """Heavy links, each one standing across the last. One of them burns through."""
    path = curve([V(p) for p in pts], 5)
    long = sum((b - a).length for a, b in zip(path, path[1:]))
    n = int(long / 1.2)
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
        f = plane_(c, d, SIDE * s)
        if i % 2 == 0:
            o = [(-1.08, 0), (-0.62, -0.56), (0.62, -0.56), (1.08, 0), (0.62, 0.56), (-0.62, 0.56)]
            b = inset(o, 0.27)
            rows = [[f @ V((*p, z)) for p in q] for q, z in ((o, -0.1), (inset(o, 0.08), 0.17), (b, -0.1))]
            bm = k.mesh["Accent" if i % 4 == 0 else "Copper"]
            made = [[bm.verts.new(p) for p in r] for r in rows]
            for j, r in enumerate(made):
                up = made[(j + 1) % 3]
                for x in range(6):
                    bm.faces.new((r[x], r[(x + 1) % 6], up[(x + 1) % 6], up[x]))
        elif i == hot:
            with tint(lambda at: blend([MAG, PINK], 0.5 + d.dot(at - c))):
                slab_(k, "Glow", f, box(-0.8, -0.17, 0.8, 0.17), -0.34, 0.34)
        else:
            slab_(k, "Detail", f, box(-0.8, -0.14, 0.8, 0.14), -0.32, 0.32)


# ---------------------------------------------------------------- the thigh

# The light: along the bone, up over the knee, and out in a point.
CORE = Way([th(2.8, 1.75), th(8.6, 1.95), th(14.2, 2.2), th(18.6, 3.1), th(21.8, 3.3), th(24.6, 2.9)], [(1.1, 0.85), (1.2, 0.95), (1.15, 0.9), (0.95, 0.75), (0.75, 0.6), (0.04, 0.04)], CROWN)


def layers(k, w, shape, steps, fade, start=0.0, end=1.0):
    """A stream of light along a path. `shape` has (across, up, color) for one half of its cut, from its top to its floor. The color
    goes toward black by what `fade` says for each point."""
    shape = [*shape, *((-x, z, c) for x, z, c in shape[-2:0:-1])]
    rows, known = [], {}
    for i in range(steps + 1):
        t = start + (end - start) * i / steps
        c, u, (a, b), g = w.at(t), w.up(t), w.size(t), 1.0 + (0.05 if i % 2 else -0.03)
        rows.append([c + SIDE * x * a * g + u * z * b * g for x, z, _ in shape])
        for p, (_, _, color) in zip(rows[-1], shape):
            known[tuple(round(q, 2) for q in p)] = color
    with tint(lambda at: blend([known.get(tuple(round(q, 2) for q in at), MAG), VOID], 0.9 * min(1.0, max(0.0, fade(at))))):
        solid(k, "Glow", rows)


def far_off(at):
    """The light of the thigh is brightest toward the knee and dies toward the hip."""
    return ((V((at.x, 0, at.z)) - th(17.0, 2.6)).length - 5.5) / 13 + 0.15 * noise.noise(V(at) * 0.9)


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
    # the light itself, in layers: a thin white line down both flanks, magenta around it, and dark plum at its top and its floor
    layers(k, CORE, ((0, 0.98, VOID), (0.62, 0.84, VOID), (0.92, 0.46, PLUM), (1.06, 0.14, MAG), (1.06, -0.14, MAG), (0.94, -0.5, PLUM), (0, -1.05, VOID)), 6, far_off)
    with tint(lambda at: blend([WHITE, WHITE, PINK], 0.8 * far_off(at))):
        for s in (-1, 1):
            pipe(k, "Glow", [CORE.at(i / 9) + SIDE * s * (CORE.size(i / 9)[0] * 1.06 + 0.02) for i in (0, 2, 4, 6, 7, 8)], 0.14, 3, 1)
    with tint(lambda at: blend([PINK, MAG], far_off(at))):  # its glow on both sides, close up
        for s in (-1, 1):
            for z in (-0.24, 0.24):
                pipe(m, "Glow", [CORE.at(i / 9) + SIDE * s * CORE.size(i / 9)[0] * 1.03 + CORE.up(i / 9) * z * CORE.size(i / 9)[1] for i in range(9)], 0.09, 4, 1)
    dice = random.Random(5)
    for i in range(64):  # small crystals grow out of it, and dark hoops cut it into cells, close up
        t, s = 0.04 + 0.84 * (i // 2) / 32, 1 if i % 2 else -1
        r = around(CORE, t, s * dice.uniform(0.9, 2.1))
        a = CORE.at(t) + r * CORE.size(t)[0] * 0.75
        with tint(dice.choice((PLUM, MAG, MAG, PINK))):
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
        f = tilted(plane_(c + u * (CORE.size(t)[1] + lift), d, u), up, turn_, 0.1 * (-1) ** i)
        shard(k, m, f, o, 20 + i, "Secondary" if i in (1, 3) else "Primary", lines=3, tip=max(range(len(o)), key=lambda j: o[j][0]))
        beam(k, CORE.at(t) + u * 0.4, f @ V((0, 0, -0.2)), 0.44, 0.3)
        for e in (-1, 1):  # thin ones beside it, close up
            beam(m, CORE.at(t + e * 0.02) + u * 0.4, f @ V((e * 1.1, 0.7 * e, -0.2)), 0.2, 0.08)
    for i, (t, o, phi) in enumerate(((0.17, SIDEWAYS, 1.2), (0.38, SLIM, 1.25), (0.575, SIDEWAYS, 1.2), (0.78, SLIM, 1.2))):
        for s in (-1, 1):
            r = around(CORE, t, s * phi)
            f = tilted(plane_(CORE.at(t) + r * (CORE.size(t)[0] + 0.85), CORE.way(t), r), 0.34, 0.12 * s)
            q = o if s > 0 else flipped(o)
            shard(k, m, f, q, 40 + 2 * i + (s > 0), "Primary" if i in (1, 3) else "Secondary", 0.36, lines=3, base=0.34, tip=max(range(len(q)), key=lambda j: q[j][0]))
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


def core(at):
    """Almost white in the middle, then magenta, and dark plum where the light ends."""
    r = V((at.x - KNEE.x, 0, at.z - KNEE.z)).length
    return blend([WHITE, WHITE, WHITE, WHITE, PINK, MAG, MAG, PLUM, PLUM, VOID, VOID], r / 3.2)


# The star with eight points, broken into five shards: its first and last valley, how far each one has flown out, how far it stands
# up from the light, and how it is tilted.
BROKEN = ((0, 4, 0.62, 0.45, 0.16), (4, 6, 0.95, 0.75, 0.3), (6, 10, 0.55, 0.3, 0.1), (10, 12, 0.85, 0.65, 0.26), (12, 16, 0.6, 0.5, 0.2))


def seal(k, m, s):
    """The seal on one flank of the knee: a black star that the light behind it has burst into thick shards, and its lock."""
    c = KNEE
    husk(k, "Hardware", c + SIDE * s * 1.85, c + SIDE * s * 2.45, [(0, 2.1), (0.5, 3.0), (1, 3.12)], 12)
    for i in range(16):  # ribs on its back
        a = TAU * i / 16
        pipe(m, "Detail", [pol(c, 2.0, a, s * 1.88), pol(c, 2.85, a, s * 2.1)], 0.09, 6, 1)
    # the light: a dome that is white in its middle and dark at its edge
    dome = ((3.2, 2.35), (2.6, 2.72), (2.1, 2.94), (1.35, 3.14), (0.95, 3.2))
    with tint(core):
        solid(k, "Glow", [[pol(c, r, TAU * i / 12, s * y) for i in range(12)] for r, y in dome])
        for i in range(36):  # threads that flare out of it, close up
            a, long = TAU * i / 36 + 0.05, 2.3 + 0.7 * ((i * 7) % 5) / 5
            horn(m, "Glow", [pol(c, 1.4, a, s * 3.16), pol(c, 2.0, a + 0.04, s * 3.1), pol(c, long, a + 0.1, s * 3.0)], (0.1, 0.07, 0.01), 4, 1)
    f = flank(c + SIDE * s * 3.0, s)
    for i, (v0, v1, out, up, lean) in enumerate(BROKEN):
        mid = TAU * ((v0 + v1) / 2 + 0.5) / 16
        spot = lambda j, r, d=0.0: V((math.cos(TAU * (j + 0.5) / 16 + d), math.sin(TAU * (j + 0.5) / 16 + d))) * r
        o = [spot(j, 3.95 if j % 2 else 2.6) for j in range(v0, v1 + 1)]
        o += [spot(v1, 2.15, 0.1 if i % 2 else -0.1), spot(v1, 1.45)]
        o += [spot(v0, 1.45), spot(v0, 2.15, -0.1 if i % 2 else 0.1)]
        way = V((math.cos(mid), math.sin(mid)))
        root = way * 2.2
        # each shard turns around its own middle: the edge that points to the light stands up
        g = f @ Matrix.Translation((*(way * out + root), up)) @ Matrix.Rotation(lean, 4, V((-way.y, way.x, 0))) @ Matrix.Translation((*-root, 0))
        o = [tuple(p) for p in o]
        with tint(lambda at: blend([PINK, MAG, PLUM, VOID, VOID], ((at - f.translation).length - 1.6) / 3.0)):
            bm, low = k.mesh["Glow"], g @ V((*root, -0.4))
            for a, b in zip(o, o[1:] + o[:1]):
                facing(bm, bm.faces.new([bm.verts.new(p) for p in (g @ V((*a, 0.02)), g @ V((*b, 0.02)), low)]), g.to_3x3() @ V((0, 0, -1)))
        skin(k, "Accent", [[g @ V((*p, z)) for p in inset(o, -0.13)] for z in (0.0, 0.34)], False, True)
        skin(k, "Primary", [[g @ V((*p, z)) for p in q] for q, z in ((o, 0.2), (o, 0.56), (inset(o, 0.2), 0.8))], False, True)
        rimmed(m, g, inset(o, 0.27), 0.78, 0.05, 0.07, "Copper")
        for j in range(v0, v1 + 1):  # a sign under each point and a stud on it
            p = spot(j, 1.0)
            if j % 2:
                sign(k, m, g @ Matrix.Translation((*(p * 2.28), 0.8)) @ Matrix.Rotation(math.atan2(p.y, p.x) - math.pi / 2, 4, "Z"), j // 2 + (0 if s > 0 else 3), 0.86)
                nut(m, g, p.x * 3.02, p.y * 3.02, 0.78, 0.12)
        beam(k, f @ V((*(way * 1.9), -0.2)), g @ V((*(way * 2.1), 0.0)), 0.4, 0.3)  # what holds it: a beam from the light
    # the lock in the middle, on a stem in front of the light
    p = f.translation
    husk(k, "Hardware", p + SIDE * s * 0.1, p + SIDE * s * 0.8, [(0, 0.55), (1, 0.55)], 5)
    husk(k, "Accent", p + SIDE * s * 0.6, p + SIDE * s * 1.3, [(0, 0.8), (0.2, 1.0), (0.75, 1.0), (1, 0.84)], 10, True, True)
    husk(k, "Hardware", p + SIDE * s * 1.1, p + SIDE * s * 1.42, [(0, 0.76), (1, 0.7)], 8, False, True)
    g = f @ Matrix.Translation((0, 0, 1.42))
    with tint(lambda at: blend([WHITE, PINK], (at - g.translation).length / 0.7)):
        slab_(k, "Glow", g, [(x * 0.84, y * 0.84) for x, y in ((-0.3, -0.62), (0.3, -0.62), (0.13, -0.02), (0.3, 0.2), (0.17, 0.48), (-0.17, 0.48), (-0.3, 0.2), (-0.13, -0.02))], -0.05, 0.12)
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        nut(m, f, math.cos(a) * 0.86, math.sin(a) * 0.86, 1.22, 0.08, "Detail")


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
            f = plane_(c, w.way(mid) * (1 if s > 0 else -1), out)
            h = e.length / 2
            if j and seed == 120:  # the last piece is too thin for a window
                continue
            if j == 0:
                o = box(-long * x, -h * 0.76, long * x, h * 0.76)
                for ch, e, z in (("Accent", -0.14, 0.1), ("Hardware", 0.0, 0.24)):  # a black tablet on a gold one
                    skin(k, ch, [[f @ V((*p, q)) for p in inset(o, e)] for q in (-0.08, z)], False, True)
                verse(k, m, f @ Matrix.Translation((0, 0, 0.24)), o, 3, seed // 10 + 4 * (s > 0))
            else:
                pane(k, m, f, [(-long * 0.24, -h * 0.4), (long * 0.24, -h * 0.4), (long * 0.17, h * 0.45), (-long * 0.17, h * 0.45)], 0, stars=0, seed=seed + 5 + (s > 0), frame_=False)
                rimmed(m, f, [(-long * 0.26, -h * 0.5), (long * 0.26, -h * 0.5), (long * 0.18, h * 0.55), (-long * 0.18, h * 0.55)], 0, 0.1, 0.18)
                for y in (-0.38, 0.38):
                    nut(m, f, long * y, 0, 0, 0.14)


def page(k, m, w, t0, t1, seed, lit):
    """One scale over the bone of the shin, a page with two signs of the verse on both sides of the gold clasp down its fold."""
    n, rise = t1 - t0, 0.35
    scale_(k, m, w, arrow(t0, t1, 1.0, 0.2), "Primary", 0.5, bow_fire if lit else None, rise)
    long = (w.at(t1) - w.at(t0)).length
    a = w.size(t0 + n * 0.45)[0]
    for s in (-1, 1):
        f, lean = seat(w, t0 + n * 0.42, s * 0.34, 0.5 + rise * 0.42)
        h = a * 0.3
        o = box(-long * 0.24, -h, long * 0.24, h)
        verse(k, m, f, o, 2, seed // 3 + 2 * (s > 0))
        rimmed(m, f, inset(o, -0.12), 0, 0.06, 0.09, "Copper")
        f, lean = seat(w, t0 + n * 0.4, s * 0.84, 0.48 + rise * 0.4)
        inlay(m, f, [(-long * 0.24, 0.2), (-long * 0.1, -0.12), (long * 0.16, -0.12), (long * 0.26, 0.12)], 0, 0.07)
        for q in (0.2, 0.6):
            nut(m, seat(w, t0 + n * q, s * 0.9, 0.48 + rise * q)[0], 0, 0, 0, 0.14)
    spot = lambda q, h: w.at(t0 + n * q) + w.up(t0 + n * q) * (w.size(t0 + n * q)[1] + 0.36 + rise * q + h)
    solid(k, "Accent", [[spot(q, 0) + SIDE * x, spot(q, h), spot(q, 0) - SIDE * x] for q, x, h in ((0.1, 0.12, 0.26), (0.55, 0.26, 0.42), (0.9, 0.08, 0.24))])


def knife(k, m, path):
    """A plum blade beside the bone, with gold along its edge, gold clasps around it, and one thin line of light on both faces."""
    n, thick = len(path) - 1, 0.36
    wide = lambda t: 0.05 + 0.95 * math.sin(math.pi * min(1, t * 0.93 + 0.07)) ** 0.8

    def cut(x, g=1.0):
        i = min(int(x), n - 1)
        c, d = path[i].lerp(path[i + 1], x - i), (path[min(i + 2, n)] - path[max(i - 1, 0)]).normalized()
        o, w = d.cross(SIDE).normalized(), wide(x / n)
        o = o if o.dot(FRONT) > 0 else -o
        y = SIDE * thick * min(1, w * 1.6) * g
        return [c + o * w * 0.6 * g, c - o * w * 0.25 + y, c - o * w * 1.15 * g, c - o * w * 0.25 - y]

    rows = [cut(i) for i in range(n + 1)]
    solid(k, "Secondary", rows)
    pipe(k, "Accent", [r[0] for r in rows], 0.16, 3, 1)
    pipe(m, "Accent", [r[2] for r in rows], 0.09, 6, 1)
    with tint(lambda at: blend([MAG, PINK, MAG, PLUM], (10 - at.z) / 14)):
        for j, y in ((1, 0.06), (3, -0.06)):
            line = [r[j] + SIDE * y for r in rows[:-1]]
            bm = k.mesh["Glow"]
            for a, b in zip(line, line[1:]):
                facing(bm, bm.faces.new([bm.verts.new(p) for p in (a + FRONT * 0.11, b + FRONT * 0.11, b - FRONT * 0.11, a - FRONT * 0.11)]), SIDE * y)
            pipe(m, "Glow", line, 0.08, 4, 1)
    for x in (0.9, 2.1, 3.9, 5.0):
        solid(k, "Accent", [cut(x - 0.09, 1.2), cut(x + 0.09, 1.2)])
        for j in (1, 3):
            p, q = cut(x, 1.2)[j], cut(x, 1.2)[2]
            rivet_(m, p.lerp(q, 0.4), SIDE * (1 if j == 1 else -1), 0.12)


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
    glow = Way([BOW.at(t / 8) - BOW.up(t / 8) * BOW.size(t / 8)[1] * 0.62 for t in range(9)], [BOW.size(t / 8) for t in range(9)], BOW.out)
    layers(k, glow, ((0, 0.5, VOID), (0.66, 0.14, VOID), (0.62, -0.18, PLUM), (0.4, -0.4, MAG), (0, -0.56, MAG)), 6, lambda at: 0.1 + 0.3 * noise.noise(V(at) * 0.8))
    with tint(lambda at: blend([WHITE, PINK, MAG], (V((at.x, 0, at.z)) - KNEE).length / 22)):  # its bright vein, close up
        pipe(m, "Glow", [glow.at(t / 9) - glow.up(t / 9) * glow.size(t / 9)[1] * 0.57 for t in range(10)], 0.09, 4, 1)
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
        with tint(lambda at: blend([PINK, MAG, MAG, PLUM], abs((at - c).dot(d)) / 0.75)):
            solid(k, "Glow", [[c + d * e + SIDE * p * x * g + u * q * z * g for p, q in ((0, 1), (0.8, 0.2), (0.5, -0.7), (-0.5, -0.7), (-0.8, 0.2))] for e, g in ((-0.7, 0.4), (0, 0.86), (0.7, 0.4))])
    for t, q, r in ((4.6, 0.3, 0.42), (9.6, 0.52, 0.55), (15.0, 0.72, 0.42)):
        a, b = sh(t, 0.7), BOW.at(q) - BOW.up(q) * BOW.size(q)[1] * 0.9
        stay_(k, m, a, b, r)
        d = (b - a).normalized()
        clamp_(k, "Accent", a.lerp(b, 0.55), d, 0.3, r * 1.7, 8, True)
    for s in (-1, 1):
        knife(k, m, [P(x, z, 1.75 * s) for x, z in ((1.9, 9.2), (3.2, 7.8), (4.5, 6.0), (5.8, 3.8), (7.1, 1.3), (8.3, -1.3), (9.4, -4.0))])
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
    with tint(lambda q: blend([PINK, MAG, PLUM, VOID], (-q.z - 8) / 7)):
        solid(k, "Glow", [[at(t, x * 1.12), at(t, x * 0.6, x * 1.2), at(t, -x * 0.6, x * 1.2), at(t, -x * 1.12), at(t, -x * 0.6, -x * 1.2), at(t, x * 0.6, -x * 1.2)] for t, x in ((0.14, 0.9), (0.3, 1.22), (0.5, 1.12), (0.66, 0.78))])
    for t, x in ((0.2, 1.05), (0.26, 1.18), (0.38, 1.22), (0.46, 1.18), (0.56, 1.04)):  # dark hoops over them, close up
        x *= 1.03
        r = [at(t, x * 1.12), at(t, x * 0.6, x * 1.2), at(t, -x * 0.6, x * 1.2), at(t, -x * 1.12), at(t, -x * 0.6, -x * 1.2), at(t, x * 0.6, -x * 1.2)]
        pipe(m, "Hardware", [*r, r[0]], 0.09, 4, 1)
    # the splinters around it, each one over the next
    lance = [(-2.6, -0.5), (-1.6, -1.1), (0.4, -0.95), (3.4, 0.05), (0.8, 0.8), (-1.2, 1.15), (-2.4, 0.6)]
    for i, (t, phi, x, up, o) in enumerate(((0.32, 0.0, 1.35, -0.1, lance), (0.34, math.pi, 1.3, -0.08, flipped(lance)), (0.5, 1.45, 1.2, -0.12, lance), (0.5, -1.45, 1.2, -0.12, flipped(lance)))):
        r = front * math.cos(phi) + SIDE * math.sin(phi)
        f = tilted(plane_(at(t) + r * x, down, r), up)
        shard(k, m, f, o, 140 + i, "Primary", 0.3, 0.66, 3, 0.34, tip=max(range(len(o)), key=lambda j: o[j][0]), light=False, start=-0.75 if i > 1 else -99.0)
    leaf = [(-2.7, 0.0), (-1.3, -1.0), (0.6, -1.15), (3.2, 0.0), (0.6, 1.15), (-1.3, 1.0)]
    for s in (-1, 1):
        f = tilted(plane_(at(0.17) + SIDE * s * 2.5, down, SIDE * s), -0.16)
        shard(k, m, f, leaf, 150 + s, "Secondary", 0.36, 0.66, 3, 0.34, tip=3)
        lathe(k, "Accent", at(0.2) + SIDE * s * 0.9, at(0.2) + SIDE * s * 2.5, [(0, 0.6), (1, 0.5)], 8)
    for t, r in ((0.075, 1.5), (0.64, 1.15)):
        clamp_(k, "Accent", at(t), down, 0.28, r, 8, True)


def build():
    return make("ForbiddenArchSpiderLeg3", PAINTS, thigh, shin, foot, ink, WHITE, PLUM)
