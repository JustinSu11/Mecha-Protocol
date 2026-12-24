"""Tectonic Leg: a four-legged mech's leg of broken black basalt, stapled with bronze, with lava in every seam and rocks
circling it.

References from the sheet: the scorpion (photo by Paisley Scotland, CC BY), the walkers of Generation Zero
(https://store.steampowered.com/app/704270) and the hexagonal basalt columns of the tectonic idea.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PAINTS = dict(
    Primary="#2d2a32",  # black basalt
    Secondary="#857266",  # warm stone
    Accent="#d35a1e",
    Gold="#dfa446",  # bronze
    Hardware="#131316",
    Detail="#868c96",
    Glow="#ff520e",
)
GLOW = "#ff520e"
PLAIN = 10500


def meshes():
    out = {}
    for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
        for channel, holds in (
            ("Primary", ("Primary",)), ("Secondary", ("Secondary", "Ivory")), ("Accent", ("Accent", "Gold", "Red")),
            ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
        ):
            out[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    return out


MESHES = meshes()

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE, TIP = V((-20, 0, 0)), V((-2.1, 0, 7.9)), V((13.1, 0, -13.2)), V((14.9, 0, -21.5))
WAY = (KNEE - HIP).normalized()
RISE = V((-WAY.z, 0, WAY.x))
SHIN = (ANKLE - KNEE).normalized()
IN = V((SHIN.z, 0, -SHIN.x))  # the inside of the bend
OUT = V((1, 0, 0.6)).normalized()
BLADE = [(-8.2, 0, 18.0), (-1.1, 0, 12.9), (5.6, 0, 2.9), (12.0, 0, -10.0)]


# ------------------------------------------------------------ small pieces, shared by the three Cataclysm legs


def line(points, steps=10):
    """A smooth path: at(t) returns the point and the way ahead there."""
    path = curve([V(q) for q in points], steps)

    def at(t):
        x = min(max(t, 0), 1) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        return path[i].lerp(path[i + 1], x - i), (path[i + 1] - path[i]).normalized()

    return at


def normal(d, out=OUT):
    """The way out of a path that runs along d, in the leg's side plane."""
    n = d.cross(Yv).normalized()
    return n if n.dot(out) > 0 else -n


def rect(w, h, c=0.0):
    return box(-w / 2, -h / 2, w / 2, h / 2, c)


def tile(q, ch, f, outline, depth):
    """A closed slab without chamfers, for the far model."""
    q.loft(ch, f, [[(x, y, z) for x, y in outline] for z in (0.0, depth)])


def drumlet(q, ch, a, b, r, sides=8, c=0.18):
    """A closed round block with chamfered ends."""
    a, b = V(a), V(b)
    k = min(c / (b - a).length, 0.3)
    spun(q, ch, a, b, [(0, r - c * 0.7), (k, r), (1 - k, r), (1, r - c * 0.7)], sides)


def rod(q, a, b, r, ch="Detail", collar="Gold", every=2.9):
    """A rod with a collar at both ends and every few studs."""
    a, b = V(a), V(b)
    d = b - a
    long = d.length
    d.normalize()
    spun(q, ch, a, b, [(0, r), (1, r)], 5)
    n = max(1, int(long / every) - 1)
    for i in range(n + 1):
        c = a + d * (0.35 + (long - 0.7) * i / n)
        spun(q, collar if 0 < i < n else "Hardware", c - d * 0.35, c + d * 0.35, [(0, r * 1.55), (1, r * 1.55)], 5)


def ram(p, a, b, r):
    a, b = V(a), V(b)
    d = b - a
    q = p.far
    spun(q, "Hardware", a, a + d * 0.58, [(0, r * 0.8), (0.06, r), (0.94, r), (1, r * 0.8)], 6)
    spun(q, "Detail", a + d * 0.54, b, [(0, r * 0.6), (1, r * 0.6)], 6)
    for t, k in ((0.12, 1.35), (0.55, 1.35)):
        c, w = a + d * t, d.normalized()
        spun(q, "Gold", c - w * 0.3, c + w * 0.3, [(0, r * k), (1, r * k)], 6)


def pin(p, c, half, r):
    """A cross pin with bronze caps."""
    c = V(c)
    drumlet(p.far, "Hardware", c - Yv * half, c + Yv * half, r, 6)
    for s in (-1, 1):
        e = c + Yv * s * half
        spun(p.far, "Gold", e - Yv * s * 0.1, e + Yv * s * 0.45, [(0, r * 0.7), (1, r * 0.45)], 6)
        p.trim.bolt(face(e + Yv * s * 0.4, X, Z, Yv * s), 0, 0, 0, r * 0.28, "Detail")


def hose(p, pts, r, every=3.4):
    """A braided hose with bronze clamps."""
    braid(p.trim, pts, r, "Gold", "Hardware")
    a, b = V(pts[0]), V(pts[-1])  # the far tube ends inside the fittings, or their faces flicker
    short = [a + (V(pts[1]) - a).normalized() * 0.15, *pts[1:-1], b + (V(pts[-2]) - b).normalized() * 0.15]
    pipe(p.far, "Hardware", short, r * 0.96, 4, 2)
    path = curve([V(q) for q in pts], 8)
    gone = every * 0.3
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.2:
            gone = 0
            d = (b - a).normalized()
            spun(p.far, "Gold", b - d * 0.35, b + d * 0.35, [(0, r * 1.55), (1, r * 1.55)], 5)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        d = (f - e).normalized()
        spun(p.far, "Detail", e - d * 0.1, e + d * 0.9, [(0, r * 1.7), (1, r * 1.7)], 5)


def drum(p, at, r, half, rim="Gold", eye="Glow"):
    """A joint along y: a ribbed black barrel, a bolted flange with spokes and a burning eye."""
    at = V(at)
    q = p.far
    low = [(0, r * 0.72), (0.06, r), (0.2, r), (0.38, r * 0.8), (0.4, r * 0.95), (0.6, r * 0.95), (0.62, r * 0.8),
           (0.8, r), (0.94, r), (1, r * 0.72)]
    spun(q, "Hardware", at - Yv * half, at + Yv * half, low, 10)
    for i in range(5):  # clamp blocks around the middle, so the barrel is never bare
        a = TAU * (i + 0.5) / 5
        out = V((math.cos(a), 0, math.sin(a)))
        tile(q, "Detail", face(at + out * r * 0.9, out.cross(Yv), Yv, out), rect(r * 0.42, half * 0.6, 0.15), r * 0.14)
    for s in (-1, 1):
        e = at + Yv * s * half
        spun(q, rim, e - Yv * s * 0.2, e + Yv * s * 0.3, [(0, r * 0.84), (1, r * 0.76)], 10)
        spun(q, "Hardware", e + Yv * s * 0.2, e + Yv * s * 0.5, [(0, r * 0.6), (1, r * 0.55)], 10)
        for i in range(5):
            a = TAU * i / 5
            out = V((math.cos(a), 0, math.sin(a)))
            c = e + out * r * 0.68 + Yv * s * 0.2
            spun(p.trim, "Detail", c, c + Yv * s * 0.4, [(0, r * 0.11), (1, r * 0.09)], 5)
        spun(q, "Accent", e + Yv * s * 0.4, e + Yv * s * 0.75, [(0, r * 0.4), (1, r * 0.34)], 8)
        spun(q, eye, e + Yv * s * 0.65, e + Yv * s * 0.95, [(0, r * 0.22), (1, r * 0.1)], 6)
        boltring(p.trim, e + Yv * s * 0.52, Xv, Zv * -s, r * 0.5, 8, r * 0.055, 0.2, "Detail")


def mount(p):
    """The black bearing on the mech and the hip joint."""
    q = p.far
    spun(q, "Hardware", HIP, HIP + Xv * 3.6, [(0.13, 1.0), (0.13, 3.0), (0, 3.3), (0, 4.2), (0.25, 4.55), (0.4, 4.55), (0.5, 3.45), (1, 3.15)], 14)
    spun(q, "Hardware", HIP + Xv * 0.05, HIP + Xv * 0.55, [(0, 1.15), (0.5, 1.35), (1, 1.35)], 8)
    spun(q, "Gold", HIP + Xv * 1.5, HIP + Xv * 2.2, [(0, 3.85), (0.5, 4.05), (1, 3.65)], 14)
    boltring(p.trim, HIP + Xv * 0.45, Yv, -Zv, 2.3, 8, 0.32)
    boltring(p.trim, HIP + Xv * 2.15, Yv, Zv, 3.75, 12, 0.28)
    drum(p, HIP + Xv * 3.5, 2.8, 3.6)


def under_thigh(p, glow="Glow"):
    """The bone, the two rams under it with their brackets, and two feed hoses."""
    a, b = HIP + WAY * 2.4, KNEE - WAY * 2.0
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.1, -1.3, 1.1, 1.3, 0.4)] for z in (0, (b - a).length)])
    low, high = HIP + V((3.6, 0, -3.5)), KNEE + V((-2.4, 0, -3.7))
    for s in (-1, 1):
        ram(p, low + Yv * s * 1.4, high + Yv * s * 1.4, 0.85)
        hose(p, [HIP + V((2.8, s * 2.6, -1.8)), HIP + V((7.0, s * 3.2, -1.0)), HIP + V((11.5, s * 2.9, 1.6)), KNEE + V((-3.0, s * 2.4, -1.4))], 0.38)
    pin(p, low, 2.4, 0.95)
    pin(p, high, 2.4, 0.95)
    rod(p.far, HIP + V((3.4, 0, -1.2)), low, 0.7, "Hardware")
    rod(p.far, high, KNEE - WAY * 2.0, 0.7, "Hardware")
    for t in (0.33, 0.66):
        c = low.lerp(high, t)
        rod(p.far, c - Yv * 1.7, c + Yv * 1.7, 0.35)
        rod(p.far, c, c + RISE * 2.9, 0.45, "Hardware")
        spun(p.far, glow, c - WAY * 0.5 - RISE * 0.55, c + WAY * 0.5 - RISE * 0.55, [(0, 0.35), (1, 0.35)], 6)


def spar(p, a, b):
    """The machinery along the inside of the bend: ribs with bronze caps, burning slits and grilles, a cable on each flank."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    q = p.far
    q.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.2, -1.3, 1.2, 1.3, 0.4)] for z in (0, (b - a).length)])
    n = int((b - a).length / 3.3)
    step = (b - a).length / n

    def block(ch, c, long, wide, high):
        rings = []
        for t in (-long, long):
            o = c + d * t
            rings.append([tuple(o + Yv * wide * u + IN * high * v) for u, v in ((-1, -0.7), (-1, 0.6), (-0.5, 1), (0.5, 1), (1, 0.6), (1, -0.7))])
        q.loft(ch, FLAT, rings)

    for i in range(n):
        c = a + d * step * (i + 0.5)
        block("Detail" if i % 2 else "Secondary", c, 0.55, 1.75, 1.7)
        tile(q, "Gold", face(c + IN * 1.6, d, d.cross(IN), IN), rect(0.8, 1.7), 0.42)
        if i < n - 1:
            f = face(c + d * step * 0.5 + IN * 1.28, d, d.cross(IN), IN)
            tile(q, "Hardware", f, rect(step - 1.2, 2.0), 0.25)
            tile(q, "Glow", f @ Matrix.Translation((0, 0, 0.2)), rect((step - 1.2) * 0.75, 0.75), 0.22)
    for s in (-1, 1):
        side = Yv * s * 1.95
        pipe(q, "Accent", [a + d * 0.3 + side * 0.8, a + d * step * 0.5 + side, b - d * step * 0.5 + side, b - d * 0.3 + side * 0.8], 0.32, 4, 1)
        for i in range(0, n, 2):
            c = a + d * step * (i + 0.5) + side
            spun(q, "Gold", c - d * 0.3, c + d * 0.3, [(0, 0.5), (1, 0.5)], 4)


def under_shin(p):
    """The knee, the spar, the two rams on the inside of the bend and their hoses."""
    drum(p, KNEE, 3.6, 4.2)
    a, b = KNEE + SHIN * 1.5, ANKLE - SHIN * 2.4
    spar(p, a, b)
    ram_a, ram_b = KNEE + V((-0.5, 0, -4.0)), KNEE.lerp(ANKLE, 0.66) + V((-2.8, 0, -1.7))
    for s in (-1, 1):
        ram(p, ram_a + Yv * s * 1.5, ram_b + Yv * s * 1.5, 0.8)
        hose(p, [KNEE + V((-2.0, s * 3.0, 0.6)), KNEE + V((-0.6, s * 3.4, -5.5)), KNEE.lerp(ANKLE, 0.45) + V((-2.6, s * 2.8, -1.6)),
                 KNEE.lerp(ANKLE, 0.8) + V((-1.0, s * 1.8, -0.4))], 0.36)
    pin(p, ram_a, 2.5, 0.95)
    pin(p, ram_b, 2.5, 0.95)
    rod(p.far, KNEE, ram_a, 0.8, "Hardware")
    rod(p.far, ram_b, KNEE.lerp(ANKLE, 0.7), 0.8, "Hardware")


def studs(b, channels=("Primary", "Secondary", "Accent", "Detail", "Glow")):
    """One tiny stud of each color inside every joint. A mesh with nothing but kept and close-up faces would keep the close-up
    ones, torn to shards, in the far model."""
    for node, at in (("thigh", HIP + Xv * 3.5), ("shin", KNEE), ("foot", ANKLE)):
        q = b.node(node, soft=0)
        for i, ch in enumerate(channels):
            drumlet(q, ch, at + V((i * 0.2 - 0.4, -0.2, 0)), at + V((i * 0.2 - 0.4, 0.2, 0)), 0.09, 4, 0.02)


def build_leg(name, paints, thigh, shin, foot):
    b = Remake(name, (40, 18, 43), paints, MESHES)
    b.shine = dict(Primary=(0.5, 0.45), Secondary=(0.45, 0.5), Accent=(0.5, 0.35), Gold=(0.85, 0.3), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    studs(b)
    for node, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        p = b.node(node, soft=0)  # the big shapes
        p.far = b.node(f"keep{node}", soft=0)  # rings, tubes and trim that the far model keeps as they are
        p.trim = b.node(f"trim{node}", ornament=True)  # only close up
        make(p)
    return b


def cuff(p, ch="Gold", c=(11.5, 0, -8.8), r=3.4, glow="Glow"):
    """The collar above the ankle, with a burning band and lugs."""
    c = V(c)
    down = V((0.36, 0, -1)).normalized()
    q = p.far
    spun(q, "Hardware", c, c + down * 2.4, [(0, r * 0.84), (0.1, r), (0.9, r), (1, r * 0.84)], 12)
    for t in (0.14, 0.86):
        spun(q, ch, c + down * (2.4 * t - 0.3), c + down * (2.4 * t + 0.3), [(0, r * 1.07), (1, r * 1.07)], 12)
    spun(q, glow, c + down * 0.95, c + down * 1.45, [(0, r * 1.03), (1, r * 1.03)], 12)
    u = down.orthogonal().normalized()
    w = down.cross(u)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        out = u * math.cos(a) + w * math.sin(a)
        f = face(c + down * 1.2 + out * r * 0.98, out.cross(down), -down, out)
        tile(q, "Detail", f, rect(1.1, 2.3, 0.3), 0.5)
        p.trim.bolt(f, 0, 0.6, 0.5, 0.25, "Gold")
        p.trim.bolt(f, 0, -0.6, 0.5, 0.25, "Gold")


def point(p, main="Primary", side_ch="Secondary", edge="Gold", wide_=1.0):
    """The ankle joint and one sharp point: four blades around a burning core."""
    drum(p, ANKLE, 2.2, 3.0)
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    out = out if out.x > 0 else -out

    def on(t):
        return ANKLE.lerp(TIP, t)

    pipe(p.far, "Hardware", [ANKLE, on(0.36), on(0.66), on(0.97)], lambda t: [1.9, 1.85, 1.2, 0.12][round(t * 3)], 8, 1)
    spun(p.far, "Glow", on(0.22), on(0.34), [(0, 2.05), (1, 1.9)], 10)
    spun(p.far, edge, on(0.33), on(0.42), [(0, 2.1), (0.4, 2.4), (1, 1.95)], 10)
    for way, ch in ((out, main), (-out, main), (Yv, side_ch), (-Yv, side_ch)):
        side = d.cross(way).normalized()
        rings = []
        for t, off, w, th in ((0.14, 1.75, 0.8, 0.5), (0.38, 2.4, 1.05, 0.65), (0.66, 1.5, 0.72, 0.45), (1.0, 0.06, 0.06, 0.06)):
            c = on(t) + way * off
            rings.append([tuple(c + side * wide_ * w * u + way * th * v) for u, v in ((-1, 0), (-0.45, 0.75), (0.45, 0.75), (1, 0), (0, -0.8))])
        p.loft(ch, FLAT, rings)
        pipe(p.far, "Glow", [on(0.45) + way * 2.72, on(0.6) + way * 2.2, on(0.75) + way * 1.45], 0.2, 4, 1)
        drumlet(p.far, edge, on(0.3) + way * 2.2, on(0.3) + way * 3.0, 0.5, 6)


# ------------------------------------------------------------ the tectonic idea


CUT = [(-1.0, -0.6), (-1.0, 0.36), (-0.5, 0.95), (0.42, 1.0), (1.0, 0.36), (1.0, -0.6), (0.0, -0.85)]


def rock(q, ch, at, t0, t1, wide, high, out, seed, shift=0.0, jagged=1.0, lift=0.0):
    """A broken block of stone along a path: flat facets that meet in hard edges, and jagged ends."""
    d_ = random.Random(seed)
    cut = [(u if abs(u) == 1 else u * d_.uniform(0.85, 1.15), v) for u, v in CUT]
    rings = []
    span = t1 - t0
    for t, w, h, jag in ((0, 0.72, 0.66, 0.8), (0.11, 1.0, 1.0, 0.25), (0.89, 1.0, 1.0, 0.25), (1, 0.74, 0.7, 0.8)):
        c, d = at(t0 + span * t)
        n = normal(d, out)
        c = c + n * lift * t
        jag *= jagged
        rings.append([tuple(c + Yv * (u * wide * w + shift) + n * (v * high * h) + d * d_.uniform(-jag, jag)) for u, v in cut])
    q.loft(ch, FLAT, rings)


def column(q, ch, base, way, r, long, turn=0.0, top=None):
    """A six-sided basalt column with a chamfered head."""
    base, way = V(base), V(way).normalized()
    u = way.orthogonal().normalized()
    w = way.cross(u)
    ends = ((-0.5, r), (long, r), (long + r * 0.28, r * 0.72))
    q.loft(ch, FLAT, [[tuple(base + way * z + (u * math.cos(TAU * i / 6 + turn) + w * math.sin(TAU * i / 6 + turn)) * k) for i in range(6)] for z, k in ends])
    if top:
        c = base + way * (long + r * 0.28)
        q.loft(top, FLAT, [[tuple(c + way * z + (u * math.cos(TAU * i / 6 + turn) + w * math.sin(TAU * i / 6 + turn)) * r * 0.42) for i in range(6)] for z in (-0.1, 0.22)])


def staple(p, a, b, out, ch="Gold"):
    """A bronze staple that holds two blocks together across a seam."""
    a, b, out = V(a), V(b), V(out).normalized()
    d = (b - a).normalized()
    side = out.cross(d).normalized()
    f = face((a + b) / 2 + out * 0.15, d, side, out)
    long = (b - a).length
    tile(p.far, ch, f, rect(long, 1.25), 0.5)
    for s in (-1, 1):
        g = f @ Matrix.Translation((s * (long / 2 - 0.45), 0, -0.17))
        tile(p.far, "Hardware", g, rect(1.2, 1.9), 0.92)
        p.trim.bolt(g, 0, 0, 0.92, 0.34, "Detail")


def clasps(p, at, blocks, out, lift):
    """A bronze staple on each side of every seam, laid on the sides of both blocks it holds."""
    for a_, b_ in zip(blocks, blocks[1:]):
        (_, t1, wa, _, sa), (t0, _, wb, _, sb) = a_, b_
        c, d = at((t1 + t0) / 2)
        n = normal(d, out)
        long = (at(t0)[0] - at(t1)[0]).length / 2 + 1.0
        for s_ in (-1, 1):
            y = s_ * (min(wa + s_ * sa, wb + s_ * sb) - 0.3)
            o = c + Yv * y + n * lift
            staple(p, o - d * long, o + d * long, Yv * s_)


def flank(p, at, t0, t1, wide, high, out, shift, seed):
    """What sits on both flanks of a block: a stone inset, a lava crack, stubs of columns and a bronze clip."""
    d_ = random.Random(seed + 40)
    tm = (t0 + t1) / 2
    c, d = at(tm)
    n = normal(d, out)
    long = (at(t1)[0] - at(t0)[0]).length
    for s in (-1, 1):
        o = c + Yv * (s * wide + shift)
        f = face(o - Yv * s * 0.12, d, n, Yv * s)
        sign = 1 if f.to_3x3().col[1].dot(n) > 0 else -1
        plate = [(-long * 0.36, -high * 0.5), (long * 0.05, -high * 0.56), (long * 0.3, -high * 0.2), (long * 0.12, high * 0.12), (-long * 0.3, high * 0.02)]
        plate = [(x, y * sign) for x, y in plate]
        tile(p.far, "Secondary", f, plate if sign > 0 else plate[::-1], 0.5)
        # The crack: a zigzag of lava from end to end.
        pts = []
        for i, k in enumerate((-0.42, -0.14, 0.14, 0.42)):
            pts.append(o + d * long * k + n * (high * (0.34 if i % 2 else 0.1) + d_.uniform(-0.2, 0.2)) + Yv * s * 0.08)
        pipe(p.far, "Glow", pts, 0.38, 3, 1)
        for k, v, r, h in ((0.31, -0.15, 1.0, 0.8),):
            column(p.far, "Primary" if k < 0.35 else "Secondary", o + d * long * k + n * high * v, Yv * s, r, h, d_.random())
        g = face(o + d * long * -0.12 + n * high * -0.22 + Yv * s * 0.3, d, n, Yv * s)
        tile(p.far, "Gold", g, rect(1.0, 2.0), 0.35)
        p.trim.bolt(g, 0, 0.55, 0.35, 0.26, "Detail")
        p.trim.bolt(g, 0, -0.55, 0.35, 0.26, "Detail")
        for k in range(3):  # pebbles of broken stone along the lower edge
            x = long * (-0.3 + 0.2 * k)
            column(p.trim, "Primary", o + d * x - n * high * (0.45 + 0.06 * (k % 2)) - Yv * s * 0.1, Yv * s, 0.42, 0.15 + 0.2 * (k % 3), k)


def slabs(p, at, t0, t1, wide, high, out, shift, seed):
    """Breaks up the outer face of a block: a lava crack across it, and two stepped plates of stone beside the crack."""
    d_ = random.Random(seed)
    c, d = at(t0 + (t1 - t0) * 0.5)
    n = normal(d, out)
    c = c + n * 0.55
    long = (at(t1)[0] - at(t0)[0]).length
    pts = []
    for i, (u, v) in enumerate(((-0.92, 0.55), (-0.55, 0.98), (-0.18, 1.05), (0.18, 1.05), (0.5, 0.97), (0.9, 0.58))):
        pts.append(c + Yv * (u * wide + shift) + n * (high * v + 0.05) + d * ((0.55 if i % 2 else -0.55) + d_.uniform(-0.2, 0.2)))
    pipe(p.far, "Glow", pts, 0.34, 3, 1)
    for k, y, ch, top in ((-0.25, 0.3, "Secondary", "Primary"), (0.25, -0.38, "Primary", "Secondary")):
        o = c + d * long * k + Yv * (y * wide + shift) + n * (high * 0.9)
        f = face(o, d, n.cross(d), n)
        w, h = long * 0.34, wide * 0.72
        tile(p.far, ch, f, [(-w / 2, -h / 2), (w * 0.3, -h / 2), (w / 2, -h * 0.15), (w * 0.4, h / 2), (-w * 0.35, h * 0.42)], high * 0.1 + 0.5)
        g = f @ Matrix.Translation((-w * 0.08, 0, high * 0.1 + 0.4))
        tile(p.far, top, g, [(-w * 0.28, -h * 0.28), (w * 0.22, -h * 0.2), (w * 0.14, h * 0.28), (-w * 0.3, h * 0.16)], 0.45)
        p.trim.bolt(g, -w * 0.08, 0, 0.45, 0.28, "Detail")
    # A third broken plate on the half the other two leave bare.
    o = c + d * long * 0.22 + Yv * (0.3 * wide + shift) + n * (high * 0.92)
    f = face(o, d, n.cross(d), n)
    w, h = long * 0.3, wide * 0.55
    tile(p.far, "Primary", f, [(-w / 2, -h * 0.3), (w * 0.2, -h / 2), (w / 2, h * 0.2), (-w * 0.1, h / 2)], high * 0.1 + 0.55)
    p.trim.bolt(f, 0, 0, high * 0.1 + 0.55, 0.28, "Detail")


def stub(q, ch, base, way, r, long, turn, top=None):
    """A short broken basalt column from very few triangles, with hard facets."""
    base, way = V(base), V(way).normalized()
    u = way.orthogonal().normalized()
    w = way.cross(u)
    ring_ = lambda z, k: [tuple(base + way * z + (u * math.cos(TAU * i / 5 + turn) + w * math.sin(TAU * i / 5 + turn)) * k) for i in range(5)]
    q.loft(ch, FLAT, [ring_(-0.5, r), ring_(long, r * 0.85)])
    if top:
        q.loft(top, FLAT, [ring_(long - 0.1, r * 0.4), ring_(long + 0.22, r * 0.4)])


def broken_end(p, at, t0, t1, wide, high, out, shift, seed):
    """The end of a block that looks back at the joint: a row of broken basalt columns over its slope and its corners,
    and a lava crack behind them."""
    d_ = random.Random(seed)
    span = t1 - t0
    (a, da), (b, db) = at(t0), at(t0 + span * 0.11)
    low, top = a + normal(da, out) * high * 0.62, b + normal(db, out) * high * 0.95
    way = (top - low).normalized().cross(Yv).normalized()
    if way.dot(normal(da, out)) < 0:
        way = -way
    mid = low.lerp(top, 0.55) + Yv * shift
    for k, (y, drop, long, ch) in enumerate(((-0.66, 0.2, 0.5, "Primary"), (-0.22, 0.0, 0.95, "Secondary"), (0.22, 0.0, 0.45, "Primary"), (0.64, 0.16, 0.8, "Primary"))):
        base = mid + Yv * y * wide - normal(da, out) * high * drop - way * 0.2
        stub(p.far, ch, base, way - da * 0.15 + Yv * y * 0.2, 0.95, long, d_.random(), "Glow" if k == 2 else None)
    c, d = at(t0 + span * 0.23)
    n = normal(d, out)
    for s in (-1, 1):  # the two upper corners of the block
        stub(p.far, "Secondary" if s > 0 else "Primary", c + Yv * (s * 0.7 * wide + shift) + n * high * 0.62, Yv * s * 0.62 + n * 0.75 - d * 0.2, 1.0, 0.6, s)
    pts = [c + Yv * (y * wide + shift) + n * (high * v + 0.12) + d * (0.45 if i % 2 else -0.35)
           for i, (y, v) in enumerate(((-0.95, 0.5), (-0.55, 0.93), (-0.15, 0.97), (0.25, 0.99), (0.6, 0.89), (0.95, 0.52)))]
    pipe(p.far, "Glow", pts, 0.28, 3, 1)
    # The slanted corners between the end and both flanks: a lava crack up each one and a stub of column beside it.
    for s in (-1, 1):
        low = a + Yv * (s * 0.72 * wide + shift)
        side = b + Yv * (s * wide + shift)
        e = (side - low).normalized()
        m = e.cross(normal(da, out)).normalized()
        if m.dot(-da) < 0:
            m = -m
        mid, n = low.lerp(side, 0.5), normal(da, out)
        pts = [mid + n * high * v + e * u + m * 0.22 for u, v in ((-0.7, -0.55), (0.3, -0.34), (-0.4, -0.08), (0.35, 0.18), (-0.3, 0.45))]
        pipe(p.far, "Glow", pts, 0.3, 3, 1)
        stub(p.far, "Secondary", mid + n * high * (-0.3 if s < 0 else 0.0) + e * 0.55, m, 0.85, 0.5, s)


def teeth(p, at, t, high, out, ch="Primary", gap=1.0):
    """Broken teeth of stone that reach from both sides over the lava in a seam, so it shows only half."""
    c, d = at(t)
    n = normal(d, out)
    for k, (y, v, s) in enumerate(((1.0, 1.0, 1), (-1.3, 0.92, -1), (2.75, 0.4, -1), (-2.75, 0.3, 1), (0.0, -0.75, 1))):
        q = c + Yv * y + n * high * v
        stub(p.far, "Secondary" if k == 0 else ch, q - d * s * gap, d * s + Yv * 0.12 * (k - 2), 1.15, gap * 1.25, k * 0.5)


def orbit(p, centre, axis, radius, count, size, seed, start=0.0, arc_=TAU, squash=1.0):
    """Loose rocks that circle the leg, each with lava on its inner face."""
    d_ = random.Random(seed)
    centre, axis = V(centre), V(axis).normalized()
    u = Yv
    w = axis.cross(u).normalized()
    for i in range(count):
        a = start + arc_ * i / count
        out = u * math.cos(a) * squash + w * math.sin(a)
        c = centre + out * radius + axis * d_.uniform(-0.8, 0.8)
        r = size * d_.uniform(0.75, 1.2)
        way = (V((d_.uniform(-1, 1), d_.uniform(-1, 1), d_.uniform(-1, 1))) + axis * 1.5).normalized()
        e = way.orthogonal().normalized()
        f = way.cross(e)
        rings = []
        for z, k, n in ((-1.1, 0.35, 5), (-0.3, 1.0, 5), (0.6, 0.85, 5), (1.15, 0.3, 5)):
            rings.append([tuple(c + way * r * (z + d_.uniform(-0.15, 0.15)) + (e * math.cos(TAU * j / n + z) + f * math.sin(TAU * j / n + z)) * r * k * d_.uniform(0.8, 1.15)) for j in range(n)])
        p.far.loft("Primary" if i % 3 else "Secondary", FLAT, rings)
        g = -out.normalized()
        stub(p.far, "Glow", c + g * r * 0.5, g, r * 0.34, r * 0.5, i)


def thigh(p):
    mount(p)
    under_thigh(p)
    at = line([HIP + WAY * 2.6 + RISE * 1.3, HIP + WAY * 8.5 + RISE * 2.3, HIP + WAY * 13.5 + RISE * 2.1, KNEE - WAY * 1.8 + RISE * 1.1])
    # The core of lava under the blocks.
    rock(p, "Glow", at, 0.03, 0.97, 2.3, 1.1, RISE, 11, 0.0, 0.4)
    blocks = ((0.0, 0.23, 3.5, 2.8, 0.6), (0.39, 0.61, 4.2, 3.6, -0.9), (0.77, 1.0, 3.5, 2.8, 0.6))
    for i, (t0, t1, wide, high, shift) in enumerate(blocks):
        rock(p, "Primary", at, t0, t1, wide, high, RISE, 20 + i, shift, 0.4, 1.1)
        flank(p, at, t0, t1, wide, high, RISE, shift, 30 + i)
        slabs(p, at, t0, t1, wide, high, RISE, shift, 40 + i)
        if i:
            broken_end(p, at, t0, t1, wide, high, RISE, shift, 110 + i)
        d_ = random.Random(50 + i)
        for k, y, r, h in ((0.3, -2.0, 0.8, 0.2), (0.68, 1.9, 0.75, 0.15)):
            c, d = at(t0 + (t1 - t0) * k)
            n = normal(d, RISE)
            column(p, "Secondary" if k < 0.5 else "Primary", c + n * high * 0.8 + Yv * (y + shift), n - WAY * 0.3, r, h, d_.random(), "Glow" if k < 0.5 else None)
    clasps(p, at, blocks, RISE, 0.5)
    for t in (0.315, 0.69):
        teeth(p, at, t, 0.9, RISE)
    orbit(p, at(0.5)[0] + RISE * 0.3, WAY, 6.9, 3, 1.2, 3, 0.45)


def shin(p):
    under_shin(p)
    at = line(BLADE, 14)
    rock(p, "Glow", at, 0.04, 0.96, 2.4, 1.3, OUT, 12, 0.0, 0.4)
    blocks = ((0.0, 0.17, 3.2, 2.8, 0.5), (0.28, 0.45, 4.6, 3.9, -1.0), (0.555, 0.725, 4.4, 3.8, 1.0), (0.83, 1.0, 3.5, 2.9, -0.5))
    for i, (t0, t1, wide, high, shift) in enumerate(blocks):
        rock(p, "Primary", at, t0, t1, wide, high, OUT, 60 + i, shift, 0.4, 1.2)
        flank(p, at, t0, t1, wide, high, OUT, shift, 70 + i)
        # A cluster of columns on the outer face of the block.
        slabs(p, at, t0, t1, wide, high, OUT, shift, 90 + i)
        if i:
            broken_end(p, at, t0, t1, wide, high, OUT, shift, 100 + i)
        if i == 1:  # the end that the knee drum leaves in view: one more stone on its open face
            c, d = at(t0)
            stub(p.far, "Secondary", c + Yv * (shift - 0.55 * wide) - normal(d, OUT) * high * 0.36, -d, 1.1, 0.55, 0.4)
        d_ = random.Random(80 + i)
        for k, y, r, h in ((0.3, -2.2, 0.85, 0.4), (0.7, 2.1, 0.8, 0.3)):
            c, d = at(t0 + (t1 - t0) * k)
            n = normal(d)
            column(p, "Secondary" if k < 0.5 else "Primary", c + n * high * 0.78 + Yv * (y * wide / 3.8 + shift), n - d * 0.45, r, h, d_.random(), "Glow" if k < 0.5 else None)
    clasps(p, at, blocks, OUT, 0.5)
    for t in (0.225, 0.5, 0.775):
        teeth(p, at, t, 1.1, OUT)
    # The crown over the knee: columns that broke upward.
    top, d = at(0.03)
    for way, r, long, y, ch in ((V((-0.62, 0, 0.8)), 1.25, 3.3, 0.0, "Primary"), (V((-0.9, 0.12, 0.45)), 0.95, 2.6, 1.7, "Secondary"),
                                (V((-0.25, -0.12, 0.97)), 0.95, 2.4, -1.7, "Secondary")):
        column(p, ch, top + Yv * y + V((0.4, 0, 0)), way, r, long, 0.3, "Glow")
    # Struts that tie the blade to the spar.
    for t in (0.42, 0.72):
        c, d = at(t)
        a = KNEE + SHIN * (c - KNEE).dot(SHIN)
        for s in (-1, 1):
            rod(p.far, a + Yv * s * 1.0, c + Yv * s * 1.6, 0.55, "Hardware")
    cuff(p)
    c, d = at(0.52)
    orbit(p, c + normal(d) * 0.3, d, 7.0, 4, 1.35, 5, 0.2)


def foot(p):
    point(p)
    d = (TIP - ANKLE).normalized()
    for s in (-1, 1):
        for i, a in enumerate((-1.2, 1.2)):
            way = (V((-d.z, 0, d.x)) * math.sin(a) + d * math.cos(a)).normalized()
            column(p, "Secondary", ANKLE + way * 1.7 + Yv * s * 2.3, way + Yv * s * 0.25, 0.7, 0.9, i, "Glow")


def build():
    return build_leg("CataclysmQuadLeg", PAINTS, thigh, shin, foot)
