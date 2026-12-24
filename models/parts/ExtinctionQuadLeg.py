"""Mammoth Leg: a woolly mammoth's leg, broad bone plates floating off a core of pale ice, two great tusks and locks of dark hide.

The curled tusks, the shaggy locks and the heavy shoulder bones follow the woolly mammoth
(https://www.nhm.ac.uk/discover/what-are-mammoths.html). The leg follows the scorpion of the reference sheet (photo by Paisley
Scotland, CC BY) and the walkers of Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403

GRADE = "Extinction"
PAINTS = dict(
    Primary="#d3c29c",  # old bone
    Secondary="#4a3526",  # dark hide
    Accent="#a06c34",  # worn bronze
    Hardware="#17191c",
    Detail="#636a73",
    Glow="#4cc2ff",
)
GLOW = "#4cc2ff"
PLAIN = 8600

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE, TIP = V((-20, 0, 0)), V((-2.1, 0, 7.9)), V((13.1, 0, -13.2)), V((14.9, 0, -21.5))
WAY = (KNEE - HIP).normalized()
RISE = V((-WAY.z, 0, WAY.x))
SHIN = (ANKLE - KNEE).normalized()
FRONT = V((-SHIN.z, 0, SHIN.x))


def meshes():
    out = {}
    for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
        for channel, holds in (("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent",)),
                               ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",))):
            out[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    return out


MESHES = meshes()


def shades(steps, glow, size=0.5):
    def way(point):
        q = V(point)
        return steps, 0.5 + 0.55 * noise.noise(q * size) + 0.35 * noise.noise(q * size * 2.6 + V((2.0, 7.1, 3.3)))

    return {f"Glow.{cap}": lit(glow, way) for cap in ("Thigh", "Shin", "Foot")}


SHADES = shades([(0.02, 0.1, 0.26), (0.08, 0.3, 0.55), (0.25, 0.62, 0.9), (0.6, 0.86, 1.0), (0.95, 1.0, 1.0)], GLOW)


def make(name, parts, paints):
    b = Remake(name, (40, 18, 43), paints, meshes())
    b.shine = dict(Primary=(0.0, 0.6), Secondary=(0.2, 0.55), Accent=(0.8, 0.38), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for node, build_ in zip(("thigh", "shin", "foot"), parts):
        p = b.node(node)
        p.far = b.node(f"keep{node}", soft=0)  # clean closed shapes that the far model keeps as they are
        p.trim = b.node(f"trim{node}", ornament=True)  # only close up
        build_(p)
    # One tiny stud of each color, buried in every joint. A mesh with nothing but kept and close-up faces would keep the
    # close-up ones, torn to shards, in the far model.
    for node, at in (("thigh", HIP + Xv * 3.4), ("shin", KNEE), ("foot", ANKLE)):
        q = b.node(node, soft=0)
        for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
            c = at + V((0.3 * math.cos(TAU * i / 5), 0, 0.3 * math.sin(TAU * i / 5)))
            spun(q, ch, c - Yv * 0.06, c + Yv * 0.06, [(0, 0.08), (1, 0.08)], 3)
    return b


# ---------------------------------------------------------------- small pieces


def on(t, h=0.0, y=0.0):
    """A point of the shin: how far below the knee, how far out in front of the bone, how far to the side."""
    return KNEE + SHIN * t + FRONT * h + Yv * y


def up(t, h=0.0, y=0.0):
    """A point of the thigh: how far from the hip, how far above the bone, how far to the side."""
    return HIP + WAY * t + RISE * h + Yv * y


def rivet_(p, at, way, r=0.3, ch="Accent"):
    at, way = V(at), V(way).normalized()
    if r >= 0.38:  # big enough to stay in the far model, as one clean low pyramid
        spun(p.far, ch, at - way * 0.2, at + way * r, [(0, r), (1, r * 0.4)], 4)
    else:
        spun(p.trim, ch, at - way * 0.25, at + way * r, [(0, r), (0.6, r), (0.8, r * 0.75), (1, r * 0.3)], 8)


def rod(p, ch, a, b, r, sides=5):
    spun(p.far, ch, a, b, [(0, r), (1, r)], sides)


def bar(p, a, b, r, ch="Hardware"):
    """A rod with a collar at each end."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    rod(p, ch, a, b, r)
    for e, s in ((a, 1), (b, -1)):
        spun(p.trim, "Accent", e + d * s * 0.05, e + d * s * r * 2.2, [(0, r * 1.45), (0.2, r * 1.75), (0.8, r * 1.75), (1, r * 1.2)], 8)


def taper(p, ch, pts, radii, sides=6):
    """A closed horn with a ring at each point only."""
    pipe(p, ch, pts, lambda t: radii[round(t * (len(radii) - 1))], sides, 1)


def horn(p, ch, pts, radii, sides=8, steps=4):
    """A smooth tapered horn through points."""
    path = curve([V(q) for q in pts], steps)

    def r(t):
        x = t * (len(radii) - 1)
        i = min(int(x), len(radii) - 2)
        return radii[i] + (radii[i + 1] - radii[i]) * (x - i)

    pipe(p, ch, path, r, sides, 1)
    return path, r


def ram(p, a, b, r):
    a, b = V(a), V(b)
    d = b - a
    p.trim.piston(a, b, r)
    spun(p.far, "Hardware", a, a + d * 0.6, [(0, r * 0.95), (1, r * 0.95)], 5)
    spun(p.far, "Detail", a + d * 0.55, b, [(0, r * 0.55), (1, r * 0.55)], 5)
    for t in (0.04, 0.56):
        spun(p.far, "Accent", a + d * t, a + d * (t + 0.07), [(0, r * 1.2), (1, r * 1.2)], 5)


def joint(p, a, b, r):
    a, b = V(a), V(b)
    lug(p.trim, a, b, r)
    spun(p.far, "Hardware", a, b, [(0, r * 0.8), (0.12, r * 0.95), (0.88, r * 0.95), (1, r * 0.8)], 6)


def hose(p, pts, r, every=2.8, root=None):
    """A braided hose with a bronze clamp every few studs. `root` gives the spot that a clamp's strut stands on."""
    tube = pipe(p.trim, "Hardware", pts, lambda t: r * (1 + 0.10 * (int(t * 60) % 2)), 8, 5)
    for e, n in ((tube[0], tube[1]), (tube[-1], tube[-2])):  # the fittings start just past the tube ends, or their faces flicker
        d = (n - e).normalized()
        fitting(p.trim, e - d * 0.1, d, r, "Accent")
    a, b = V(pts[0]), V(pts[-1])
    pipe(p.far, "Hardware", [a + (V(pts[1]) - a).normalized() * 0.55, *pts[1:-1], b + (V(pts[-2]) - b).normalized() * 0.55], r, 4, 1)
    path = curve([V(q) for q in pts], 8)
    gone = 0.0  # the fitting covers the first stretch
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 2.6:
            gone = 0
            d = (b - a).normalized()
            spun(p.far, "Accent", b - d * 0.35, b + d * 0.35, [(0, r * 1.95), (1, r * 1.95)], 4)
            if root:
                spun(p.far, "Detail", b, root(b), [(0, 0.34), (1, 0.34)], 3)


def bolts(p, at, u, v, r, n, size):
    boltring(p.trim, at, u, v, r, n, size)
    at, u, v = V(at), V(u).normalized(), V(v).normalized()
    out = u.cross(v).normalized()
    for i in range(n):
        a = TAU * i / n
        q = at + u * math.cos(a) * r + v * math.sin(a) * r
        spun(p.far, "Detail", q - out * size * 0.9, q + out * size * 0.9, [(0, size * 0.9), (1, size * 0.9)], 3)


def drum(p, at, r, half, hub="Primary"):
    """A joint along y: a ribbed black barrel, a bronze flange with bolts, a bone hub and a lit eye."""
    at = V(at)
    ribs_ = [(0, r * 0.72), (0.05, r), (0.2, r), (0.23, r * 0.84)]
    for i in range(5):
        t = 0.29 + 0.09 * i
        ribs_ += [(t, r * 0.84), (t + 0.01, r * 0.95), (t + 0.05, r * 0.95), (t + 0.06, r * 0.84)]
    ribs_ += [(0.77, r * 0.84), (0.8, r), (0.95, r), (1, r * 0.72)]
    spun(p.trim, "Hardware", at - Yv * half, at + Yv * half, ribs_, 32)
    low = [(0, r * 0.7), (0.06, r * 0.97), (0.2, r * 0.97), (0.24, r * 0.8), (0.76, r * 0.8), (0.8, r * 0.97), (0.94, r * 0.97), (1, r * 0.7)]
    spun(p.far, "Hardware", at - Yv * half, at + Yv * half, low, 10)
    for s in (-1, 1):
        e = at + Yv * s * half
        spun(p.far, "Accent", e - Yv * s * 0.2, e + Yv * s * 0.25, [(0, r * 0.86), (0.6, r * 0.86), (1, r * 0.74)], 10)
        boltring(p.trim, e + Yv * s * 0.28, Xv, Zv * -s, r * 0.66, 8, r * 0.1, 0.2, "Detail")
        spun(p.far, hub, e + Yv * s * 0.2, e + Yv * s * 0.7, [(0, r * 0.48), (0.6, r * 0.5), (1, r * 0.38)], 10)
        spun(p.far, "Glow", e + Yv * s * 0.55, e + Yv * s * 0.95, [(0, r * 0.26), (1, r * 0.1)], 8)


def line(points, steps=10):
    path = curve([V(q) for q in points], steps)

    def at(t):
        x = min(max(t, 0), 1) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        return path[i].lerp(path[i + 1], x - i), (path[i + 1] - path[i]).normalized()

    return at


def sized(sizes, t):
    x = min(max(t, 0), 1) * (len(sizes) - 1)
    i = min(int(x), len(sizes) - 2)
    return [a + (b - a) * (x - i) for a, b in zip(sizes[i], sizes[i + 1])]


def core(p, at, sizes, out, t0, t1, seed, sides=10, rings=14):
    """The core: a body of rough facets along a path."""
    rnd = random.Random(seed)
    made = []
    for i in range(rings + 1):
        t = t0 + (t1 - t0) * i / rings
        c, d = at(t)
        n = d.cross(Yv).normalized()
        n = n if n.dot(out) > 0 else -n
        a, b = sized(sizes, t)
        row = []
        for j in range(sides):
            w = TAU * (j + 0.5 * (i % 2)) / sides
            k = rnd.uniform(0.86, 1.12) * (0.6 if i in (0, rings) else 1)
            row.append(tuple(c + Yv * math.cos(w) * a * k + n * math.sin(w) * b * k))
        made.append(row)
    p.far.loft("Glow", FLAT, made)


def frame_thigh(p):
    """What every thigh of these three has: the bearing on the mech, the hip joint, the bone, two rams and two feed hoses."""
    spun(p.far, "Hardware", HIP, HIP + Xv * 3.6, [(0.13, 1.0), (0.13, 3.1), (0, 3.3), (0, 4.27), (0.25, 4.56), (0.4, 4.56), (0.5, 3.45), (1, 3.15)], 14)
    bolts(p, HIP + Xv * 0.45, Yv, -Zv, 2.3, 6, 0.34)
    spun(p.far, "Accent", HIP + Xv * 1.5, HIP + Xv * 2.19, [(0, 3.87), (0.5, 4.07), (1, 3.67)], 14)
    bolts(p, HIP + Xv * 2.15, Yv, Zv, 3.75, 6, 0.32)
    drum(p, HIP + Xv * 3.4, 2.7, 3.6)
    a, b = up(2.4), up(17.6)
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.1, -1.3, 1.1, 1.3, 0.4)] for z in (0, (b - a).length)])
    a, b = HIP + V((3.6, 0, -3.3)), KNEE + V((-2.2, 0, -3.5))
    for s in (-1, 1):
        ram(p, a + Yv * s * 1.3, b + Yv * s * 1.3, 0.8)
        hose(p, [HIP + V((3.0, s * 2.6, -1.8)), HIP + V((7.5, s * 3.0, -1.2)), HIP + V((11.5, s * 2.8, 1.8)), KNEE + V((-3.0, s * 2.4, -1.6))], 0.34, 3.0,
             lambda q: HIP + WAY * (q - HIP).dot(WAY) + Yv * q.y * 0.3)
    joint(p, a - Yv * 2.3, a + Yv * 2.3, 0.9)
    joint(p, b - Yv * 2.3, b + Yv * 2.3, 0.9)
    bar(p, HIP + V((3.4, 0, -1.2)), a, 0.75)
    bar(p, b, KNEE - WAY * 2.0, 0.75)
    for t in (0.33, 0.66):
        c = a.lerp(b, t)
        bar(p, c - Yv * 1.6, c + Yv * 1.6, 0.35, "Detail")
        bar(p, c, c + RISE * 2.8, 0.45)


def spar(p, a, b, ch="Secondary", slit="Glow"):
    """The spar on the inside of the bend: ribs with bronze caps, lit slits and grilles between them, a cable on each flank."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    back = d.cross(Yv).normalized()
    back = back if back.dot(FRONT) < 0 else -back
    n = int((b - a).length / 2.7)
    step = (b - a).length / n
    k = p.far

    def block(col, c, long, wide, high):
        rings = []
        for t, q in ((-long, 0.9), (long, 0.9)):
            o = c + d * t
            rings.append([tuple(o + Yv * wide * q * u + back * high * q * v) for u, v in ((-1, -0.7), (-1, 0.7), (0, 1), (1, 0.7), (1, -0.7), (0, -1))])
        k.loft(col, FLAT, rings)

    for i in range(n):
        c = a + d * step * (i + 0.5)
        block(ch, c, 0.5, 1.75, 1.7)
        block("Accent", c + back * 1.65, 0.35, 0.8, 0.3)
        if i < n - 1:
            m = c + d * step * 0.5
            f = face(m + back * 1.28, d, d.cross(back), back)
            k.slab("Hardware", f, [(-0.8, -0.95), (0.8, -0.95), (0.8, 0.95), (-0.8, 0.95)], 0.3, 0.0)
            col = slit if i % 2 == 0 else "Detail"
            k.slab(col, f @ Matrix.Translation((0, 0, 0.25)), [(-0.6, -0.4), (0.6, -0.4), (0.6, 0.4), (-0.6, 0.4)], 0.25, 0.0)
    for s in (-1, 1):
        side = Yv * s * 1.95
        pipe(k, "Detail", [a + d * 0.3 + side, b - d * 0.3 + side], 0.3, 4, 1)
        for i in range(n):
            c = a + d * step * (i + 0.5) + side
            spun(k, "Accent", c - d * 0.3, c + d * 0.3, [(0, 0.48), (1, 0.48)], 3)


def frame_shin(p, hub="Primary"):
    """What every shin of these three has on the inside of the bend: the knee joint, a frame, two rams and two hoses."""
    drum(p, KNEE, 2.6, 3.7, hub)
    a, b = KNEE + SHIN * 1.5, ANKLE - SHIN * 2.6
    p.far.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.2, -1.3, 1.2, 1.3, 0.4)] for z in (0, (b - a).length)])
    ram_a, ram_b = KNEE + V((-0.4, 0, -3.8)), KNEE.lerp(ANKLE, 0.66) + V((-2.6, 0, -1.6))
    for s in (-1, 1):
        ram(p, ram_a + Yv * s * 1.5, ram_b + Yv * s * 1.5, 0.75)
        end = KNEE.lerp(ANKLE, 0.78) + V((-1.2, s * 1.7, -0.6))
        hose(p, [KNEE + V((-2.5, s * 2.8, 1.2)), KNEE + V((0, s * 3.3, -5.5)), KNEE.lerp(ANKLE, 0.45) + V((-2.6, s * 2.7, -1.6)), end], 0.34, 2.9,
             lambda q: KNEE + SHIN * (q - KNEE).dot(SHIN) + Yv * q.y * 0.3)
        pipe(p.far, "Hardware", [end - V((0.3, 0, -0.4)), end, on(23.0, -1.0, s * 1.3)], 0.34, 5, 1)
    joint(p, ram_a - Yv * 2.5, ram_a + Yv * 2.5, 0.9)
    joint(p, ram_b - Yv * 2.5, ram_b + Yv * 2.5, 0.9)
    spar(p, a, b)
    bar(p, KNEE, ram_a, 0.8)
    bar(p, ram_b, KNEE.lerp(ANKLE, 0.7), 0.8)


def cuff(p, r, ch="Accent", t=23.0):
    """The wide collar above the ankle, with a lit seam and bolts."""
    a, b = on(t), on(t + 2.6)
    spun(p.far, ch, a, b, [(0, r * 0.86), (0.12, r), (0.34, r), (0.36, r * 0.86), (0.64, r * 0.86), (0.66, r), (0.88, r), (1, r * 0.86)], 12)
    spun(p.far, "Glow", a.lerp(b, 0.4), a.lerp(b, 0.6), [(0, r * 0.93), (1, r * 0.93)], 10)
    d = (b - a).normalized()
    u = Yv
    w = d.cross(u)
    for i in range(6):
        ang = TAU * (i + 0.5) / 6
        n = u * math.cos(ang) + w * math.sin(ang)
        rod(p, "Detail", a.lerp(b, 0.2) + n * r * 0.8, a.lerp(b, 0.2) + n * r * 1.12, 0.36, 3)
        rod(p, "Hardware", a.lerp(b, 0.36) + n * r * 0.93, a.lerp(b, 0.64) + n * r * 0.93, 0.3, 3)


def point(p, blade, flank, ridge, glow=True):
    """The ankle joint and the one sharp point: four blades around a dark spike."""
    drum(p, ANKLE, 2.0, 2.9, blade)
    spun(p, "Hardware", ANKLE - Yv * 0.5, ANKLE + Yv * 0.5, [(0, 0.5), (1, 0.5)], 6)
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    out = out if out.x > 0 else -out

    def at(t):
        return ANKLE.lerp(TIP, t)

    taper(p.far, "Hardware", [ANKLE, at(0.36), at(0.66), at(0.97)], [1.9, 1.95, 1.25, 0.12], 8)
    spun(p.far, "Glow" if glow else "Detail", at(0.22), at(0.34), [(0, 1.75), (1, 1.6)], 12)
    spun(p.far, "Accent", at(0.33), at(0.43), [(0, 1.9), (0.4, 2.15), (1, 1.75)], 12)
    for way, ch, wide in ((out, blade, 1.6), (-out, blade, 1.6), (Yv, flank, 1.35), (-Yv, flank, 1.35)):
        side = d.cross(way).normalized()
        rings = []
        for t, off, w, th in ((0.14, 1.7, 0.75, 0.5), (0.38, 2.35, 1.0, 0.65), (0.66, 1.45, 0.7, 0.45), (1.0, 0.05, 0.05, 0.05)):
            c = at(t) + way * off
            rings.append([tuple(c + side * wide * w * u + way * th * v_) for u, v_ in ((-1, 0), (-0.4, 0.7), (0, 1.0), (0.4, 0.7), (1, 0), (0, -0.8))])
        p.far.loft(ch, FLAT, rings)
        pipe(p.far, ridge, [at(0.16) + way * 2.25, at(0.4) + way * 3.0, at(0.66) + way * 1.9], 0.24, 4, 1)
        rivet_(p, at(0.28) + way * 2.6, way, 0.4, "Detail")
        rod(p, "Hardware", at(0.3) + way * 0.8, at(0.3) + way * 2.0, 0.55, 3)


# ---------------------------------------------------------------- the mammoth

# The cut of a bone plate: (across, up). Open underneath, so the ice shows.
CUT = [(-1.06, -0.3), (-1.0, 0.3), (-0.66, 0.82), (-0.2, 0.95), (0, 1.14), (0.2, 0.95), (0.66, 0.82), (1.0, 0.3), (1.06, -0.3), (0.82, -0.3), (0.56, 0.5), (-0.56, 0.5), (-0.82, -0.3)]


def bone_plate(p, at, sizes, out, t0, t1, grow=1.0, ch="Primary", saddle=True):
    """A broad old bone, flared at its lower edge, floating off the ice: a bronze lip, a hide saddle strapped on and rivets.
    Returns ways(t)."""

    def ways(t):
        c, d = at(t)
        n = d.cross(Yv).normalized()
        return c, d, n if n.dot(out) > 0 else -n

    def ring_(t, k):
        c, d, n = ways(t)
        a, b = sized(sizes, t)
        return [tuple(c + Yv * (x * a * grow * k) + n * (y * b * grow * k)) for x, y in CUT]

    span = t1 - t0
    p.far.loft(ch, FLAT, [ring_(t0 + span * u, k) for u, k in ((0, 0.82), (0.1, 0.95), (0.45, 1.0), (0.75, 1.08), (0.92, 1.2), (1.0, 1.14))])
    lip = [V(q) for q in ring_(t0 + span * 0.93, 1.215)[:9]]
    pipe(p.far, "Accent", lip, 0.24, 4, 1)

    def top(t, u, k):
        c, d, n = ways(t)
        a, b = sized(sizes, t)
        x = abs(u)
        y = 1.14 - 0.95 * x if x < 0.2 else (0.95 - 0.21 * (x - 0.2) / 0.46 if x < 0.66 else 0.82 - 1.5 * (x - 0.66))
        return c + Yv * u * a * grow * k + n * y * b * grow * k

    if saddle:
        rings = []
        for u_, k in ((0.14, 1.0), (0.4, 1.04), (0.66, 1.1)):
            t = t0 + span * u_
            c, d, n = ways(t)
            pts = [top(t, u, k) for u in (-0.55, -0.2, 0, 0.2, 0.55)]
            rings.append([tuple(q + n * 0.5) for q in pts] + [tuple(q - n * 0.3) for q in reversed(pts)])
        p.far.loft("Secondary", FLAT, rings)
        ridge = [top(t0 + span * u_, 0, k) + ways(t0 + span * u_)[2] * 0.55 for u_, k in ((0.14, 1.0), (0.4, 1.04), (0.66, 1.1))]
        pipe(p.far, "Accent", ridge, 0.34, 4, 1)
        for u in (-0.38, 0.38):
            for u_ in (0.24, 0.55):
                t = t0 + span * u_
                rivet_(p, top(t, u, 1.06) + ways(t)[2] * 0.5, ways(t)[2], 0.37, "Detail")
    for u in (-0.84, 0.84):
        for u_ in (0.3, 0.72):
            t = t0 + span * u_
            c, d, n = ways(t)
            rivet_(p, top(t, u, 1.04), n + Yv * u, 0.36)
    return ways


def crystal(p, root, way, long, r):
    root, way = V(root), V(way).normalized()
    taper(p.far, "Glow", [root - way * 0.6, root + way * long * 0.55, root + way * long], [r * 0.75, r, 0.06], 5)


def lock(p, root, way, long, r, curl):
    """A thick lock of the dark coat: it hangs out, down and curls at its end."""
    root, way, curl = V(root), V(way).normalized(), V(curl)
    pts = [root, root + way * long * 0.4 + curl * 0.5, root + way * long * 0.75 + curl * 0.35, root + way * long * 0.95 - curl * 0.5]
    taper(p.far, "Secondary", pts, [r * 0.8, r, r * 0.6, 0.08], 5)


def locks(p, at_, d, side, n=3):
    """A bronze bar with a shaggy tuft that hangs from it: long and short locks over each other."""
    rod(p, "Accent", at_ - d * 2.0, at_ + d * 2.0, 0.48, 5)
    for i, (t, long, out, r) in enumerate(((-1.35, 3.1, 0.55, 0.85), (-0.1, 4.6, 0.2, 1.05), (1.25, 3.6, 0.5, 0.9))):
        q = at_ + d * t
        lock(p, q, V((0.25 - 0.2 * i, side * out, -1)), long, r, d * (0.9 if i != 1 else -0.7) + Yv * side * 0.3)
        spun(p.trim, "Hardware", q - d * 0.35, q + d * 0.35, [(0, 0.68), (1, 0.68)], 8)


def clasps(p, at, sizes, out, t0, t1, count, plates):
    """Dark ribs across the ice on the inside of the bend, every few studs, with a bronze stud at each end, and two keels that
    join them."""
    keels = ([], [])
    for i in range(count):
        t = t0 + (t1 - t0) * i / (count - 1)
        c, d = at(t)
        n = d.cross(Yv).normalized()
        n = n if n.dot(out) > 0 else -n
        a, b = sized(sizes, t)

        def spot(w, k=1.1, c=c, n=n, a=a, b=b):
            return c + Yv * math.sin(w) * a * k - n * math.cos(w) * b * k

        under = any(lo - 0.02 <= t <= hi + 0.02 for lo, hi in plates)  # there the ends stop short, under the bone
        arc_ = [spot(w) for w in ((-1.1, -0.4, 0.4, 1.1) if under else (-1.9, -1.1, -0.4, 0.4, 1.1, 1.9))]
        pipe(p.far, "Hardware" if i % 2 else "Secondary", arc_, 0.46, 3, 1)
        for w, keel in zip((-0.95, 0.95), keels):
            keel.append(spot(w, 1.12))
        for q in () if under else (arc_[0], arc_[-1]):
            way = q - c
            rod(p, "Accent", q - way.normalized() * 0.5, q + way.normalized() * 0.55, 0.55, 3)
    for keel in keels:
        pipe(p.far, "Accent", keel, 0.3, 3, 1)


def thigh(p):
    frame_thigh(p)
    at = line([up(3.2, 0.8), up(8.0, 1.9), up(13.0, 1.9), up(17.6, 0.8)])
    sizes = [(2.8, 2.4), (4.4, 3.5), (4.3, 3.4), (2.7, 2.3)]
    core(p, at, sizes, RISE, 0.06, 0.94, 3, 8, 6)
    for i, (t0, t1, g) in enumerate(((0.0, 0.27, 0.98), (0.36, 0.63, 1.06), (0.72, 1.0, 1.0))):
        bone_plate(p, at, sizes, RISE, t0, t1, g)
    for i, t in enumerate((0.315, 0.675)):  # ice between the plates
        c, d = at(t)
        a, b = sized(sizes, t)
        for u, h, long in ((-0.55, 0.7, 2.4), (0.1, 0.95, 3.4), (0.6, 0.65, 2.0)):
            crystal(p, c + Yv * u * a + RISE * h * b * 0.8, RISE + Yv * u * 0.6 - WAY * 0.45, long, 0.7)
    for s in (-1, 1):
        # A shoulder bone on each flank, broad at the top and narrow below, held off the ice by two studs.
        c = up(9.4, -0.2, s * 5.1)
        f = face(c, WAY, RISE, Yv * s)
        flip = 1 if f.to_3x3().col[0].dot(WAY) > 0 else -1

        def turned_(o, k=1.0, flip=flip):
            q = [(x * k * flip, y * k) for x, y in o]
            return q if flip > 0 else list(reversed(q))

        blade = [(-4.6, 0.6), (-3.2, 2.5), (0.4, 2.7), (3.6, 1.8), (4.6, -0.2), (2.8, -1.1), (0.8, -1.3), (-1.4, -3.0), (-3.4, -2.4)]
        p.far.slab("Primary", f, turned_(blade), 0.8, 0.22)
        p.far.slab("Secondary", f @ Matrix.Translation((0, 0, 0.55)), turned_(blade, 0.55), 0.55, 0.14)
        pipe(p.far, "Accent", [f @ V((x * flip, y, 1.2)) for x, y in ((-2.6, 1.0), (0.2, 0.7), (2.4, 0.3))], 0.38, 4, 1)
        for x, y in ((-3.6, 0.8), (-2.6, -1.9), (0.4, 1.9), (3.3, 0.6)):
            rivet_(p, f @ V((x * flip, y, 0.8)), Yv * s, 0.42, "Detail")
        for x in (-2.0, 1.8):
            rod(p, "Hardware", up(9.4 + x, 0.2, s * 2.4), up(9.4 + x, 0.2, s * 5.2), 0.55)
        locks(p, up(9.0, -2.6, s * 5.4), WAY, s, 3)
        rod(p, "Hardware", up(9.0, -2.6, s * 3.0), up(9.0, -2.6, s * 5.4), 0.4)


def shin(p):
    frame_shin(p)
    at = line([on(-10.6, 3.2), on(-5.0, 4.5), on(4.0, 4.0), on(14.0, 2.4), on(23.2, 0.7)], 12)
    sizes = [(1.3, 1.1), (3.6, 2.8), (4.5, 3.4), (4.1, 3.1), (2.7, 2.2)]
    core(p, at, sizes, FRONT, 0.03, 0.99, 7, 8, 10)
    cuts = ((0.0, 0.13), (0.19, 0.35), (0.43, 0.6), (0.68, 0.84), (0.9, 0.99))
    for i, (t0, t1) in enumerate(cuts):
        bone_plate(p, at, sizes, FRONT, t0, t1, (1.05, 1.06, 1.05, 1.04, 1.0)[i], saddle=i in (1, 2, 3))
    for i, t in enumerate((0.16, 0.39, 0.64, 0.87)):  # ice grows out of every gap
        c, d = at(t)
        a, b = sized(sizes, t)
        n = d.cross(Yv).normalized()
        n = n if n.dot(FRONT) > 0 else -n
        for s in (-1, 1):
            crystal(p, c + Yv * s * a * 0.8 + n * b * 0.15, Yv * s + n * 0.35 - d * 0.55, 2.8 - 0.25 * i, 0.75)
            crystal(p, c + Yv * s * a * 0.45 + n * b * 0.65, n + Yv * s * 0.45 - d * 0.6, 2.0, 0.6)
    clasps(p, at, sizes, FRONT, 0.02, 0.97, 12, cuts)
    top, d = at(0.02)
    for way, long, r in (((-0.55, 0, 1), 3.2, 0.8), ((-1, 0.5, 0.45), 2.4, 0.65), ((-1, -0.5, 0.45), 2.4, 0.65)):
        crystal(p, top + V((0, way[1], 0)), way, long, r)
    for s in (-1, 1):
        # The tusk: from a bronze socket beside the knee, down close along the plates and hooked up a little at its end.
        pts = [on(1.2, 2.4, s * 4.6), on(6.0, 3.8, s * 6.8), on(13.0, 2.9, s * 6.6), on(19.0, 2.0, s * 5.4), on(22.8, 2.3, s * 4.6), on(23.6, 4.2, s * 3.7)]
        path, r = horn(p.far, "Primary", pts, [1.35, 1.45, 1.25, 0.95, 0.6, 0.1], 7, 3)
        lengths = [0.0]
        for a_, b_ in zip(path, path[1:]):
            lengths.append(lengths[-1] + (b_ - a_).length)
        def spot(x, lengths=lengths, path=path):  # the point of the tusk x studs from its root
            i = next((k for k in range(1, len(path)) if lengths[k] >= x), len(path) - 1) - 1
            return path[i] + (path[i + 1] - path[i]).normalized() * (x - lengths[i])

        def sleeve(ch, xs, lift, sides, lengths=lengths, r=r):  # lies round the tusk and bends with it
            thick = [(r(min(x / lengths[-1], 1)) + lift) / math.cos(math.pi / sides) for x in xs]
            taper(p.far, ch, [spot(x) for x in xs], thick, sides)

        long = lengths[-1]
        horned = long - 3.8  # from here to the tip the tusk is dark horn
        gone = 0.9
        while gone < horned - 1.6:  # a bronze band every few studs
            # the last one is wider, or the corners of the tusk cut it into tabs where the tusk hooks
            sleeve("Accent", (gone - 0.4, gone, gone + 0.4), 0.45 if gone + 3.0 >= horned - 1.6 else 0.22, 6)
            gone += 3.0
        sleeve("Accent", (horned - 0.45, horned, horned + 0.45), 0.34, 6)
        sleeve("Secondary", (horned, horned + 1.3, horned + 2.6, long + 0.15), 0.14, 7)
        for t, gap in ((0.36, 0.39), (0.62, 0.64)):  # two struts hold it to the ice, out of the gaps between the bells
            i = int(t * (len(path) - 1))
            q = path[i]
            a_ = at(gap)[0] + Yv * s * 2.0
            bar(p, a_, q, 0.48)
            rod(p, "Accent", a_.lerp(q, 0.66), a_.lerp(q, 0.84), 0.75, 5)
        spun(p.far, "Hardware", pts[0] - SHIN * 1.6, pts[0] + SHIN * 0.4, [(0, 1.3), (0.3, 1.9), (1, 1.75)], 10)
        rod(p, "Hardware", on(1.0, 0.6, s * 2.6), pts[0], 0.9)
        for t in (0.32, 0.56, 0.78):  # the shaggy coat under the plates
            c, d = at(t)
            a, b = sized(sizes, t)
            # the upper bell flares wide at its lip, so the first tuft hangs further out and lower
            q = c + Yv * s * (a + (2.0 if t == 0.32 else 1.0)) - FRONT * (2.0 if t == 0.32 else 1.0)
            locks(p, q, d, s, 3)
            rod(p, "Hardware", c + Yv * s * 1.0 - FRONT * (2.0 if t == 0.32 else 1.0), q, 0.45)
    cuff(p, 3.5)


def foot(p):
    point(p, "Primary", "Secondary", "Accent")
    for s in (-1, 1):  # two ice tusks of the ankle
        crystal(p, ANKLE + V((1.6, s * 2.4, 0.4)), (0.8, s * 0.5, 0.2), 2.2, 0.7)


def build():
    return make("ExtinctionQuadLeg", (thigh, shin, foot), PAINTS)
