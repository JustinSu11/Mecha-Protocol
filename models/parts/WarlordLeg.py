"""Conqueror Leg: a war eagle's leg in oxblood lacquer over black, a burning-eyed eagle head on its knee and gold wing blades.

Laced lacquer lames after Japanese armor (https://www.metmuseum.org/art/collection/search?q=samurai+armor), the eagle's hooked
bill and talons (https://en.wikipedia.org/wiki/Golden_eagle). The bent mech leg follows the digitigrade legs of Phantom Brigade
(https://store.steampowered.com/app/553540), MechWarrior 5 (https://store.steampowered.com/app/784080) and MechWarrior Online
(https://store.steampowered.com/app/342200). y is forward, z is up. Joints: hip (0,0,25), knee (0,2.6,1), ankle (0,-2.6,-18),
sole z = -25."""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#86222a",  # oxblood lacquer
    Secondary="#2b262d",  # black lacquer
    Accent="#d4a043",  # gold
    Hardware="#141519",
    Detail="#717884",
    Glow="#ff782d",
)
GLOW = "#ff782d"
PLAIN = 10500


def meshes():
    out = {}
    for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
        for channel, holds in (
            ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent", "Gold", "Ivory")),
            ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
        ):
            out[f"{channel}.{cap}"] = [(f"keep{node}", holds), (f"trim{node}", holds), (node, holds)]
    return out


MESHES = meshes()

V = Vector
Xv, Yv, Zv = V(X), V(Y), V(Z)


def fire(point):
    q = V(point)
    way = 0.5 + 0.55 * noise.noise(q * 0.5) + 0.35 * noise.noise(q * 1.3 + V((2.0, 7.1, 3.3)))
    return STEPS, way


STEPS = [(0.2, 0.02, 0.0), (0.55, 0.1, 0.0), (0.92, 0.28, 0.0), (1.0, 0.5, 0.05), (1.0, 0.8, 0.25)]
SHADES = {f"Glow.{cap}": lit(GLOW, fire) for cap in ("Thigh", "Shin", "Foot")}


# ---------------------------------------------------------------- pieces that the three designs share
# `p` is a Leg piece: p.far holds the clean low shapes that every mech carries, p.trim what only shows close up.


class Piece:
    def __init__(self, b, name):
        self.far = b.node(f"keep{name}", soft=0)
        # The big shapes. The far model has them too. Every mesh needs some, or the builder keeps its ornaments far away as well.
        self.main = b.node(name, soft=0)
        self.trim = b.node(f"trim{name}", soft=0, ornament=True)


def rivet_(p, at, way, r=0.28, ch="Accent"):
    at, way = V(at), V(way).normalized()
    spun(p.trim, ch, at - way * 0.25, at + way * r, [(0, r), (0.55, r), (0.72, r * 0.86), (0.86, r * 0.66), (1, r * 0.3)], 10)


def stud(p, at, way, r=0.3, ch="Accent"):
    """A six-sided bolt head that the far model carries too."""
    at, way = V(at), V(way).normalized()
    spun(p.far, ch, at - way * 0.25, at + way * r * 0.95, [(0, r), (1, r * 0.66)], 6)


def turned(p, ch, a, b, prof, sides=10, fine=None):
    """A lathed piece: `sides` far away, and smooth with a second, slightly fatter skin close up when `fine` is set."""
    spun(p.far, ch, a, b, prof, sides)
    if fine:
        spun(p.trim, ch, a, b, [(t, r * 1.012 + 0.01) for t, r in prof], fine)


def collar(p, c, d, r, half=0.45, ch="Detail"):
    c, d = V(c), V(d).normalized()
    spun(p.far, ch, c - d * half, c + d * half, [(0, r * 0.94), (1, r * 0.94)], 6)
    spun(p.trim, ch, c - d * half, c + d * half, [(0, r * 0.82), (0.22, r * 1.02), (0.78, r * 1.02), (1, r * 0.82)], 28)
    for s in (-1, 1):
        side = d.orthogonal().normalized() * s
        spun(p.trim, "Accent", c + side * r * 0.85, c + side * (r + 0.28), [(0, 0.24), (0.7, 0.24), (1, 0.14)], 6)


def rod(p, a, b, r, ch="Detail", clamps=True):
    """A strut with a fitting on both ends."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    spun(p.far, ch, a, b, [(0, r), (1, r)], 4)
    for e, s in ((a, 1), (b, -1)):
        spun(p.trim, "Hardware", e - d * s * 0.15, e + d * s * r * 2.6, [(0, r * 1.4), (0.2, r * 1.75), (0.8, r * 1.75), (1, r * 1.2)], 22)
    if clamps:
        long = (b - a).length
        for i in range(1, int(long / 2.6) + 1):
            c = a.lerp(b, i / (int(long / 2.6) + 1))
            spun(p.trim, "Accent" if i % 2 else "Hardware", c - d * 0.3, c + d * 0.3, [(0, r * 1.1), (0.2, r * 1.45), (0.8, r * 1.45), (1, r * 1.1)], 16)


def ram(p, a, b, r):
    """A lifting ram: a fat black cylinder with gold gland, a steel rod and an eye at each end."""
    a, b = V(a), V(b)
    d = b - a
    way = d.normalized()
    spun(p.far, "Hardware", a, a + d * 0.6, [(0, r), (1, r)], 6)
    spun(p.trim, "Hardware", a + d * 0.05, a + d * 0.5, [(0, r * 1.05), (0.1, r * 1.14), (0.2, r * 1.05), (0.4, r * 1.05), (0.5, r * 1.14), (0.6, r * 1.05), (0.8, r * 1.05), (0.9, r * 1.14), (1, r * 1.05)], 20)
    spun(p.far, "Accent", a + d * 0.52, a + d * 0.617, [(0, r * 1.28), (1, r * 1.28)], 6)
    spun(p.far, "Detail", a + d * 0.57, b, [(0, r * 0.55), (1, r * 0.55)], 6)
    for e, s in ((a, 1), (b, -1)):
        side = way.cross(Xv).normalized().cross(way).normalized()
        turned(p, "Detail", e - side * r * 1.1, e + side * r * 1.1, [(0, r * 0.8), (1, r * 0.8)], 6, 18)


def hose(p, pts, r=0.34, ch="Hardware"):
    path = pipe(p.far, ch, pts, r, 4, 2)
    pipe(p.trim, ch, pts, lambda t: r * (1.08 + 0.14 * (int(t * 50) % 2)), 10, 6)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        fitting(p.trim, e - d * 0.12, d, r, "Accent")
    long = len(path)
    for i in (long // 3, 2 * long // 3):
        d = (path[i + 1] - path[i - 1]).normalized()
        spun(p.trim, "Accent", path[i] - d * 0.28, path[i] + d * 0.28, [(0, r * 1.45), (0.5, r * 1.6), (1, r * 1.45)], 16)
    spun(p.far, "Accent", path[long // 2] - d * 0.3, path[long // 2] + d * 0.3, [(0, r * 1.5), (1, r * 1.5)], 6)


def plate(p, ch, at, up, out, w, h, shape, bend=0.3, thick=0.7, rim="Accent", rivets=True, ridge=0.25, edge=0.4):
    """A curved armor lame with a raised middle line and a rim of bright metal under it. `shape` is its half width from the bottom
    to the top, as a share of w / 2. Returns place(u, v, deep), with u and v from -1 to 1."""
    at, up, out = V(at), V(up).normalized(), V(out).normalized()
    out = (out - up * out.dot(up)).normalized()
    side = up.cross(out)

    def half(v):
        x = (min(max(v, -1), 1) + 1) / 2 * (len(shape) - 1)
        i = min(int(x), len(shape) - 2)
        return (shape[i] + (shape[i + 1] - shape[i]) * (x - i)) * w / 2

    def place(u, v, deep=None):
        d = thick + ridge * max(0, 1 - abs(u) / 0.8) if deep is None else deep
        return at + up * v * h / 2 + side * u * half(v) + out * (d - bend * w * u * u * 0.5)

    def skin(q, chan, wide, tall, low, high, mid, lip):
        rings = []
        n = len(shape)
        for i in range(n):
            v = -1 + 2 * i / (n - 1)

            def pt(u, d):
                return tuple(at + up * v * tall / 2 + side * u * (shape[i] * w / 2 + wide) + out * (d - bend * w * u * u * 0.5))

            rings.append([pt(-1, lip), pt(-0.78, high), pt(0, high + mid), pt(0.78, high), pt(1, lip), pt(1, low), pt(0, low), pt(-1, low)])
        q.loft(chan, FLAT, rings)

    skin(p.main, ch, 0, h, 0, thick, ridge, thick * 0.45)
    if rim:
        rings = []
        n = len(shape)
        for i in range(n):
            v = -1 + 2 * i / (n - 1)
            rings.append([tuple(at + up * v * (h / 2 + edge) + side * u * (shape[i] * w / 2 + edge) + out * (d - bend * w * u * u * 0.5))
                          for u, d in ((-1, 0.08), (0, 0.12), (1, 0.08), (1, -0.3), (0, -0.3), (-1, -0.3))])
        p.main.loft(rim, FLAT, rings)
    if rivets:
        for u in (-0.74, 0.74):
            for v in (-0.68, 0.68):
                rivet_(p, place(u, v, thick - 0.05), out, 0.3)
        for v in (-0.45, 0, 0.45):
            rivet_(p, place(0, v), out, 0.22, "Detail")
    return place


def inset(p, place, v0, v1, w, thick, ridge, ch="Primary", seam="Accent", lift=0.5, keel="Accent", studs="Accent", shape=(0.3, 1.0, 0.92, 0.6)):
    """A second, raised plate on a lame, with a bright seam around it. The far model has it too."""
    def layer(chan, grow, up, sink):
        rows = (v0 - grow, v0 + (v1 - v0) * 0.3, v1 - (v1 - v0) * 0.14, v1 + grow)
        rings = []
        for v, k in zip(rows, shape):
            a = min(0.78, w * k + grow)
            side = thick + up + ridge * (1 - a / 0.78)
            rings.append([tuple(place(u, v, d)) for u, d in ((-a, thick - sink), (-a, side), (0, thick + up + ridge), (a, side), (a, thick - sink), (0, thick - sink))])
        p.far.loft(chan, FLAT, rings)

    if seam:
        layer(seam, 0.11, lift * 0.45, 0.35)
    layer(ch, 0, lift, 0.55)
    top = thick + lift + ridge
    if keel:
        pipe(p.far, keel, [place(0, v0 + (v1 - v0) * t, top + 0.04) for t in (0.14, 0.5, 0.88)], 0.26, 3, 1)
    if studs:
        v = v0 + (v1 - v0) * 0.66
        for s in (-1, 1):
            u = s * w * 0.56
            at = place(u, v, thick + lift + ridge * (1 - abs(u) / 0.78))
            stud(p, at, at - place(u, v, 0), 0.38, studs)


def cords(p, place, v0, v1, us=(-0.42, 0.42), thick=0.7, ch="Accent"):
    """Lacing across a lame, as on lacquer armor."""
    for u in us:
        pipe(p.trim, ch, [place(u, v0, thick + 0.02), place(u + 0.09, (v0 + v1) / 2, thick + 0.28), place(u, v1, thick + 0.02)], 0.13, 6, 4)
        for v in (v0, v1):
            rivet_(p, place(u, v, thick - 0.02), place(u, v, 2) - place(u, v, 1), 0.2)


def blade(p, ch, pts, wides, thick, flat, edge="Accent", smooth=2):
    """A flat curved blade. `flat` is the direction of its two faces, `wides` its half width along the way, and `edge` a bright
    spine along its upper side."""
    path = curve([V(q) for q in pts], smooth)
    flat = V(flat).normalized()
    rings, spine = [], []
    n = len(path) - 1
    for i, c in enumerate(path):
        t = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        across_ = flat.cross(t).normalized()
        if across_.z < 0:
            across_ = -across_
        x = i / n * (len(wides) - 1)
        k = min(int(x), len(wides) - 2)
        w = wides[k] + (wides[k + 1] - wides[k]) * (x - k)
        th = thick * (0.45 + 0.55 * min(1, w / max(wides)))
        rings.append([tuple(c + across_ * w), tuple(c + across_ * w * 0.3 + flat * th), tuple(c - across_ * w * 0.55 + flat * th * 0.7),
                      tuple(c - across_ * w), tuple(c - across_ * w * 0.55 - flat * th * 0.7), tuple(c + across_ * w * 0.3 - flat * th)])
        spine.append(c + across_ * w * 0.92)
    p.main.loft(ch, FLAT, rings)
    if edge:
        pipe(p.far, edge, spine[:-1:2] + [path[-1]], lambda t: 0.34 - 0.2 * t, 3, 1)
    return path


def disc(p, at, way, r, ch="Accent", inner="Hardware", eye=None, bolts=8):
    """A boss on the side of a drum or a plate: a bright ring, a dark dish and a hub, looking along `way`."""
    at, way = V(at), V(way).normalized()
    spun(p.far, ch, at - way * 0.25, at + way * 0.45, [(0, r), (1, r * 0.92)], 12)
    spun(p.trim, ch, at - way * 0.25, at + way * 0.45, [(0, r * 1.02), (0.55, r * 1.02), (0.65, r * 1.05), (0.9, r * 0.92), (1.005, r * 0.855)], 40)
    spun(p.far, inner, at + way * 0.3, at + way * 0.68, [(0, r * 0.64), (1, r * 0.6)], 6)
    spun(p.trim, inner, at + way * 0.3, at + way * 0.68, [(0, r * 0.67), (0.7, r * 0.67), (1.005, r * 0.57)], 32)
    if r > 1 or eye:
        spun(p.far, eye or ch, at + way * 0.55, at + way * 0.95, [(0, r * 0.34), (1, r * 0.18)], 6)
    spun(p.trim, eye or ch, at + way * 0.55, at + way * 0.95, [(0, r * 0.355), (0.6, r * 0.33), (1.005, r * 0.19)], 16)
    u = way.orthogonal().normalized()
    w = way.cross(u)
    for i in range(bolts):
        a = TAU * i / bolts
        c = at + (u * math.cos(a) + w * math.sin(a)) * r * 0.82
        spun(p.trim, "Detail", c + way * 0.3, c + way * 0.62, [(0, r * 0.085), (0.7, r * 0.085), (1, r * 0.04)], 6)


def drum(p, at, r, half, ch="Accent", eye=None):
    """A joint: a black barrel with three raised bands and a boss on each end."""
    at = V(at)
    low = [(0, r * 0.8), (0.07, r), (0.21, r), (0.23, r * 0.84), (0.77, r * 0.84), (0.79, r), (0.93, r), (1, r * 0.8)]
    spun(p.main, "Hardware", at - Xv * half, at + Xv * half, low, 10)
    spun(p.far, "Hardware", at - Xv * half * 0.12, at + Xv * half * 0.12, [(0, r * 0.98), (1, r * 0.98)], 10)
    ribs = [(0, r * 0.78), (0.07, r * 1.02), (0.2, r * 1.02), (0.24, r * 0.84)]
    for i in range(8):
        t = 0.25 + i * 0.062
        ribs += [(t, r * 0.84), (t + 0.01, r * 0.9), (t + 0.04, r * 0.9), (t + 0.05, r * 0.84)]
    ribs += [(0.76, r * 0.84), (0.8, r * 1.02), (0.93, r * 1.02), (1, r * 0.78)]
    spun(p.trim, "Hardware", at - Xv * half, at + Xv * half, ribs, 36)
    for s in (-1, 1):
        for x in (0.73, 0.5):
            for i in range(12):
                a = TAU * (i + 0.5) / 12
                out = Yv * math.cos(a) + Zv * math.sin(a)
                c = at + Xv * s * half * x
                rivet_(p, c + out * r * (1.0 if x > 0.6 else 0.82), out, 0.2, "Detail")
        disc(p, at + Xv * s * half, Xv * s, r * 0.8, ch, "Hardware", eye)


def core(p, pts, radii, seed, sides=7):
    """The hot heart: a faceted ember along a path, half hidden by the black bars of its cage."""
    path = curve([V(q) for q in pts], 4)
    rnd = random.Random(seed)
    rings, n = [], len(path) - 1
    for i, c in enumerate(path):
        x = i / n * (len(radii) - 1)
        k = min(int(x), len(radii) - 2)
        r = radii[k] + (radii[k + 1] - radii[k]) * (x - k)
        d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        w = d.cross(Xv).normalized()
        u = w.cross(d)
        rings.append([tuple(c + (u * math.cos(TAU * (j + 0.5 * (i % 2)) / sides) + w * math.sin(TAU * (j + 0.5 * (i % 2)) / sides)) * r * rnd.uniform(0.88, 1.1)) for j in range(sides)])
    p.main.loft("Glow", FLAT, rings)
    for t in (0.3, 0.7):  # cage hoops
        i = round(t * n)
        d = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        x = t * (len(radii) - 1)
        k = min(int(x), len(radii) - 2)
        r = (radii[k] + (radii[k + 1] - radii[k]) * (x - k)) * 1.22  # clear of the ember's points, so none pokes through
        spun(p.far, "Hardware", path[i] - d * 0.3, path[i] + d * 0.3, [(0, r), (1, r)], 8)


def mount(p, ch="Accent"):
    """The top: a black turntable and a bright collar with bolts."""
    spun(p.far, "Hardware", (0, 0, 25), (0, 0, 23.4), [(0, 4.4), (0.15, 4.75), (0.8, 4.75), (1, 4.2)], 16)
    spun(p.far, ch, (0, 0, 23.5), (0, 0, 22.6), [(0, 4.5), (0.6, 4.5), (1, 3.7)], 14)
    for i in range(14):
        a = TAU * (i + 0.5) / 14
        way = V((math.cos(a), math.sin(a), 0))
        rivet_(p, way * 4.68 + Zv * 24.1, way, 0.3, "Detail")
    for s in (-1, 1):  # the yoke down to the hip
        p.far.slab("Hardware", face((s * 2.4, -1.2, 21.4), (0, -s, 0), Z, (s, 0, 0)), box(-2.0, -2.2, 2.0, 1.9, 0.8), 1.0, 0.2)


# ---------------------------------------------------------------- thigh

HIP, KNEE, ANKLE = V((0, -1.3, 19.4)), V((0, 2.6, 1.0)), V((0, -2.6, -18.6))


def thigh(p):
    drum(p, HIP, 2.7, 5.0)
    core(p, [(0, 0.2, 17.6), (0, 1.8, 13.2), (0, 2.5, 8.6), (0, 2.6, 4.2)], [1.8, 2.7, 2.5, 1.4], 3)
    # Femur: two black beams beside the ember, with clamps and hoses.
    for s in (-1, 1):
        a, b = HIP + V((s * 2.9, 0, -0.8)), KNEE + V((s * 2.9, -0.4, 1.0))
        spun(p.far, "Hardware", a, b, [(0, 0.85), (1, 0.85)], 6)
        for t in (0.25, 0.5, 0.75):
            collar(p, a.lerp(b, t), b - a, 1.15)
        hose(p, [(s * 2.0, -3.2, 18.0), (s * 2.6, -2.8, 13.4), (s * 2.3, -2.0, 8.2), (s * 1.9, -0.2, 3.4)])
        rod(p, (s * 3.0, -0.6, 17.0), (s * 4.3, -1.0, 15.8), 0.4, clamps=False)

    # Front: four laced lames of oxblood, each one over the next.
    lames = [
        ((0, 2.7, 19.9), (0, -0.55, 1), 6.2, 4.6, [0.8, 1.0, 1.0, 0.72]),
        ((0, 4.2, 15.8), (0, -0.3, 1), 6.8, 4.4, [0.86, 1.0, 0.98, 0.9]),
        ((0, 5.0, 11.4), (0, -0.14, 1), 7.2, 4.6, [0.8, 1.0, 1.0, 0.92]),
        ((0, 4.8, 7.9), (0, 0.12, 1), 6.0, 3.4, [0.3, 0.75, 1.0, 0.95]),
    ]
    for i, (at, up, w, h, shape) in enumerate(lames):
        out = V((0, up[2], -up[1]))
        place = plate(p, "Primary", at, up, out, w, h, shape, 0.36, 0.85, rivets=False, ridge=0.35)
        inset(p, place, -0.56, 0.6, 0.52, 0.85, 0.35)
        for s in (-1, 1):
            for v in (-0.5, 0.5):
                stud(p, place(s * 0.77, v, 0.82), out, 0.28)
    for z, y in ((17.9, 1.7), (13.6, 2.9), (10.2, 3.2)):  # the axles that the lames hang on
        turned(p, "Hardware", (-2.9, y, z), (2.9, y, z), [(0, 0.45), (0.04, 0.6), (0.96, 0.6), (1, 0.45)], 6, 16)

    # The hip guards: a great round leaf on each flank, around the hip's boss.
    for s in (-1, 1):
        out = Xv * s
        guard = plate(p, "Primary", (s * 4.0, -0.9, 17.6), Zv, out, 8.6, 10.4, [0.12, 0.6, 0.92, 1.0, 0.72], 0.06, 0.75, "Accent", False, 0.2, 0.45)
        for u, v in ((-0.75, 0.55), (0.75, 0.55), (-0.6, -0.1), (0.6, -0.1), (-0.3, -0.62), (0.3, -0.62), (0, 0.92)):
            stud(p, guard(u, v, 0.7), out, 0.42)
        # Black lames under it, and a gold feather down its middle.
        low = plate(p, "Secondary", (s * 3.9, 0.5, 10.6), Zv + Yv * 0.1, out, 4.6, 5.4, [0.2, 0.75, 1.0, 0.9], 0.1, 0.6, "Accent", True, 0.25, 0.3)
        cords(p, low, 0.3, 0.8, (-0.4, 0.4), 0.6, "Detail")
        for k, (dy, z0, long) in enumerate(((0.0, 15.4, 5.4), (-2.1, 15.8, 4.2), (2.1, 15.8, 4.2))):
            y = -1.1 + dy
            blade(p, "Accent", [(s * 4.95, y, z0), (s * 5.15, y - 0.3, z0 - long * 0.55), (s * 5.0, y - 0.9, z0 - long)], [0.75, 0.55, 0.05], 0.3, out, None)
        rod(p, (s * 2.8, 0.3, 11.0), (s * 4.1, 0.5, 10.8), 0.4, clamps=False)

    # The back: two black lacquer lames over the ember, and the ram.
    for at, up, w, h, shape in (
        ((0, -4.0, 17.2), (0, 0.22, 1), 6.4, 5.2, [0.6, 1.0, 1.0, 0.7]),
        ((0, -4.1, 11.8), (0, -0.22, 1), 5.6, 4.6, [0.4, 0.85, 1.0, 0.9]),
    ):
        out = V((0, -up[2], up[1]))
        place = plate(p, "Secondary", at, up, out, w, h, shape, 0.4, 0.75)
        cords(p, place, -0.9, -0.45, (-0.45, 0.45), 0.75, "Accent")
        plate(p, "Primary", V(at) + out.normalized() * 0.9, up, out, w * 0.34, h * 0.7, [0.3, 1.0, 0.7], 0.2, 0.45, None, False, 0.2)
        for s in (-1, 1):
            rod(p, V(at) + V((s * 1.5, 2.4, 0)), V(at) + V((s * 1.6, 0.2, 0)), 0.35, clamps=False)
    turned(p, "Detail", (-2.2, -4.0, 9.4), (2.2, -4.0, 9.4), [(0, 0.6), (0.08, 0.85), (0.92, 0.85), (1, 0.6)], 8, 18)
    for s in (-1, 1):
        ram(p, (s * 1.35, -4.0, 9.4), (s * 1.35, -0.6, 3.2), 0.7)
    turned(p, "Detail", (-2.6, -0.6, 3.2), (2.6, -0.6, 3.2), [(0, 0.5), (0.08, 0.7), (0.92, 0.7), (1, 0.5)], 8, 18)


# ---------------------------------------------------------------- the eagle on the knee, and the shin


def loft_rings(q, ch, rows):
    """Rings of a head: (z, half width, front y, back y)."""
    rings = []
    for z, w, f, b in rows:
        h = f - b
        rings.append([(-w * 0.85, b, z), (-w, b + h * 0.4, z), (-w * 0.6, b + h * 0.82, z), (0, f, z), (w * 0.6, b + h * 0.82, z),
                      (w, b + h * 0.4, z), (w * 0.85, b, z), (0, b - 0.15, z)])
    q.loft(ch, FLAT, rings)


def eagle(p):
    """The head, drawn small and grown about the middle of its skull."""
    centre = V((0, 5.0, 2.4))
    grow = Matrix.Translation(centre) @ Matrix.Diagonal((1.3, 1.0, 1.25, 1)) @ Matrix.Translation(-centre)
    with p.far.placed(grow), p.trim.placed(grow):
        head(p)


def scale(p, at, out, up, w, long):
    """A pointed feather scale that lies on the skin: a gold one with a lacquer one on it."""
    at, out, up = V(at), V(out).normalized(), V(up).normalized()
    up = (up - out * up.dot(out)).normalized()
    side = up.cross(out)
    for ch, k, deep in (("Accent", 1.0, 0.18), ("Primary", 0.68, 0.34)):
        p.far.loft(ch, FLAT, [[tuple(at + up * v * long / 2 * k + side * u * w * b * k + out * d) for u, d in ((-1, -0.3), (-0.7, deep), (0.7, deep), (1, -0.3))]
                             for v, b in ((-1, 0.12), (-0.35, 0.85), (0.55, 1.0), (1, 0.6))])


def head(p):
    loft_rings(p.far, "Secondary", [(5.6, 1.3, 5.3, 3.9), (4.6, 2.5, 6.3, 3.6), (3.0, 2.9, 6.6, 3.6), (1.2, 2.4, 6.5, 4.0), (-0.4, 1.5, 6.2, 4.4), (-1.6, 0.8, 5.6, 4.6)])
    # The hooked bill: gold, over the shin.
    bill = [(3.1, 1.35, 6.95, 5.4), (1.8, 1.25, 7.65, 5.6), (0.2, 0.95, 7.95, 6.1), (-1.6, 0.65, 7.8, 6.5), (-3.2, 0.4, 7.2, 6.4), (-4.6, 0.1, 6.45, 6.2)]
    loft_rings(p.far, "Accent", bill)
    for s in (-1, 1):
        # The lower bill and the line of the mouth.
        pipe(p.far, "Hardware", [(s * 1.35, 6.0, 1.7), (s * 1.05, 6.7, 0.3), (s * 0.75, 7.0, -1.5)], 0.22, 4, 1)
        blade(p, "Accent", [(s * 1.2, 5.0, 0.4), (s * 0.85, 6.0, -1.2), (s * 0.5, 6.4, -2.6)], [0.55, 0.4, 0.05], 0.3, (s, 0.3, 0), None)
        # The eye under a heavy gold brow.
        out = V((s * 0.82, 0.56, 0.1)).normalized()
        e = V((s * 2.3, 5.75, 3.1))
        turned(p, "Accent", e - out * 0.5, e + out * 0.35, [(0, 1.2), (1, 1.05)], 10, 24)
        turned(p, "Hardware", e, e + out * 0.45, [(0, 0.9), (1, 0.82)], 10, 24)
        turned(p, "Glow", e + out * 0.3, e + out * 0.7, [(0, 0.66), (0.6, 0.55), (1, 0.2)], 8, 18)
        blade(p, "Accent", [(s * 1.0, 7.0, 3.9), (s * 2.6, 6.2, 4.4), (s * 3.3, 4.2, 5.4), (s * 3.5, 1.8, 7.0)], [0.45, 0.6, 0.45, 0.05], 0.4, (s, 0.45, 0), None)
        # Crest feathers that stream back from the cheek.
        for k, (z, tip) in enumerate(((2.6, (-0.4, 4.6)), (1.0, (-0.2, 2.2)), (-0.4, (0.8, 0.0)))):
            blade(p, "Accent" if k == 1 else "Primary", [(s * 2.3, 4.8, z), (s * (3.1 - k * 0.1), 2.8, z + 0.6), (s * 3.3, tip[0], tip[1])], [0.8, 0.65, 0.05], 0.35, Xv * s, "Accent" if k != 1 else None)
        # Two scales on the cheek and two on the crown, each with a gold edge.
        scale(p, (s * 2.2, 5.3, 0.9), (s * 0.8, 0.6, 0), (0, 0.15, 1), 0.62, 1.7)
        scale(p, (s * 1.35, 5.95, 4.7), (s * 0.45, 0.75, 0.5), (s * 0.15, -0.55, 0.85), 0.8, 2.0)
        scale(p, (s * 2.45, 4.6, 4.5), (s * 0.85, 0.3, 0.45), (0, -0.6, 0.8), 0.7, 1.8)
        rivet_(p, (s * 0.85, 7.45, 1.9), (s, 0.4, 0), 0.24, "Hardware")
        stud(p, (s * 0.62, 7.6, 0.2), (s, 0.5, 0), 0.3, "Hardware")
        rod(p, KNEE + V((s * 1.6, 0, 1.2)), (s * 1.5, 4.4, 3.0), 0.4, clamps=False)
    scale(p, (0, 6.5, 4.3), (0, 0.85, 0.5), (0, -0.5, 0.85), 0.85, 2.3)  # the middle feather of the crown
    stud(p, (0, 6.95, 4.0), (0, 1, 0.3), 0.36)
    # The bill: a lacquer saddle with a gold seam, and two dark growth bands.
    for ch, w0, lift, dz in (("Hardware", 0.66, 0.14, 0.0), ("Primary", 0.48, 0.3, -0.18)):
        p.far.loft(ch, FLAT, [[(-w * w0, f - 0.45, z), (-w * w0 * 0.7, f - 0.12 + lift, z), (0, f + lift + 0.1, z), (w * w0 * 0.7, f - 0.12 + lift, z),
                               (w * w0, f - 0.45, z), (0, f - 0.6, z)] for w, f, z in ((w, f, z + dz if i != 1 else z) for i, (w, f, z) in enumerate (((1.3, 7.2, 2.9), (1.25, 7.65, 1.8), (1.0, 7.93, 0.5))))])
    for z, w, f, deep in ((-0.7, 0.8, 7.88, 0.34), (-2.3, 0.54, 7.54, 0.3)):
        p.far.loft("Hardware", FLAT, [[(-w - 0.14, f - 0.9, z + d), (-w * 0.6 - 0.12, f - 0.14, z + d), (0, f + 0.16, z + d), (w * 0.6 + 0.12, f - 0.14, z + d),
                                       (w + 0.14, f - 0.9, z + d), (0, f - 1.0, z + d)] for d in (deep / 2, -deep / 2)])


def shin(p):
    drum(p, KNEE, 2.5, 3.9)
    eagle(p)
    core(p, [(0, 1.9, -2.6), (0, 1.3, -6.6), (0, -0.2, -11.4), (0, -1.8, -15.6)], [1.6, 2.4, 2.0, 1.1], 11)
    for s in (-1, 1):
        a, b = KNEE + V((s * 2.5, -0.8, -1.4)), ANKLE + V((s * 2.2, 0.2, 1.4))
        spun(p.far, "Hardware", a, b, [(0, 0.7), (1, 0.7)], 6)
        for t in (0.22, 0.5, 0.78):
            collar(p, a.lerp(b, t), b - a, 1.0)
        hose(p, [(s * 1.6, 0.0, -0.4), (s * 2.0, -2.0, -5.4), (s * 1.8, -3.0, -11.0), (s * 1.4, -3.0, -16.4)], 0.32)

    # The front: three laced lames, keeled.
    for i, (at, up, w, h, shape) in enumerate((
        ((0, 4.5, -5.6), (0, 0.12, 1), 6.4, 4.6, [0.75, 1.0, 0.92, 0.7]),
        ((0, 3.2, -9.9), (0, 0.38, 1), 6.2, 4.6, [0.7, 1.0, 1.0, 0.82]),
        ((0, 1.2, -13.9), (0, 0.55, 1), 4.8, 4.8, [0.45, 0.8, 1.0, 0.9]),
    )):
        out = V((0, up[2], -up[1]))
        place = plate(p, "Primary", at, up, out, w, h, shape, 0.42, 0.85, rivets=False, ridge=0.55)
        inset(p, place, -0.58, 0.62, 0.52, 0.85, 0.55)
        for s in (-1, 1):
            for v in (-0.5, 0.5):
                stud(p, place(s * 0.77, v, 0.82), out, 0.28)
        for s in (-1, 1):
            rod(p, V(at) + V((s * 0.55, -2.4, 0.4)), place(s * 0.22, 0, 0.1), 0.3, clamps=False)  # inside the ember

    # The calf: two black lames with a gold edge.
    for at, up, w, h, shape in (
        ((0, -2.9, -5.2), (0, 0.28, 1), 5.6, 5.4, [0.7, 1.0, 0.9, 0.55]),
        ((0, -3.6, -10.8), (0, -0.05, 1), 4.8, 4.8, [0.35, 0.75, 1.0, 0.95]),
    ):
        out = V((0, -up[2], up[1]))
        place = plate(p, "Secondary", at, up, out, w, h, shape, 0.45, 0.75)
        cords(p, place, -0.9, -0.45, (-0.45, 0.45), 0.75, "Accent")
        plate(p, "Primary", V(at) + out.normalized() * 0.9, up, out, w * 0.34, h * 0.68, [0.3, 1.0, 0.7], 0.2, 0.45, None, False, 0.2)
        for s in (-1, 1):
            rod(p, V(at) + V((s * 1.3, 2.4, 0)), place(s * 0.4, 0, 0.1), 0.35, clamps=False)

    # The wing: two great gold blades on each side, swept back and up from a pivot on the shin.
    for root, tip_y, tip_z, k in ((V((0, 0.6, -5.4)), -7.6, 5.4, 1.0), (V((0, -0.6, -11.4)), -7.6, -2.6, 0.86)):
        turned(p, "Hardware", root - Xv * 3.9, root + Xv * 3.9, [(0, 0.8), (0.04, 1.0), (0.96, 1.0), (1, 0.8)], 10, 24)
        for s in (-1, 1):
            r = root + Xv * s * 3.9
            mid = V((s * 4.6, -3.6, (root.z + tip_z) / 2 - 1.2))
            tip = V((s * 4.8, tip_y, tip_z))
            blade(p, "Accent", [r + V((0, 0.6, -0.3)), mid, tip], [1.5 * k, 1.55 * k, 0.05], 0.55, Xv * s, None)
            # A second layer of oxblood feathers on the blade, outboard.
            blade(p, "Primary", [r + V((s * 0.6, 0.3, -0.4)), mid + V((s * 0.55, 0.2, -0.3)), mid.lerp(tip, 0.62) + V((s * 0.45, 0, -0.3))], [0.8 * k, 0.72 * k, 0.05], 0.26, Xv * s, "Accent")
            blade(p, "Secondary", [r + V((s * 0.2, 0, -0.7)), mid + V((0, 0.4, -1.3)), mid.lerp(tip, 0.45) + V((0, 0, -1.2))], [0.75 * k, 0.55 * k, 0.05], 0.3, Xv * s, "Accent")
            disc(p, r + Xv * s * 0.5, Xv * s, 1.35 * k, bolts=8)
            for t in (0.3, 0.5, 0.7):
                q = (r + V((0, 0.6, -0.3))).lerp(mid, t * 1.3) if t < 0.6 else mid.lerp(tip, t - 0.5)
                rivet_(p, q + Xv * s * 0.5 + Zv * 0.6, Xv * s, 0.25, "Detail")

    # The ram behind the shin.
    turned(p, "Detail", (-2.0, -3.8, -12.6), (2.0, -3.8, -12.6), [(0, 0.55), (0.08, 0.8), (0.92, 0.8), (1, 0.55)], 8, 18)
    for s in (-1, 1):
        ram(p, (s * 1.15, -3.8, -12.6), (s * 1.15, -4.2, -17.8), 0.6)
    turned(p, "Detail", (-1.8, -4.2, -17.8), (1.8, -4.2, -17.8), [(0, 0.5), (0.08, 0.68), (0.92, 0.68), (1, 0.5)], 8, 18)
    spun(p.far, "Hardware", (0, -4.2, -17.8), (0, -2.6, -18.4), [(0, 0.7), (1, 0.7)], 6)
    spun(p.far, "Hardware", (0, -1.2, -12.0), (0, -3.8, -12.6), [(0, 0.6), (1, 0.6)], 6)


# ---------------------------------------------------------------- foot


def toe(p, root, knuckle, tip, r, armor="Primary", claw="Accent"):
    """A bird's toe: a black core, two lacquer scales, a pin at the knuckle and a great hooked talon."""
    a, b, c = V(root), V(knuckle), V(tip)
    way = V((c.x - a.x, c.y - a.y, 0)).normalized()
    side = way.cross(Zv)
    pipe(p.far, "Hardware", [a, b, c.lerp(b, 0.3)], r * 0.62, 6, 1)
    for q0, q1, w in ((a.lerp(b, -0.05), a.lerp(b, 0.78), 1.0), (a.lerp(b, 0.82), b.lerp(c, 0.62), 0.86)):
        rings = []
        for t, k in ((0, 0.8), (0.35, 1.05), (1, 0.82)):
            q = q0.lerp(q1, t) + Zv * r * 0.25
            rings.append([tuple(q + side * r * w * k * u + Zv * r * w * k * v) for u, v in ((-1, -0.1), (-0.75, 0.7), (0, 1.05), (0.75, 0.7), (1, -0.1), (0, -0.3))])
        p.far.loft(armor, FLAT, rings)
        for s in (-1, 1):
            rivet_(p, q0.lerp(q1, 0.35) + Zv * r * 0.6 + side * s * r * w * 0.82, side * s + Zv * 0.5, 0.2)
        pipe(p.trim, "Accent", [q0.lerp(q1, 0.04) + Zv * r * (w * 0.95 + 0.25), q0.lerp(q1, 0.96) + Zv * r * (w * 0.95 + 0.25)], 0.16, 6, 1)
    turned(p, "Accent", b - side * r * 1.15 + Zv * 0.15, b + side * r * 1.15 + Zv * 0.15, [(0, r * 0.44), (1, r * 0.44)], 6, 18)
    s0 = b.lerp(c, 0.55) + Zv * 0.35
    pts = [s0, c + way * 0.5 + Zv * 0.55, c + way * 1.35 - Zv * 0.2, c + way * 1.5 - Zv * 1.35]
    pipe(p.far, claw, pts, lambda t: max(0.1, r * 0.66 * (1 - t * 0.85)), 5, 2)
    spun(p.far, "Hardware", s0 - way * 0.2, s0 + way * 0.55, [(0, r * 0.82), (1, r * 0.72)], 8)


def foot(p):
    drum(p, ANKLE, 2.05, 3.3)
    core(p, [(0, -2.0, -20.0), (0, -0.4, -21.4), (0, 1.4, -22.4)], [1.4, 1.9, 1.1], 17)
    p.far.slab("Hardware", face((0, -1.0, -23.6), X, Y, Z), box(-2.3, -2.3, 2.3, 2.2, 0.7), 0.8, 0.15)
    plate(p, "Primary", (0, 0.75, -20.6), (0, -0.85, 0.55), (0, 0.55, 0.85), 4.6, 3.4, [0.7, 1.0, 0.75], 0.45, 0.65, "Accent", True, 0.35, 0.3)
    for s in (-1, 1):
        f = face((s * 2.4, -1.6, -21.6), (0, -s, 0), Z, (s, 0, 0))
        p.main.slab("Secondary", f, [(-2.3, -1.2), (-0.6, -2.0), (1.9, -1.2), (1.3, 1.5), (-0.9, 1.7)], 0.7, 0.18)
        disc(p, (s * 3.05, -1.4, -21.7), Xv * s, 0.9, bolts=6)
    toe(p, (0, 0.6, -22.0), (0, 3.9, -22.1), (0, 5.9, -23.6), 1.3)
    for s in (-1, 1):
        toe(p, (s * 1.7, -0.3, -22.2), (s * 3.6, 2.4, -22.3), (s * 4.45, 4.2, -23.7), 1.15)
    toe(p, (0, -2.6, -21.8), (0, -4.7, -22.0), (0, -5.7, -23.6), 1.15)


def make(name, parts, paints=PAINTS, top="Accent"):
    b = Remake(name, (12, 16, 50), paints, MESHES)
    b.shine = dict(Primary=(0.35, 0.3), Secondary=(0.3, 0.35), Accent=(0.9, 0.3), Hardware=(0.5, 0.4), Detail=(0.85, 0.35))
    for node, build_ in zip(("thigh", "shin", "foot"), parts):
        p = Piece(b, node)
        if node == "thigh":
            mount(p, top)
        build_(p)
    return b


def build():
    return make("WarlordLeg", (thigh, shin, foot))
