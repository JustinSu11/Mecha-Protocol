"""Basalt Column: a four-legged mech's leg whose blade is a bundle of six-sided charcoal basalt columns around a core of lava.

The columns and their cross joints follow the basalt of the Giant's Causeway
(https://www.nationaltrust.org.uk/visit/northern-ireland/giants-causeway). The leg follows the scorpion of the reference sheet
(photo by Paisley Scotland, CC BY) and the walkers of Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403

GRADE = "Colossus"
PAINTS = dict(
    Primary="#38353f",  # charcoal basalt
    Secondary="#615965",  # weathered basalt
    Accent="#a45a30",  # forged copper
    Hardware="#141519",
    Detail="#7a828d",
    Glow="#ff5a14",
)
GLOW = "#ff5a14"
PLAIN = 10500
MESHES = {}
for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
    for channel, holds in (
        ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent",)),
        ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
    ):
        MESHES[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE, TIP = V((-20, 0, 0)), V((-2.1, 0, 7.9)), V((13.1, 0, -13.2)), V((14.9, 0, -21.5))
WAY = (KNEE - HIP).normalized()
RISE = V((-WAY.z, 0, WAY.x))
SHIN = (ANKLE - KNEE).normalized()
FRONT = V((-SHIN.z, 0, SHIN.x))


def on(t, h, y=0.0):
    """A point by the shin: how far below the knee, how far in front of the bone, how far to the side."""
    return KNEE + SHIN * t + FRONT * h + Yv * y


def thigh_at(t, h, y=0.0):
    return HIP + WAY * t + RISE * h + Yv * y


def fire(point):
    q = V(point)
    return STEPS, 0.55 + 0.55 * noise.noise(q * 0.55) + 0.35 * noise.noise(q * 1.4 + V((2.0, 7.1, 3.3)))


STEPS = [(0.55, 0.04, 0.0), (0.9, 0.14, 0.0), (1.0, 0.32, 0.01), (1.0, 0.6, 0.06), (1.0, 0.9, 0.35)]
SHADES = {f"Glow.{cap}": lit(GLOW, fire) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- shared pieces


def bolt_(q, at, way, r=0.3, ch="Detail"):
    at, way = V(at), V(way).normalized()
    spun(q, ch, at - way * 0.2, at + way * r, [(0, r), (0.6, r), (1, r * 0.4)], 6)


def bar(p, a, b, r, ch="Hardware"):
    """A rod with a collar and a nut at each end."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(p.far, ch, a, b, [(0, r), (1, r)], 6)
    for e, s in ((a, 1), (b, -1)):
        spun(p.trim, "Detail", e - d * s * 0.2, e + d * s * r * 2.0, [(0, r * 1.35), (0.2, r * 1.7), (0.8, r * 1.7), (1, r * 1.15)], 8)


def ram(p, a, b, r):
    a, b = V(a), V(b)
    d = b - a
    p.trim.piston(a, b, r)
    spun(p.far, "Hardware", a, a + d * 0.6, [(0, r * 0.95), (1, r * 0.95)], 6)
    spun(p.far, "Detail", a + d * 0.55, b, [(0, r * 0.55), (1, r * 0.55)], 6)
    spun(p.far, "Accent", a + d * 0.55, a + d * 0.62, [(0, r * 1.12), (1, r * 1.12)], 6)


def joint(p, a, b, r):
    a, b = V(a), V(b)
    lug(p.trim, a, b, r)
    spun(p.far, "Hardware", a, b, [(0, r * 0.8), (0.12, r * 0.95), (0.88, r * 0.95), (1, r * 0.8)], 8)


def hose(p, pts, r, every=2.8, root=None, clamp="Accent"):
    """A braided hose with a clamp every few studs. `root` gives the spot that a clamp's strut stands on."""
    a, b = V(pts[0]), V(pts[-1])
    short = [a + (V(pts[1]) - a).normalized() * 0.55, *pts[1:-1], b + (V(pts[-2]) - b).normalized() * 0.55]
    pipe(p.far, "Hardware", short, r, 4, 2)
    # Braided close up. It ends inside its two fittings, or the two end faces would flicker.
    pipe(p.trim, "Hardware", short, lambda t: r * (1 + 0.1 * (int(t * 60) % 2)), 8, 5)
    for end, next_ in ((a, V(pts[1])), (b, V(pts[-2]))):
        fitting(p.trim, end, next_ - end, r, clamp)
    path = curve([V(q) for q in pts], 8)
    gone = every * 0.4
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.6:
            gone = 0
            d = (b - a).normalized()
            spun(p.far, clamp, b - d * 0.35, b + d * 0.35, [(0, r * 1.7), (1, r * 1.7)], 4)
            if root:
                spun(p.far, "Detail", b, root(b), [(0, 0.3), (1, 0.3)], 3)


def drum(p, at, r, half, rim="Accent", sides=12):
    """A joint along y: a ribbed black barrel, a flange with bolts on each end, a hub and a burning eye."""
    at = V(at)
    ribs = [(0, r * 0.72), (0.05, r), (0.2, r), (0.23, r * 0.82)]
    for i in range(5):
        t = 0.29 + 0.09 * i
        ribs += [(t, r * 0.82), (t + 0.01, r * 0.97), (t + 0.05, r * 0.97), (t + 0.06, r * 0.82)]
    ribs += [(0.77, r * 0.82), (0.8, r), (0.95, r), (1, r * 0.72)]
    spun(p.trim, "Hardware", at - Yv * half, at + Yv * half, ribs, 28)
    low = [(0, r * 0.7), (0.06, r * 0.96), (0.2, r * 0.96), (0.24, r * 0.78), (0.42, r * 0.78), (0.42, r * 0.93), (0.58, r * 0.93), (0.58, r * 0.78), (0.76, r * 0.78), (0.8, r * 0.96), (0.94, r * 0.96), (1, r * 0.7)]
    spun(p.far, "Hardware", at - Yv * half, at + Yv * half, low, sides)
    for s in (-1, 1):
        e = at + Yv * s * half
        spun(p.far, rim, e - Yv * s * 0.2, e + Yv * s * 0.3, [(0, r * 0.84), (0.7, r * 0.84), (1, r * 0.74)], sides)
        boltring(p.trim, e + Yv * s * 0.28, Xv, Zv * -s, r * 0.65, 8, r * 0.1, 0.2, "Detail")
        spun(p.far, "Detail", e + Yv * s * 0.2, e + Yv * s * 0.7, [(0, r * 0.48), (1, r * 0.42)], 8)
        spun(p.far, "Glow", e + Yv * s * 0.3, e + Yv * s * 0.88, [(0, r * 0.29), (1, r * 0.12)], 6)
        for i in range(4):
            a = TAU * i / 4 + TAU / 8
            bolt_(p.trim, e + Yv * s * 0.3 + V((math.cos(a), 0, math.sin(a))) * r * 0.65, Yv * s, r * 0.13)


def rect(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def root(p, rim="Accent"):
    """The black bearing on the mech, the hip joint, and the bone to the knee."""
    spun(p.far, "Hardware", HIP, HIP + Xv * 3.6, [(0.13, 1.0), (0.13, 3.1), (0, 3.3), (0, 4.3), (0.25, 4.6), (0.4, 4.6), (0.5, 3.5), (1, 3.2)], 14)
    boltring(p.trim, HIP + Xv * 0.45, Yv, -Zv, 2.3, 8, 0.32)
    for i in range(6):
        a = TAU * i / 6
        bolt_(p.far, HIP + Xv * 0.45 + V((0, math.cos(a), math.sin(a))) * 2.3, -Xv, 0.36)
    spun(p.far, "Hardware", HIP + Xv * 0.05, HIP + Xv * 0.55, [(0, 1.15), (0.5, 1.35), (1, 1.35)], 8)
    spun(p.far, rim, HIP + Xv * 1.5, HIP + Xv * 2.2, [(0, 3.9), (0.5, 4.1), (1, 3.7)], 14)
    boltring(p.trim, HIP + Xv * 2.15, Yv, Zv, 3.75, 10, 0.3)
    drum(p, HIP + Xv * 3.4, 2.7, 3.6, rim)
    a, b = HIP + WAY * 2.4, KNEE - WAY * 1.6
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.2, -1.4, 1.2, 1.4, 0.4)] for z in (0, (b - a).length)])


def under_thigh(p, clamp="Accent"):
    """Two rams and two feed hoses under the thigh."""
    a, b = HIP + V((3.6, 0, -3.3)), KNEE + V((-2.2, 0, -3.5))
    for s in (-1, 1):
        ram(p, a + Yv * s * 1.3, b + Yv * s * 1.3, 0.85)
        hose(p, [HIP + V((3.0, s * 2.6, -1.8)), HIP + V((7.5, s * 3.0, -1.2)), HIP + V((11.5, s * 2.8, 1.8)), KNEE + V((-3.0, s * 2.4, -1.6))], 0.36, 3.0,
             lambda q: HIP + WAY * (q - HIP).dot(WAY) + Yv * q.y * 0.3, clamp)
    joint(p, a - Yv * 2.3, a + Yv * 2.3, 0.9)
    joint(p, b - Yv * 2.3, b + Yv * 2.3, 0.9)
    bar(p, HIP + V((3.4, 0, -1.2)), a, 0.8)
    bar(p, b, KNEE - WAY * 2.0, 0.8)
    for t in (0.33, 0.66):
        c = a.lerp(b, t)
        bar(p, c - Yv * 1.6, c + Yv * 1.6, 0.35, "Detail")
        bar(p, c, HIP + WAY * (c - HIP).dot(WAY), 0.5)


def spar(p, a, b, plate="Secondary", cap="Accent"):
    """The spine on the inside of the bend: ribs with caps, burning slits and grilles between them, and a cable on each flank."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    back = d.cross(Yv).normalized()
    back = back if back.dot(FRONT) < 0 else -back
    k = p.far
    n = int((b - a).length / 2.7)
    step = (b - a).length / n

    def block(ch, c, long, wide, high):
        rings = []
        for t, q in ((-long, 0.9), (long, 0.9)):
            o = c + d * t
            rings.append([tuple(o + Yv * wide * q * u + back * high * q * v) for u, v in ((-1, -0.7), (-1, 0.7), (0, 1), (1, 0.7), (1, -0.7), (0, -1))])
        k.loft(ch, FLAT, rings)

    for i in range(n):
        c = a + d * step * (i + 0.5)
        block(plate, c, 0.5, 1.75, 1.7)
        block(cap, c + back * 1.65, 0.35, 0.8, 0.3)
        m = c + d * step * 0.5
        if i < n - 1:
            f = face(m + back * 1.28, d, d.cross(back), back)
            k.slab("Hardware", f, rect(step - 1.1, 1.9), 0.25, 0.0)
            if i % 2:
                for y in (-0.55, 0.0, 0.55):
                    p.trim.slab("Detail", f @ Matrix.Translation((0, y, 0.2)), rect(step - 1.4, 0.3), 0.3, 0.05)
                k.slab("Detail", f @ Matrix.Translation((0, 0, 0.2)), rect(0.5, 1.6), 0.25, 0.0)
            else:
                k.slab("Glow", f @ Matrix.Translation((0, 0, 0.2)), rect(step - 1.5, 0.84), 0.2, 0.0)
    for s in (-1, 1):
        side = Yv * s * 1.95
        pipe(k, "Detail", [a + d * 0.3 + side * 0.8, a + d * step * 0.5 + side, b - d * step * 0.5 + side, b - d * 0.3 + side * 0.8], 0.3, 4, 1)
        for i in range(n):
            c = a + d * step * (i + 0.5) + side
            spun(k, cap, c - d * 0.3, c + d * 0.3, [(0, 0.5), (1, 0.5)], 4)


def inside(p, plate="Secondary", cap="Accent"):
    """Everything on the inside of the bend below the knee: the frame, two rams, two hoses and the spine."""
    a, b = KNEE + SHIN * 1.5, ANKLE - SHIN * 2.0
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.2, -1.3, 1.2, 1.3, 0.4)] for z in (0, (b - a).length)])
    ram_a, ram_b = KNEE + V((-0.4, 0, -3.8)), KNEE.lerp(ANKLE, 0.66) + V((-2.6, 0, -1.6))
    for s in (-1, 1):
        ram(p, ram_a + Yv * s * 1.5, ram_b + Yv * s * 1.5, 0.8)
        hose(p, [KNEE + V((-2.2, s * 2.8, 1.4)), KNEE + V((0, s * 3.3, -5.5)), KNEE.lerp(ANKLE, 0.45) + V((-2.6, s * 2.7, -1.6)), KNEE.lerp(ANKLE, 0.78) + V((-1.2, s * 1.7, -0.6))], 0.36, 2.9,
             lambda q: KNEE + SHIN * (q - KNEE).dot(SHIN) + Yv * q.y * 0.3, cap)
        end = KNEE.lerp(ANKLE, 0.78) + V((-1.2, s * 1.7, -0.6))
        pipe(p.far, "Hardware", [end - V((0.3, 0, -0.4)), end, V((11.0, s * 1.4, -9.9))], 0.36, 6, 1)
    joint(p, ram_a - Yv * 2.5, ram_a + Yv * 2.5, 0.95)
    joint(p, ram_b - Yv * 2.5, ram_b + Yv * 2.5, 0.95)
    spar(p, a, b, plate, cap)
    bar(p, KNEE, ram_a, 0.85)
    bar(p, ram_b, KNEE.lerp(ANKLE, 0.7), 0.85)


def studs(b):
    """One tiny stud of each color inside every joint drum. A mesh with nothing but kept and close-up faces would keep the close-up
    ones, torn to shards, in the far model."""
    for node, at in (("thigh", HIP + V((3.4, 0, 0))), ("shin", KNEE), ("foot", ANKLE)):
        q = b.node(node, soft=0)
        for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
            a = TAU * i / 5
            c = at + V((math.cos(a), 0, math.sin(a))) * 0.9
            spun(q, ch, c - Yv * 0.4, c + Yv * 0.4, [(0, 0.4), (1, 0.4)], 4)


def make(name, paints, thigh_, shin_, foot_):
    b = Remake(name, (40, 18, 43), paints, MESHES)
    b.shine = dict(Primary=(0.55, 0.4), Secondary=(0.55, 0.42), Accent=(0.85, 0.3), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for node, build_ in (("thigh", thigh_), ("shin", shin_), ("foot", foot_)):
        p = b.node(node, soft=0)
        p.far = b.node(f"keep{node}", soft=0)
        p.trim = b.node(f"trim{node}", ornament=True)
        build_(p)
    studs(b)
    return b


# ---------------------------------------------------------------- basalt


def hexring(c, d, r):
    u = (Yv - d * d.y).normalized()
    v = d.cross(u)
    return [tuple(c + u * math.cos(TAU * i / 6 + TAU / 12) * r + v * math.sin(TAU * i / 6 + TAU / 12) * r) for i in range(6)]


def hexcol(q, ch, a, b, r, c=0.28, r2=None, chip=None):
    """A six-sided block with chamfered ends. `chip` knocks off that corner of its far end."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    r2 = r if r2 is None else r2
    rings = [hexring(a, d, r - c), hexring(a + d * c, d, r), hexring(b - d * c, d, r2), hexring(b, d, r2 - c)]
    if chip is not None:
        for k, back, inward in ((2, 0.9, 0.0), (3, 0.9, 0.12)):
            p = Vector(rings[k][chip]) - d * back
            rings[k][chip] = tuple(p.lerp(b - d * back, inward))
    q.loft(ch, FLAT, rings)


def drums(q, ch, a, b, r, seed):
    """One stretch of a column. Real basalt splits into drums: every few studs a cracked joint with a small step in width and a
    knocked-off corner, and at every third joint a thin seam where the lava shows."""
    d = (b - a).normalized()
    long = (b - a).length
    n = max(math.ceil(long / 3.1), 1)
    rnd = random.Random(seed * 7 + 1)
    cuts = [0.0] + [long * (j + rnd.uniform(-0.1, 0.1)) / n for j in range(1, n)] + [long]
    wide = [r * (1.0, 0.94, 1.01, 0.96)[(j + seed) % 4] for j in range(n)]
    rings = [hexring(a, d, wide[0] - 0.3), hexring(a + d * 0.3, d, wide[0])]
    for j in range(1, n):
        c = a + d * cuts[j]
        end = hexring(c - d * 0.1, d, wide[j - 1])
        k = (j * 2 + seed) % 6
        end[k] = tuple(Vector(end[k]).lerp(c - d * 0.1, 0.1) - d * 0.8)
        rings.append(end)
        if (j + seed) % 3 == 1:
            rings.append(hexring(c - d * 0.02, d, wide[j - 1] - 0.1))
            q.loft(ch, FLAT, rings)
            rings = [hexring(c + d * 0.12, d, wide[j] - 0.1)]
        elif abs(wide[j] - wide[j - 1]) < 0.15:  # where the step is too small to see, a groove marks the joint
            rings.append(hexring(c, d, min(wide[j - 1], wide[j]) - 0.16))
        rings.append(hexring(c + d * (0.22 if (j + seed) % 3 == 1 else 0.12), d, wide[j]))
    rings += [hexring(b - d * 0.3, d, wide[-1]), hexring(b, d, wide[-1] - 0.3)]
    q.loft(ch, FLAT, rings)


def column(p, a, b, r, ch, cuts, bands=(), cracks=(), caps=(True, True), seed=0, window=None):
    """A basalt column: blocks with a wide cross joint where the lava inside shows, copper bands, a lighter cap on each end and
    burning cracks on the faces named in `cracks` as (how far along, way out). `window` is a stretch that has broken out."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    long = (b - a).length
    rnd = random.Random(seed)
    marks = [0.0, *cuts, 1.0]
    spans = list(zip(marks, marks[1:]))
    if window:
        spans = [(0.0, window[0]), (window[1], 1.0)]
    else:
        hexcol(p.far, "Glow", a + d * 0.5, b - d * 0.5, r * 0.8, 0.05)
    for i, (t0, t1) in enumerate(spans):
        lo = a.lerp(b, t0) + d * (0.55 if i else 0)
        hi = a.lerp(b, t1) - d * (0.55 if i < len(spans) - 1 else 0)
        wide = r * (1.0, 0.94, 1.03, 0.96, 1.0)[(i + seed) % 5]
        drums(p.far, ch, lo, hi, wide, seed + i)
        if window:
            hexcol(p.far, "Glow", lo + d * 0.5, hi - d * 0.5, r * 0.8, 0.05)
            # The broken end: a burning stump.
            end, way = (hi, d) if i == 0 else (lo, -d)
            hexcol(p.far, "Glow", end - way * 0.3, end + way * 0.35, r * 0.72, 0.15)
            p.far.loft(ch, FLAT, [hexring(end + way * 0.2 + Yv * 0.0, d, r * 0.3), hexring(end + way * 1.3, d, 0.08)])
        # Chips knocked off the faces, only close up.
        u = (Yv - d * d.y).normalized()
        v = d.cross(u)
        for k in range(3):
            an = TAU * (k * 2 + i + seed) / 6
            out = u * math.cos(an) + v * math.sin(an)
            at = lo.lerp(hi, rnd.uniform(0.25, 0.75)) + out * r * 0.84
            bolt_(p.trim, at, out, 0.3)
    other = "Secondary" if ch == "Primary" else "Primary"
    for end, way, wanted in ((a, -d, caps[0]), (b, d, caps[1])):
        if wanted:
            p.far.loft(other, FLAT, [hexring(end - way * 0.1, way, r * 0.74), hexring(end + way * 0.35, way, r * 0.74), hexring(end + way * 0.55, way, r * 0.74 - 0.2)])
            spun(p.far, "Accent", end + way * 0.45, end + way * 1.0, [(0, r * 0.34), (1, r * 0.26)], 4)
            spun(p.trim, "Detail", end + way * 0.9, end + way * 1.25, [(0, r * 0.16), (1, r * 0.12)], 6)
    for t in bands:
        c = a.lerp(b, t)
        hexcol(p.far, "Accent", c - d * 0.5, c + d * 0.5, r * 1.13, 0.2)
        u = (Yv - d * d.y).normalized()
        v = d.cross(u)
        for k in range(6):
            an = TAU * k / 6
            out = u * math.cos(an) + v * math.sin(an)
            bolt_(p.trim, c + out * r * 1.0, out, 0.26)
    for t, way in cracks:
        out = V(way)
        out = (out - d * out.dot(d)).normalized()
        c = a.lerp(b, t) + out * r * 0.866 * 0.99
        f = face(c, d, out.cross(d), out)
        line = [(-1.7, -0.45), (-0.1, -0.5), (0.5, 0.15), (1.7, 0.4), (0.0, -0.05), (-0.6, 0.35)]
        p.far.slab("Glow", f, line, 0.18, 0.02)


# y, height at the top, top, bottom, height at the bottom, radius, color
COLUMNS = [
    (0.0, 5.4, -10.4, 18.4, 3.5, 2.25, "Primary"),
    (4.1, 5.3, -5.8, 20.8, 2.9, 2.1, "Secondary"),
    (-4.1, 5.3, -8.0, 15.6, 3.0, 2.1, "Primary"),
    (2.0, 7.1, 1.6, 20.8, 4.7, 1.9, "Primary"),
    (-2.0, 7.1, -2.6, 19.6, 4.8, 1.9, "Secondary"),
    (5.6, 1.6, 3.8, 17.4, 1.6, 1.65, "Primary"),
    (-5.6, 1.6, 4.0, 21.0, 1.6, 1.65, "Secondary"),
]


def cuff(p, r=3.5):
    """The copper collar above the ankle, with a bolted lug all around."""
    c = on(21.6, 0.0)
    d = SHIN
    spun(p.far, "Accent", c, c + d * 2.6, [(0, r * 0.86), (0.14, r), (0.86, r), (1, r * 0.86)], 8)
    spun(p.far, "Hardware", c + d * 0.9, c + d * 1.7, [(0, r * 1.06), (1, r * 1.06)], 8)
    u = d.orthogonal().normalized()
    w = d.cross(u)
    for i in range(8):
        a = TAU * (i + 0.5) / 8
        out = u * math.cos(a) + w * math.sin(a)
        bolt_(p.far, c + d * 1.3 + out * r * 0.99, out, 0.5)


def shin(p):
    drum(p, KNEE, 2.8, 6.3, sides=10)
    inside(p)
    # The frame the columns are clamped to, and the lava in the middle of the bundle.
    a, b = on(-3.0, 3.6), on(20.0, 2.4)
    hexcol(p.far, "Glow", a, b, 2.6, 0.5)
    for t in (0.08, 0.3, 0.52, 0.74, 0.96):
        c = a.lerp(b, t)
        p.far.loft("Hardware", FLAT, [hexring(c - SHIN * 0.45, SHIN, 3.0), hexring(c + SHIN * 0.45, SHIN, 3.0)])
        bar(p, on((c - KNEE).dot(SHIN), 0.0), c, 0.75)
    for i, (y, h0, t0, t1, h1, r, ch) in enumerate(COLUMNS):
        a, b = on(t0, h0, y), on(t1, h1, y)
        long = t1 - t0
        window = {1: (0.36, 0.63), 2: (0.45, 0.76)}.get(i)
        # Cross joints, and the two iron belts that hold all columns at the same two heights.
        bands = [(t - t0) / long for t in (-1.6, 15.4) if t0 + 1.2 < t < t1 - 1.2]
        cuts = [(t - t0) / long for t in (3.2 + i % 3 * 1.7, 10.4 + i % 2 * 2.0) if t0 + 2.5 < t < t1 - 2.5]
        side = Yv * (1 if y > 0 else -1)
        spans = [0.0, *cuts, 1.0]
        cracks = []
        if y and not window:
            cracks = [((spans[-2] + spans[-1]) / 2 if i % 2 else (spans[0] + spans[1]) / 2, side)]
        if abs(y) < 3 and len(spans) > 2:
            cracks.append(((spans[1] + spans[2]) / 2, FRONT))
        column(p, a, b, r, ch, cuts, bands, cracks, seed=i, window=window)
    # A short broken column that stands on the knee and leans on the two peaks behind it, in a copper strap.
    low_, high_ = on(-1.4, 1.7, -2.3), on(-6.4, 3.3, -2.5)
    hexcol(p.far, "Secondary", low_, high_, 1.45, 0.25, chip=1)
    hexcol(p.far, "Glow", high_ - (high_ - low_).normalized() * 0.3, high_ + (high_ - low_).normalized() * 0.15, 0.95, 0.1)
    c = low_.lerp(high_, 0.62)
    hexcol(p.far, "Accent", c - (high_ - low_).normalized() * 0.45, c + (high_ - low_).normalized() * 0.45, 1.75, 0.18)
    bar(p, c, on((c - KNEE).dot(SHIN), 5.2, -3.4), 0.55)
    # Tie rods through the bundle, with a nut outside the outermost column.
    for t, h, wide in ((6.4, 3.4, 7.2), (14.2, 2.8, 7.2)):
        c = on(t, h)
        bar(p, c - Yv * wide, c + Yv * wide, 0.7, "Detail")
        for s in (-1, 1):
            e = c + Yv * s * wide
            spun(p.far, "Accent", e - Yv * s * 0.3, e + Yv * s * 0.7, [(0, 1.25), (0.6, 1.25), (1, 0.9)], 6)
    cuff(p)


# The thigh: how far from the hip, to where, height, y, radius, color
LOGS = [
    (4.4, 17.0, 2.9, 0.0, 2.2, "Primary"),
    (3.6, 13.6, 2.1, 3.6, 2.0, "Secondary"),
    (6.4, 16.0, 2.0, -3.6, 2.0, "Secondary"),
    (6.0, 15.2, -0.9, 4.5, 1.7, "Primary"),
    (4.2, 12.6, -0.9, -4.5, 1.7, "Primary"),
]


def thigh(p):
    root(p)
    under_thigh(p)
    for i, (t0, t1, h, y, r, ch) in enumerate(LOGS):
        cuts = [0.36 + 0.14 * (i % 3)]
        side = Yv * (1 if y > 0 else -1)
        cracks = [((cuts[0] + 1) / 2 if i % 2 else cuts[0] / 2, side if y else RISE)]
        if not y:
            cracks.append((0.78, RISE))
        column(p, thigh_at(t0, h, y), thigh_at(t1, h, y), r, ch, cuts, (0.15, 0.85), cracks, seed=i + 3)
    for t in (9.3, 11.6):
        hexcol(p.far, "Hardware", thigh_at(t - 0.6, 1.0), thigh_at(t + 0.6, 1.0), 3.1, 0.2)
        bar(p, thigh_at(t, 0.0, -4.6), thigh_at(t, 0.0, 4.6), 0.75, "Detail")


# ---------------------------------------------------------------- foot


def foot(p):
    drum(p, ANKLE, 2.0, 3.1, sides=10)
    d = (TIP - ANKLE).normalized()
    long = (TIP - ANKLE).length

    def at(t):
        return ANKLE.lerp(TIP, t)

    # One point: a long sharp column of black basalt, split by three burning seams under one copper collar.
    hexcol(p.far, "Glow", at(0.08), at(0.4), 1.5, 0.1)
    p.far.loft("Primary", FLAT, [hexring(at(0.14), d, 2.3), hexring(at(0.18), d, 2.75), hexring(at(0.26), d, 2.75)])
    p.far.loft("Accent", FLAT, [hexring(at(0.26), d, 3.0), hexring(at(0.29), d, 3.2), hexring(at(0.38), d, 3.1), hexring(at(0.41), d, 2.75)])
    p.far.loft("Primary", FLAT, [hexring(at(0.4), d, 2.65), hexring(at(0.6), d, 2.05), hexring(at(1.0), d, 0.08)])
    u = (Yv - d * d.y).normalized()
    v = d.cross(u)
    for i in range(6):
        a = TAU * i / 6
        out = u * math.cos(a) + v * math.sin(a)
        bolt_(p.far, at(0.335) + out * 2.82, out, 0.4)
        if i % 2 == 0:
            pipe(p.far, "Glow", [at(0.42) + out * 2.52, at(0.6) + out * 2.0, at(0.86) + out * 0.72], 0.24, 4, 1)
        else:
            p.far.loft("Secondary", FLAT, [hexring(at(0.38) + out * 2.65, d, 0.8), hexring(at(0.5) + out * 2.3, d, 0.68), hexring(at(0.62) + out * 1.75, d, 0.08)])


def build():
    return make("ColossusQuadLeg2", PAINTS, thigh, shin, foot)
