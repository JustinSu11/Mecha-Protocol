"""War Elephant: a four-legged mech's leg with an armored elephant's head on its knee, the trunk down its blade and a red tusk
blade along each side.

The head, the fanned ears, the trunk and the plate armor follow the armored war elephants of India
(https://royalarmouries.org/collection, the elephant armour in Leeds). The leg follows the scorpion of the reference sheet (photo
by Paisley Scotland, CC BY) and the walkers of Generation Zero (https://store.steampowered.com/app/704270).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5)."""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#363441",  # dark shells
    Secondary="#8d8996",  # elephant gunmetal
    Red="#b32e1b",
    Accent="#b32e1b",
    Gold="#d8a23e",  # brass
    Ivory="#e6d9bc",
    Hardware="#141519",
    Detail="#6c737e",
    Glow="#ff5a14",
)
GLOW = "#ff5a14"
PLAIN = 8300
MESHES = {}
for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
    for channel, holds in (
        ("Primary", ("Primary",)), ("Secondary", ("Secondary", "Ivory")), ("Accent", ("Accent", "Red", "Gold")),
        ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
    ):
        MESHES[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)
HIP, KNEE, ANKLE, TIP = V((-20, 0, 0)), V((-2.1, 0, 7.9)), V((13.1, 0, -13.2)), V((14.9, 0, -21.5))
WAY = (KNEE - HIP).normalized()
RISE = V((-WAY.z, 0, WAY.x))
SHIN = (ANKLE - KNEE).normalized()


def fire(point):
    q = V(point)
    way = 0.55 + 0.55 * noise.noise(q * 0.55) + 0.35 * noise.noise(q * 1.4 + V((2.0, 7.1, 3.3)))
    return STEPS, way


STEPS = [(0.2, 0.01, 0.0), (0.55, 0.06, 0.0), (0.92, 0.2, 0.0), (1.0, 0.4, 0.02), (1.0, 0.75, 0.2)]
SHADES = {f"Glow.{cap}": lit(GLOW, fire) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- small pieces


def rivet_(p, at, way, r=0.3, ch="Gold"):
    at, way = V(at), V(way).normalized()
    spun(p.trim, ch, at - way * 0.2, at + way * r, [(0, r), (0.6, r), (0.8, r * 0.75), (1, r * 0.3)], 8)


def bar(p, a, b, r, ch="Detail"):
    """A rod with a collar and a nut at each end. Far away it is a closed six-sided tube at full thickness."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(p.trim, ch, a, b, [(0, r), (1, r)], 10)
    for e, s in ((a, 1), (b, -1)):
        spun(p.trim, "Hardware", e, e + d * s * r * 2.4, [(0, r * 1.5), (0.2, r * 1.85), (0.8, r * 1.85), (1, r * 1.25)], 8)
    spun(p.far, ch, a, b, [(0, r * 0.97), (1, r * 0.97)], 6)


def taper(p, ch, pts, radii, sides):
    """A closed horn with a ring at each point only, which costs few triangles."""
    pipe(p, ch, pts, lambda t: radii[round(t * (len(radii) - 1))], sides, 1)


def ram(p, a, b, r):
    a, b = V(a), V(b)
    d = b - a
    p.trim.piston(a, b, r)
    spun(p.far, "Hardware", a, a + d * 0.6, [(0, r * 0.95), (1, r * 0.95)], 6)
    spun(p.far, "Detail", a + d * 0.55, b, [(0, r * 0.55), (1, r * 0.55)], 6)


def joint(p, a, b, r):
    a, b = V(a), V(b)
    lug(p.trim, a, b, r)
    spun(p.far, "Hardware", a, b, [(0, r * 0.8), (0.12, r * 0.95), (0.88, r * 0.95), (1, r * 0.8)], 8)


def hose(p, pts, r, every=2.8, root=None, sides=4):
    """A braided hose, with a brass clamp every few studs. `root` gives the spot that a clamp's strut stands on."""
    braid(p.trim, pts, r, "Gold", "Hardware")
    a, b = V(pts[0]), V(pts[-1])  # the far tube ends inside the fittings, or their faces flicker
    short = [a + (V(pts[1]) - a).normalized() * 0.15, *pts[1:-1], b + (V(pts[-2]) - b).normalized() * 0.15]
    pipe(p.far, "Hardware", short, r, sides, 2)
    path = curve([V(q) for q in pts], 8)
    gone = every * 0.4
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.6:
            gone = 0
            d = (b - a).normalized()
            spun(p.far, "Gold", b - d * 0.35, b + d * 0.35, [(0, r * 1.7), (1, r * 1.7)], 4)
            if root:
                spun(p.far, "Detail", b, root(b), [(0, 0.26), (1, 0.26)], 3)


def bolts(p, at, u, v, r, n, size):
    """A ring of bolts. Far away each is a small closed block."""
    boltring(p.trim, at, u, v, r, n, size)
    at, u, v = V(at), V(u).normalized(), V(v).normalized()
    out = u.cross(v).normalized()
    for i in range(n):
        a = TAU * i / n
        q = at + u * math.cos(a) * r + v * math.sin(a) * r
        spun(p.far, "Detail", q - out * size * 0.9, q + out * size * 0.9, [(0, size * 0.9), (1, size * 0.9)], 4)


def rect(w, h):
    return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]


def grille(p, f, w, h):
    """A dark grille with three thick bars."""
    p.far.slab("Hardware", f, rect(w, h), 0.3, 0.0)
    for y in (-h * 0.29, 0.0, h * 0.29):
        p.far.slab("Detail", f @ Matrix.Translation((0, y, 0.25)), rect(w * 0.8, 0.34), 0.3, 0.0)


def drum(p, at, r, half):
    """A joint along y: a ribbed black barrel, a brass flange with bolts, a red hub and a burning eye. The far model gets a
    clean barrel of 10 sides with raised rings."""
    at = V(at)
    ribs = [(0, r * 0.72), (0.05, r), (0.2, r), (0.23, r * 0.84)]
    for i in range(5):
        t = 0.29 + 0.09 * i
        ribs += [(t, r * 0.84), (t + 0.01, r * 0.95), (t + 0.05, r * 0.95), (t + 0.06, r * 0.84)]
    ribs += [(0.77, r * 0.84), (0.8, r), (0.95, r), (1, r * 0.72)]
    spun(p.trim, "Hardware", at - Yv * half, at + Yv * half, ribs, 32)
    low = [(0, r * 0.7), (0.06, r * 0.97), (0.2, r * 0.97), (0.24, r * 0.8), (0.76, r * 0.8), (0.8, r * 0.97), (0.94, r * 0.97), (1, r * 0.7)]
    spun(p.far, "Hardware", at - Yv * half, at + Yv * half, low, 12 if r < 2.5 else 9)
    for s in (-1, 1):
        e = at + Yv * s * half
        spun(p.trim, "Gold", e - Yv * s * 0.2, e + Yv * s * 0.3, [(0, r * 0.86), (0.6, r * 0.86), (1, r * 0.74)], 32)
        spun(p.far, "Gold", e - Yv * s * 0.2, e + Yv * s * 0.29, [(0, r * 0.85), (1, r * 0.8)], 9)
        boltring(p.trim, e + Yv * s * 0.28, Xv, Zv * -s, r * 0.68, 8, r * 0.1, 0.2, "Detail")
        spun(p.trim, "Red", e + Yv * s * 0.2, e + Yv * s * 0.7, [(0, r * 0.48), (0.6, r * 0.5), (1, r * 0.4), (0.9, r * 0.28)], 24)
        spun(p.far, "Red", e + Yv * s * 0.2, e + Yv * s * 0.69, [(0, r * 0.49), (1, r * 0.42)], 6)
        spun(p.trim, "Glow", e + Yv * s * 0.3, e + Yv * s * 0.85, [(0, r * 0.28), (0.6, r * 0.22), (1, r * 0.06)], 14)
        spun(p.far, "Glow", e + Yv * s * 0.3, e + Yv * s * 0.85, [(0, r * 0.28), (1, r * 0.1)], 6)


def spike(p, root, way, long, r, ch="Gold", bend=(0, 0, 0)):
    root, way, bend = V(root), V(way).normalized(), V(bend)
    spun(p, "Hardware", root - way * r * 0.3, root + way * r * 0.6, [(0, r * 1.35), (0.7, r * 1.35), (1, r)], 8)
    taper(p, ch, [root, root + way * long * 0.55, root + way * long + bend * long], [r, r * 0.65, 0.08], 6)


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


# The cut of a shell: (across, up). A sharp keel with sloped cheeks.
CUT = [(-1.0, -0.45), (-1.0, 0.2), (-0.72, 0.72), (-0.22, 0.9), (0, 1.0), (0.22, 0.9), (0.72, 0.72), (1.0, 0.2), (1.0, -0.45), (0.6, -0.62), (-0.6, -0.62)]


def armor(p, ch, at, sizes, out, t0, t1, grow=1.0, lift=0.0, lip=True, rim="Gold"):
    """One shell of war armor along a path from t0 to t1, flared at its lower edge, with a brass lip and rivets there. Returns
    place(t, u): the point on it and the way out of it, u from -1 to 1 across."""
    out = V(out)

    def ways(t):
        c, d = at(t)
        n = d.cross(Yv).normalized()
        return c, d, n if n.dot(out) > 0 else -n

    def ring_(t, k):
        c, d, n = ways(t)
        a, b = sized(sizes, t)
        return [tuple(c + n * lift + Yv * (x * a * grow * k) + n * (y * b * grow * k)) for x, y in CUT]

    span = t1 - t0
    ts = [(t0, 0.86), (t0 + span * 0.07, 1.0), *((t0 + span * (0.07 + 0.83 * i / 6), 1.0 + 0.04 * i / 6) for i in range(1, 7)), (t1 - span * 0.03, 1.12), (t1, 1.08)]
    p.loft(ch, FLAT, [ring_(t, k) for t, k in ts])

    def place(t, u):
        c, d, n = ways(t)
        a, b = sized(sizes, t)
        x = abs(u)
        y = 1.0 - 0.28 * x / 0.72 if x <= 0.72 else 0.72 - 0.52 * (x - 0.72) / 0.28
        if x < 0.22:
            y = 1.0 - 0.45 * x
        k = grow * 1.03
        return c + n * lift + Yv * (u * a * k) + n * (y * b * k), (n * (1 - x * 0.5) + Yv * u).normalized()

    if lip:
        pts = [V(q) for q in ring_(t1 - span * 0.035, 1.13)[:9]]
        pipe(p, rim, pts, 0.24, 7, 1)
        for u in (-0.6, 0.0, 0.6):
            q, n = place(t1 - span * 0.16, u)
            rivet_(p, q + n * 0.05, n, 0.34)
    return place


# ---------------------------------------------------------------- thigh


def thigh(p):
    # The black bearing on the mech, and the hip joint.
    spun(p.trim, "Hardware", HIP, HIP + Xv * 3.6, [(0.13, 1.0), (0.13, 3.1), (0, 3.3), (0, 4.3), (0.25, 4.6), (0.4, 4.6), (0.5, 3.5), (1, 3.2)], 32)
    spun(p.far, "Hardware", HIP, HIP + Xv * 3.6, [(0.13, 1.0), (0.13, 3.1), (0, 3.3), (0, 4.27), (0.25, 4.56), (0.4, 4.56), (0.5, 3.45), (1, 3.15)], 14)
    bolts(p, HIP + Xv * 0.45, Yv, -Zv, 2.3, 8, 0.32)
    spun(p, "Hardware", HIP + Xv * 0.05, HIP + Xv * 0.55, [(0, 1.15), (0.5, 1.35), (1, 1.35)], 8)
    spun(p.trim, "Gold", HIP + Xv * 1.5, HIP + Xv * 2.2, [(0, 3.9), (0.5, 4.1), (1, 3.7)], 32)
    spun(p.far, "Gold", HIP + Xv * 1.5, HIP + Xv * 2.19, [(0, 3.87), (0.5, 4.07), (1, 3.67)], 14)
    bolts(p, HIP + Xv * 2.15, Yv, Zv, 3.75, 10, 0.3)
    drum(p, HIP + Xv * 3.4, 2.7, 3.6)

    a, b = HIP + WAY * 2.4, KNEE - WAY * 2.0
    p.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.1, -1.3, 1.1, 1.3, 0.4)] for z in (0, (b - a).length)])
    at = line([HIP + WAY * 2.4 + RISE * 0.9, HIP + WAY * 8.0 + RISE * 1.7, HIP + WAY * 13.0 + RISE * 1.5, KNEE - WAY * 2.2 + RISE * 0.5])
    sizes = [(3.0, 2.7), (4.3, 3.9), (3.9, 3.5), (2.5, 2.3)]
    armor(p, "Glow", at, sizes, RISE, 0.04, 0.96, 0.76, lip=False)
    # Three dark shells over each other with burning seams between them.
    places = [armor(p, "Primary", at, sizes, RISE, t0, t1, g) for t0, t1, g in ((0.0, 0.3, 0.98), (0.35, 0.66, 1.04), (0.71, 1.0, 0.98))]
    for i, (place, t0) in enumerate(zip(places, (0.0, 0.35, 0.71))):
        # A brass keel with a row of spikes: the ridge of a war saddle.
        keel = [place(t0 + 0.02 + 0.062 * k, 0)[0] for k in range(5)]
        pipe(p, "Gold", keel, 0.32, 5, 1)
        q, n = place(t0 + 0.13, 0)
        spike(p.far, q, n - WAY * 0.4, 2.3 - 0.3 * abs(i - 1), 0.6, "Ivory")
        for s in (-1, 1):  # raised side plates with slits of fire
            q, n = place(t0 + 0.14, s * 0.62)
            f = face(q - n * 0.1, WAY, n.cross(WAY), n)
            p.slab("Secondary", f, box(-1.8, -1.05, 1.8, 1.05, 0.45), 0.45, 0.14)
            for u in (-0.65, 0.65):
                p.slab("Glow", f @ Matrix.Translation((u, 0, 0.4)), [(-0.42, -0.7), (0.1, -0.7), (0.42, 0.7), (-0.1, 0.7)], 0.12, 0.03)
    # The caparison: a red cloth of plates that hangs down each flank from the saddle, with brass scales along its hem.
    for s in (-1, 1):
        f = face(HIP + WAY * 9.4 + RISE * 0.3 + Yv * s * 4.35, WAY, RISE, Yv * s)
        sign = 1 if f.to_3x3().col[0].dot(WAY) > 0 else -1
        def pts(o, sign=sign):
            q = [(x * sign, y) for x, y in o]
            return q if sign > 0 else list(reversed(q))
        cloth = pts([(-4.4, 1.6), (-3.8, -2.1), (-1.9, -3.2), (0, -2.4), (1.9, -3.4), (3.8, -2.0), (4.4, 1.8), (0, 2.6)])
        p.slab("Red", f, cloth, 0.55, 0.14)
        p.band("Gold", f, cloth, 0.12, 0.52, 0.55, 0.18)
        for x, y in ((-2.7, -2.75), (-0.9, -2.85), (0.9, -2.9), (2.8, -2.85)):
            p.slab("Gold", f @ Matrix.Translation((x * sign, y, 0.2)), [(-0.55, 0.6), (-0.35, -0.3), (0, -0.85), (0.35, -0.3), (0.55, 0.6)], 0.4, 0.1)
        # A round boss with a burning eye in the middle of the cloth.
        o, out = f @ V((0, -0.2, 0.55)), Yv * s
        spun(p, "Hardware", o - out * 0.2, o + out * 0.4, [(0, 1.7), (0.7, 1.7), (1, 1.4)], 20)
        spun(p, "Gold", o + out * 0.3, o + out * 0.75, [(0, 1.25), (0.6, 1.25), (1, 0.8), (0.8, 0.6)], 20)
        spun(p, "Glow", o + out * 0.5, o + out * 0.95, [(0, 0.62), (0.7, 0.5), (1, 0.15)], 12)
        for x in (-2.8, 2.8):
            p.trim.bolt(f, x, 0.4, 0.55, 0.45, "Gold")
    # The ram under the thigh, with its bracket, and two feed hoses.
    a, b = HIP + V((3.6, 0, -3.3)), KNEE + V((-2.2, 0, -3.5))
    for s in (-1, 1):
        ram(p, a + Yv * s * 1.3, b + Yv * s * 1.3, 0.8)
        hose(p, [HIP + V((3.0, s * 2.6, -1.8)), HIP + V((7.5, s * 3.0, -1.2)), HIP + V((11.5, s * 2.8, 1.8)), KNEE + V((-3.0, s * 2.4, -1.6))], 0.34, 3.0,
             lambda q: HIP + WAY * (q - HIP).dot(WAY) + Yv * q.y * 0.3)
    joint(p, a - Yv * 2.3, a + Yv * 2.3, 0.9)
    joint(p, b - Yv * 2.3, b + Yv * 2.3, 0.9)
    bar(p, HIP + V((3.4, 0, -1.2)), a, 0.75, "Hardware")
    bar(p, b, KNEE - WAY * 2.0, 0.75, "Hardware")
    for t in (0.33, 0.66):
        c = a.lerp(b, t)
        bar(p, c - Yv * 1.6, c + Yv * 1.6, 0.35, "Detail")
        bar(p, c, c + RISE * 2.6, 0.45, "Hardware")


# ---------------------------------------------------------------- shin: the head, the trunk, the tusks


BLADE = [(-8.2, 0, 18.3), (-1.1, 0, 12.9), (5.6, 0, 2.9), (12.0, 0, -10.0)]
SIZES = [(1.0, 0.9), (2.6, 2.4), (3.6, 3.3), (3.5, 3.2), (3.0, 2.8), (2.5, 2.5)]
OUT = V((1, 0, 0.6)).normalized()


def head(p):
    """An armored elephant's head over the knee. It is drawn flat: x sideways, y out of the face, z up to the brow."""
    # (z, half width, front, back)
    skull_ = [(5.6, 1.5, 1.4, -0.9), (5.0, 3.0, 2.3, -1.4), (3.4, 4.1, 2.9, -1.6), (1.4, 4.2, 2.6, -1.6), (-0.6, 3.3, 2.7, -1.4),
              (-2.6, 2.6, 2.8, -1.2), (-4.2, 1.9, 2.6, -0.8), (-5.0, 1.3, 2.3, -0.4)]
    rings = []
    for z, w, f, b in skull_:
        h = f - b
        rings.append([(-w, b, z), (-w, b + h * 0.5, z), (-w * 0.78, b + h * 0.82, z), (-w * 0.42, f + 0.1, z), (0, f - 0.25, z),
                      (w * 0.42, f + 0.1, z), (w * 0.78, b + h * 0.82, z), (w, b + h * 0.5, z), (w, b, z), (0, b - 0.3, z)])
    p.far.loft("Secondary", FLAT, rings)
    # The war mask: a dark forehead plate with a brass edge and a burning jewel.
    mask = [(0, -3.2), (1.35, -1.4), (2.6, 1.6), (2.2, 4.4), (0, 5.4), (-2.2, 4.4), (-2.6, 1.6), (-1.35, -1.4)]
    f = face((0, 2.55, 0), X, Z, Y)
    p.far.slab("Primary", f, mask, 0.8, 0.22)
    p.far.band("Gold", f, mask, 0.1, 0.5, 0.8, 0.2)
    spun(p.far, "Gold", (0, 3.0, 2.3), (0, 3.85, 2.3), [(0, 1.35), (0.6, 1.3), (1, 0.95), (0.75, 0.75)], 8)
    spun(p.far, "Glow", (0, 3.3, 2.3), (0, 4.05, 2.3), [(0, 0.8), (0.6, 0.65), (1, 0.15)], 8)
    for x, z in ((-1.4, 4.1), (1.4, 4.1), (0, -1.7), (0, 0.2)):
        rivet_(p, (x, 3.35, z), Yv, 0.36)
    for x, long in ((0, 1.7), (-1.6, 1.4), (1.6, 1.4)):  # a crown of spikes
        spike(p.far, (x, 1.0, 5.3 - abs(x) * 0.25), (x * 0.25, 0.35, 1), long, 0.55, "Gold")
    for s in (-1, 1):
        # Eyes under heavy brows.
        e = V((s * 3.15, 2.5, 0.9))
        out = V((s * 0.6, 0.8, 0)).normalized()
        spun(p.far, "Hardware", e - out * 0.5, e + out * 0.35, [(0, 0.95), (1, 0.85)], 10)
        spun(p.far, "Glow", e + out * 0.2, e + out * 0.7, [(0, 0.6), (0.7, 0.45), (1, 0.15)], 8)
        p.horn("Primary", [(s * 2.2, 3.2, 1.9), (s * 3.4, 3.0, 2.2), (s * 4.3, 1.8, 1.4)], [0.55, 0.7, 0.4], 8)
        # The ears: great fans that sweep out and back, gunmetal with a red inside, ribbed with brass.
        root = V((s * 3.7, 0.2, 1.2))
        side = V((s * 0.45, -0.89, 0)).normalized()
        front = V((s * 0.89, 0.45, 0)).normalized()
        g = face(root, side, Z, front)
        flip = 1 if g.to_3x3().col[0].dot(side) > 0 else -1

        def turned_(o, k=1.0, cx=2.4, cy=-0.3, flip=flip):
            q = [((cx + (x - cx) * k) * flip, cy + (y - cy) * k) for x, y in o]
            return q if flip > 0 else list(reversed(q))

        ear = [(0, 2.8), (1.3, 4.5), (3.1, 5.0), (4.9, 4.1), (5.9, 2.3), (5.8, 0.2), (4.9, -1.2), (4.4, -3.0), (3.3, -4.9),
               (2.2, -5.5), (1.6, -3.9), (0, -2.4)]
        p.far.slab("Secondary", g, turned_(ear), 0.55, 0.16)
        p.far.band("Gold", g, turned_(ear), 0.05, 0.45, 0.55, 0.22)
        # On both faces: the fold of the ear, a red war cloth in it, and two brass-studded straps across.
        for z0, way in ((0.55, 1), (0.0, -1)):
            m = g @ Matrix.Translation((0, 0, z0)) @ Matrix.Diagonal((1, 1, way, 1))
            p.trim.band("Secondary", m, turned_(ear, 0.76), 0.0, 0.6, 0.0, 0.42)
            p.far.slab("Red", m, turned_(ear, 0.56, 2.2, 0.2), 0.34, 0.1)
            p.far.band("Gold", m, turned_(ear, 0.56, 2.2, 0.2), 0.05, 0.4, 0.34, 0.16)
            for y, x0, x1 in ((1.9, 0.5, 5.2), (-1.0, 0.4, 4.9)):
                pts = [g @ V((x * flip, y - 0.25 * (x - x0), z0 + way * 0.62)) for x in (x0, (x0 + x1) / 2, x1)]
                pipe(p.far, "Primary", pts, 0.36, 5, 1)
                for x in (x0 + 0.5, (x0 + x1) / 2, x1 - 0.5):
                    rivet_(p, g @ V((x * flip, y - 0.25 * (x - x0), z0 + way * 0.9)), front * way, 0.34)
        spun(p, "Hardware", root - side * 0.6, root + side * 0.6, [(0, 0.8), (0.3, 1.0), (0.7, 1.0), (1, 0.8)], 12)


def spar(p, a, b):
    """What the spar on the inside of the bend carries, so that no stretch of it is bare: ribs with brass caps, burning slits and
    grilles between them on its back, and a cable along each flank."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    back = d.cross(Yv).normalized()
    back = back if back.dot(OUT) < 0 else -back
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
        block("Secondary", c, 0.5, 1.75, 1.7)
        block("Gold", c + back * 1.65, 0.35, 0.8, 0.3)
        m = c + d * step * 0.5
        if i < n - 1:
            f = face(m + back * 1.28, d, d.cross(back), back)
            if i % 2:
                grille(p, f, step - 1.1, 1.9)
            else:
                k.slab("Hardware", f, rect(1.6, 1.9), 0.25, 0.0)
                k.slab("Glow", f @ Matrix.Translation((0, 0, 0.2)), rect(1.2, 0.84), 0.2, 0.0)
    for s in (-1, 1):
        side = Yv * s * 1.95
        pipe(k, "Red", [a + d * 0.3 + side * 0.8, a + d * step * 0.5 + side, b - d * step * 0.5 + side, b - d * 0.3 + side * 0.8], 0.3, 4, 1)
        for i in range(n):  # a brass clamp holds it on every rib
            c = a + d * step * (i + 0.5) + side
            spun(k, "Gold", c - d * 0.3, c + d * 0.3, [(0, 0.48), (1, 0.48)], 4)


def shin(p):
    at = line(BLADE, 14)
    drum(p, KNEE, 2.6, 3.7)
    # The frame and the ram on the inside of the bend.
    a, b = KNEE + SHIN * 1.5, ANKLE - SHIN * 2.6
    p.loft("Hardware", along(a, b, (0, 1, 0)), [[(x, y, z) for x, y in box(-1.2, -1.3, 1.2, 1.3, 0.4)] for z in (0, (b - a).length)])
    ram_a, ram_b = KNEE + V((-0.4, 0, -3.8)), KNEE.lerp(ANKLE, 0.66) + V((-2.6, 0, -1.6))
    for s in (-1, 1):
        ram(p, ram_a + Yv * s * 1.5, ram_b + Yv * s * 1.5, 0.75)
        hose(p, [KNEE + V((-2.2, s * 2.8, 1.4)), KNEE + V((0, s * 3.3, -5.5)), KNEE.lerp(ANKLE, 0.45) + V((-2.6, s * 2.7, -1.6)), KNEE.lerp(ANKLE, 0.78) + V((-1.2, s * 1.7, -0.6))], 0.34, 2.9,
             lambda q: KNEE + SHIN * (q - KNEE).dot(SHIN) + Yv * q.y * 0.3, 6)
        end = KNEE.lerp(ANKLE, 0.78) + V((-1.2, s * 1.7, -0.6))
        pipe(p.far, "Hardware", [end - V((0.3, 0, -0.4)), end, V((11.0, s * 1.4, -9.9))], 0.34, 6, 1)
    joint(p, ram_a - Yv * 2.5, ram_a + Yv * 2.5, 0.9)
    joint(p, ram_b - Yv * 2.5, ram_b + Yv * 2.5, 0.9)
    spar(p, a, b)
    bar(p, KNEE, ram_a, 0.8, "Hardware")
    bar(p, ram_b, KNEE.lerp(ANKLE, 0.7), 0.8, "Hardware")
    for t in (0.36, 0.52):
        c = KNEE.lerp(ANKLE, t)
        bar(p, c, c + OUT * 2.4, 0.55, "Hardware")

    # The blade: a burning core under dark shells.
    armor(p, "Glow", at, SIZES, OUT, 0.03, 0.97, 0.78, lip=False)
    cuts = ((0.0, 0.14), (0.165, 0.33), (0.355, 0.57), (0.605, 0.705), (0.74, 0.845), (0.88, 1.0))
    places = [armor(p, "Primary", at, SIZES, OUT, t0, t1, 1.0, lip=i != 0) for i, (t0, t1) in enumerate(cuts)]
    # The crest at the top: a hooked spine of armor that curls back toward the mech.
    top, _ = at(0.02)
    p.horn("Primary", [top + V((0.6, 0, -0.2)), top + V((-1.0, 0, 1.6)), top + V((-2.8, 0, 2.3)), top + V((-4.4, 0, 1.4))], [1.1, 0.95, 0.6, 0.08], 8, 0.7, (0, 1, 0))
    for i, t in enumerate((0.07, 0.16, 0.26)):
        q, n = places[0 if t < 0.14 else 1](t, 0)
        spike(p.far, q - n * 0.1, n + V((-0.5, 0, 0.3)), 1.9 + 0.5 * i, 0.55, "Gold")
    # Vents and plates on the flanks of every shell, so no wall stays bare.
    for i, (t0, t1) in enumerate(cuts[1:], 1):
        tm = (t0 + t1) / 2 - 0.008
        c, d = at(tm)
        wide, high = sized(SIZES, tm)
        for s in (-1, 1):
            f = face(c + Yv * s * wide * 1.01, d, d.cross(Yv), Yv * s)
            if i % 2:
                grille(p, f, min(2.9, (t1 - t0) * 30), 2.1)
            else:
                p.slab("Secondary", f, box(-1.35, -1.0, 1.35, 1.0, 0.45), 0.4, 0.12)
                for u in (-0.75, 0.75):
                    p.trim.bolt(f, u, 0, 0.4, 0.3, "Gold")

    # The trunk: rings of armor down the outer face, curling out at its end, with a burning seam under each.
    c, d = at(0.34)
    start = c + OUT * 4.6
    trunk = line([start + V((-0.9, 0, 1.4)), at(0.48)[0] + OUT * 4.6, at(0.66)[0] + OUT * 3.9, at(0.82)[0] + OUT * 3.3, at(0.9)[0] + OUT * 3.8, at(0.9)[0] + OUT * 5.6], 8)
    tsizes = [(2.4, 1.8), (1.95, 1.5), (1.5, 1.2), (1.15, 1.0), (0.85, 0.75)]
    for i in range(10):
        t0 = i / 10
        armor(p, "Secondary", trunk, tsizes, OUT, t0, t0 + 0.084, 1.0, lip=False)
        q, dd = trunk(t0 + 0.05)
        a_, b_ = sized(tsizes, t0 + 0.05)
        n = dd.cross(Yv).normalized()
        n = n if n.dot(OUT) > 0 else -n
        if i % 3 == 1:  # a brass war ring around the trunk
            pipe(p, "Gold", [q + Yv * (x * a_ * 1.06) + n * (y * b_ * 1.08) for x, y in CUT[:9]], 0.26, 4, 1)
        else:
            rivet_(p, q + n * b_ * 1.02, n, 0.36)
    pipe(p, "Glow", [trunk(i / 12)[0] for i in range(13)], lambda t: 1.0 - 0.55 * t, 6, 1)
    end, dd = trunk(1.0)
    spun(p.far, "Gold", end - dd * 0.6, end + dd * 0.4, [(0, 0.95), (0.3, 1.15), (0.7, 1.15), (1, 0.8)], 8)
    for s in (-1, 1):  # mounts that hold the trunk off the blade
        for t in (0.5, 0.72):
            bar(p, at(t)[0] + Yv * s * 0.8 + OUT * 1.5, at(t)[0] + Yv * s * 0.8 + OUT * 3.4, 0.4, "Hardware")

    # The head over the knee, looking out along the blade.
    centre, d = at(0.355)
    n = d.cross(Yv).normalized()
    n = n if n.dot(OUT) > 0 else -n
    up = -d
    right = n.cross(up)
    place = Matrix((right, n, up)).transposed().to_4x4()
    place.translation = centre + n * 2.7
    grow = place @ Matrix.Diagonal((1.14, 1.2, 1.14, 1))
    with p.placed(grow), p.far.placed(grow), p.trim.placed(grow):
        head(p)

    # The tusks: a red blade down each side, from the cheeks to a point, edged with brass and banded.
    for s in (-1, 1):
        c0, _ = at(0.4)
        tusk = line([c0 + Yv * s * 3.0 + OUT * 3.4, at(0.53)[0] + Yv * s * 5.3 + OUT * 2.8, at(0.72)[0] + Yv * s * 5.5 + OUT * 2.0, at(0.9)[0] + Yv * s * 5.0 + OUT * 3.0,
                     at(0.96)[0] + Yv * s * 4.2 + OUT * 6.0], 8)
        rings, edge = [], []
        for i in range(9):
            t = i / 8
            q, dd = tusk(t)
            n = dd.cross(Yv).normalized()
            n = n if n.dot(OUT) > 0 else -n
            w = 1.55 * (1 - t**2.2) + 0.06
            th = 0.6 * (1 - 0.8 * t) + 0.05
            rings.append([tuple(q + n * u * w + Yv * v_ * th) for u, v_ in ((1, 0), (0.45, 1), (-0.7, 1), (-1, 0.45), (-1, -0.45), (-0.7, -1), (0.45, -1))])
            edge.append((q + n * w, q + Yv * s * (th + 0.03)))
        p.far.loft("Red", FLAT, rings)
        pipe(p.far, "Gold", [e for e, _ in edge], lambda t: 0.27 * (1 - t) + 0.17, 5, 1)
        pipe(p.far, "Gold", [e for _, e in edge[:8]], lambda t: 0.08 * (1 - t) + 0.17, 4, 1)
        for t, r in ((0.05, 1.55), (0.34, 1.25), (0.6, 1.0)):
            q, dd = tusk(t)
            spun(p.far, "Gold", q - dd * 0.45, q + dd * 0.45, [(0, r), (1, r)], 8)
            bar(p, at(0.36 + t * 0.56)[0] + Yv * s * 1.6, q, 0.4, "Hardware")

    # The cuff above the ankle: an elephant's anklet of war, with spikes around it.
    down = V((0.36, 0, -1)).normalized()
    c = V((11.5, 0, -8.8))
    spun(p.far, "Red", c, c + down * 2.4, [(0, 3.0), (0.12, 3.55), (0.85, 3.55), (1, 3.0)], 12)
    for t in (0.12, 0.85):
        spun(p.far, "Gold", c + down * (2.4 * t - 0.25), c + down * (2.4 * t + 0.25), [(0, 3.7), (1, 3.7)], 12)
    u = down.orthogonal().normalized()
    w = down.cross(u)
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        r = u * math.cos(a) + w * math.sin(a)
        root, way = c + down * 1.2 + r * 3.35, (r - down * 0.2).normalized()
        taper(p.far, "Ivory", [root, root + way * 0.8, root + way * 1.5], [0.5, 0.36, 0.08], 4)


# ---------------------------------------------------------------- foot


def foot(p):
    drum(p, ANKLE, 2.0, 2.9)
    # A core inside the drum. It gives the far model something else than the ribs to hold in this mesh, so they are left out.
    spun(p, "Hardware", ANKLE - Yv * 0.5, ANKLE + Yv * 0.5, [(0, 0.5), (1, 0.5)], 6)
    d = (TIP - ANKLE).normalized()
    out = V((-d.z, 0, d.x))
    out = out if out.x > 0 else -out

    def on(t):
        return ANKLE.lerp(TIP, t)

    taper(p.far, "Hardware", [ANKLE, on(0.36), on(0.66), on(0.97)], [1.9, 1.95, 1.25, 0.12], 8)
    # A burning collar, then the one sharp point: four dark blades around it, red on the flanks.
    spun(p, "Glow", on(0.22), on(0.34), [(0, 1.75), (1, 1.6)], 16)
    spun(p, "Gold", on(0.33), on(0.42), [(0, 1.9), (0.4, 2.15), (1, 1.75)], 20)
    for way, ch, wide, long in ((out, "Primary", 1.6, 1.0), (-out, "Primary", 1.6, 1.0), (Yv, "Red", 1.35, 1.0), (-Yv, "Red", 1.35, 1.0)):
        side = d.cross(way).normalized()
        rings = []
        for t, off, w, th in ((0.14, 1.7, 0.75, 0.5), (0.38, 2.35, 1.0, 0.65), (0.66, 1.45, 0.7, 0.45), (long, 0.05, 0.05, 0.05)):
            c = on(t) + way * off * (1 - 0.0)
            rings.append([tuple(c + side * wide * w * u + way * th * v_) for u, v_ in ((-1, 0), (-0.4, 0.7), (0, 1.0), (0.4, 0.7), (1, 0), (0, -0.8))])
        p.far.loft(ch, FLAT, rings)
        ridge = [on(0.16) + way * 2.25, on(0.4) + way * 3.0, on(0.66) + way * 1.9]
        pipe(p, "Gold", ridge, 0.22, 7, 1)
        rivet_(p, on(0.28) + way * 2.5, way, 0.36)
    # Three toe nails of brass on each flank of the ankle, as an elephant has.
    for s in (-1, 1):
        for i, a in enumerate((-0.9, 0.0, 0.9)):
            way = (out * math.sin(a) + d * math.cos(a)).normalized()
            q = ANKLE + way * 2.4 + Yv * s * 2.5
            p.horn("Ivory", [q - way * 0.5, q + way * 0.4, q + way * 1.5 - Yv * s * 0.5], [0.8, 0.7, 0.08], 8, 0.7)


def build():
    b = Remake("WarlordQuadLeg", (40, 18, 43), PAINTS, MESHES)
    b.shine = dict(Primary=(0.55, 0.4), Secondary=(0.6, 0.42), Red=(0.45, 0.35), Gold=(0.85, 0.28), Ivory=(0.0, 0.55), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        p = b.node(name)
        p.far = b.node(f"keep{name}", soft=0)  # clean closed shapes that the far model keeps as they are
        p.trim = b.node(f"trim{name}", ornament=True)  # only close up
        make(p)
    return b
