"""Nightmare Crawler: a spider leg with a sick green ghost in its bones. Black shell plates with red edges float over it, and its eyes look out from under them.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). ForbiddenSpiderLeg3 uses the small pieces of this one. The shapes that every mech carries are built low and
clean into `keep` nodes; the `trim` nodes hold what only shows close up."""

from contextlib import contextmanager

from mathutils import kdtree

from kit.remake import *  # noqa: F403
from kit.remake import linear
from parts.WarlordSpiderLeg import ANKLE, HIP, KNEE, RISE, SHIN, SIDE, TIP, WAY, beam, bolt, collar, lathe, line, rod, sized

GRADE = "Forbidden"
PAINTS = dict(
    Primary="#2a2431",  # black shell
    Secondary="#4b3a4b",  # dead plum, the second layer
    Accent="#c41f35",  # blood red edges
    Gold="#d6b06a",
    Hardware="#101014",
    Detail="#7b7685",
    Glow="#ecffd8",
)
GLOW = "#ecffd8"
PLAIN = 10400
SHINE = dict(Primary=(0.55, 0.3), Secondary=(0.5, 0.4), Accent=(0.4, 0.3), Gold=(0.95, 0.25), Hardware=(0.6, 0.36), Detail=(0.85, 0.32))


def meshes():
    made = {}
    for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
        for channel, holds in (
            ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent", "Gold")),
            ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
        ):
            made[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    return made




def V(*a):
    """A point from three numbers, or from one list of them."""
    return Vector(a if len(a) > 1 else a[0])


MESHES = meshes()
OUT = V(-SHIN.z, 0, SHIN.x)

# ---------------------------------------------------------------- light

# What each point of the light looks like: `tint` fills it, and `tinted` reads it.
TINTS, TREE, NODES = [], [None], []


def hexed(code):
    return tuple(int(code[i : i + 2], 16) / 255 for i in (1, 3, 5))


def blend(colors, t):
    t = min(max(t, 0.0), 0.9999) * (len(colors) - 1)
    a, b, u = colors[int(t)], colors[int(t) + 1], t - int(t)
    return tuple(i + (j - i) * u for i, j in zip(a, b))


def tinted(glow):
    paint = linear(glow)

    def shade(at, _normal):
        if TREE[0] is None:
            TREE[0] = kdtree.KDTree(len(TINTS))
            for i, (co, _) in enumerate(TINTS):
                TREE[0].insert(co, i)
            TREE[0].balance()
        color = TINTS[TREE[0].find(at)[1]][1]
        code = "#" + "".join(f"{round(255 * min(1, max(0, c))):02x}" for c in color)
        return tuple(min(1, a / b) for a, b in zip(linear(code), paint))

    return shade


@contextmanager
def tint(color):
    """The light that is built inside gets this color, or what the function says for each of its points."""
    start = [(q, len(q.mesh["Glow"].verts)) for q in NODES]
    yield
    for q, n in start:
        verts = q.mesh["Glow"].verts
        verts.ensure_lookup_table()
        for v in verts[n:]:
            TINTS.append((v.co.copy(), color(v.co) if callable(color) else color))


SHADES = {"Glow": tinted(GLOW)}
PIT, MOSS, VENOM, PALE, WHITE = (hexed(c) for c in ("#06280c", "#12701a", "#4fd02c", "#b4ff72", "#ecffd8"))


def ghost(at):
    """The skin of the ghost: dark green with veins that shine through."""
    n = abs(noise.noise(V(at) * 0.55)) * 2.2 + 0.4 * noise.noise(V(at) * 1.7)
    return blend([PALE, VENOM, VENOM, MOSS, MOSS, PIT], n)


# ---------------------------------------------------------------- small pieces


def skin(q, ch, rows, end=False):
    """Rings of points joined to a tube with open ends, for pieces whose ends sit inside others. It can get a lid."""
    bm = q.mesh[ch]
    made = [[bm.verts.new(p) for p in row] for row in rows]
    n = len(made[0])
    for low, top in zip(made, made[1:]):
        for i in range(n):
            bm.faces.new((low[i], low[(i + 1) % n], top[(i + 1) % n], top[i]))
    if end:
        bm.faces.new(made[-1])


def sheet(q, ch, rows, closed=False):
    """Rows of points joined to a strip without a back, for lines that lie on something."""
    bm = q.mesh[ch]
    made = [[bm.verts.new(p) for p in row] for row in rows]
    for low, top in zip(made, made[1:] + made[:1] if closed else made[1:]):
        for i in range(len(low) - 1):
            bm.faces.new((low[i], low[i + 1], top[i + 1], top[i]))


def husk(q, ch, a, b, prof, sides=12, end=False):
    """Like `lathe`, with open ends."""
    f, long = along(a, b), (V(b) - V(a)).length
    skin(q, ch, [[f @ V(math.cos(TAU * i / sides) * r, math.sin(TAU * i / sides) * r, t * long) for i in range(sides)] for t, r in prof], end)


def ridge(q, ch, pts, nors, wide, high, closed=False, sink=0.08):
    """The cheapest line on a surface: a ridge with three sides. `wide` is one number or one for each point."""
    rings, n = [], len(pts)
    for i, (p, up) in enumerate(zip(pts, nors)):
        a, b = (pts[i - 1], pts[(i + 1) % n]) if closed else (pts[max(i - 1, 0)], pts[min(i + 1, n - 1)])
        s = (b - a).normalized().cross(up).normalized()
        w = wide[i] if isinstance(wide, (list, tuple)) else wide
        rings.append([tuple(p + s * x * w + up * h) for x, h in ((-1, -sink), (0, high * min(1, w * 9)), (1, -sink))])
    sheet(q, ch, rings, closed)


def strip(q, ch, pts, nors, wide, high, closed=False, sink=0.1, ends=1.0):
    """A flat band with sloped sides that lies on a surface: `nors` is the way out at each point."""
    rings, n = [], len(pts)
    for i, (p, up) in enumerate(zip(pts, nors)):
        a, b = (pts[i - 1], pts[(i + 1) % n]) if closed else (pts[max(i - 1, 0)], pts[min(i + 1, n - 1)])
        t = (b - a).normalized()
        s = t.cross(up).normalized()
        w = wide * (ends if not closed and i in (0, n - 1) else 1)
        rings.append([tuple(p + s * x * w + up * h) for x, h in ((-1, -sink), (-0.62, high), (0.62, high), (1, -sink))])
    q.loft(ch, FLAT, rings, not closed)


def hoop_(q, ch, c, d, a, b, wide, thick, sides=12, turn=0.0):
    """A flat ring around a body that is `a` to each side across the leg and `b` in the side view."""
    c, d = V(c), V(d).normalized()
    n = d.cross(SIDE).normalized()
    cut = ((-wide, 0), (-wide * 0.7, thick), (wide * 0.7, thick), (wide, 0)) if wide > 0.3 else ((-wide, 0), (0, thick), (wide, 0))
    rings = []
    for i in range(sides):
        w = TAU * (i + turn) / sides
        y, z = math.cos(w), math.sin(w)
        rings.append([tuple(c + d * x + SIDE * y * (a + e) + n * z * (b + e)) for x, e in cut])
    sheet(q, ch, rings, True)


def bar(q, ch, a, b, wy, wz, lid=False):
    """A plain square bar whose ends sit in other pieces."""
    a, b = V(a), V(b)
    n = (b - a).normalized().cross(SIDE).normalized()
    skin(q, ch, [[p + SIDE * y * wy + n * z * wz for y, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in (a, b)], lid)


def talon(q, pts, r, ch="Primary", tip="Gold", sides=4, share=1):
    """A curved claw. Its last `share` pieces are the bare tip."""
    pts = [V(p) for p in pts]
    n = len(pts) - 1
    size = lambda i: max(0.04, r * (1 - (i / n) ** 1.5))
    k = n - share
    if k > 0:
        pipe(q, ch, pts[: k + 1], lambda u: size(round(u * k)), sides, 1)
    pipe(q, tip, [pts[k].lerp(pts[k - 1], 0.15) if k else pts[0], *pts[k + 1 :]], lambda u: size(k + round(u * share)) * (1.18 if u < 0.01 and k else 1), sides, 1)


def bow(a, b, c, steps=3):
    """Points on a bend from a to c that is pulled toward b."""
    a, b, c = V(a), V(b), V(c)
    return [a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t for t in (i / steps for i in range(steps + 1))]


def ring_line(q, ch, c, way, r, wide=0.26, high=0.1, sides=12):
    """A thin raised line around a round piece."""
    c, way = V(c), V(way).normalized()
    husk(q, ch, c - way * wide / 2, c + way * wide / 2, [(0, r), (0.5, r + high), (1, r)], sides)


def ram(q, t, a, b, r, barrel="Primary", ring="Gold"):
    """A hydraulic ram: a dark barrel with gold glands, a bright rod with a sleeve, an eye on a pin at both ends."""
    a, b = V(a), V(b)
    d, long = (b - a).normalized(), (b - a).length
    m = long * 0.55
    at = lambda s: a + d * s
    lathe(q, barrel, at(0.4), at(m), [(0, r * 0.8), (0.1, r), (1, r)], 7)
    for s, k in ((m * 0.34, 1.2), (m * 0.67, 1.2), (m - 0.05, 1.36)):
        husk(q, ring, at(s - 0.22), at(s + 0.22), [(0, r * 0.9), (0.2, r * k), (1, r * k * 0.96)], 6, True)
    husk(q, "Detail", at(m - 0.2), at(long - 0.4), [(0, r * 0.56), (1, r * 0.56)], 5)
    husk(q, "Hardware", at((m + long) / 2 - 0.25), at((m + long) / 2 + 0.65), [(0, r * 0.95), (1, r * 0.95)], 5, True)
    for e in (a, b):
        rod(q, "Hardware", e - SIDE * r * 1.2, e + SIDE * r * 1.2, r * 1.1, 6)
        for s in (1, -1):
            bolt(t, e + SIDE * s * r * 1.15, SIDE * s, r * 0.5, "Detail")
            lathe(t, "Detail", e + SIDE * s * r * 0.9, e + SIDE * s * r * 1.35, [(0, r * 0.95), (0.6, r * 0.95), (1, r * 0.8)], 20)
    for i in range(4):  # tie rods and turned grooves, close up only
        w = d.cross(SIDE).normalized() * math.cos(TAU * i / 4 + 0.8) + SIDE * math.sin(TAU * i / 4 + 0.8)
        rod(t, "Detail", at(m * 0.12) + w * r * 1.06, at(m * 0.98) + w * r * 1.06, 0.09, 6)
    for i in range(10):
        ring_line(t, "Hardware", at(m * (0.1 + 0.085 * i)), d, r * 1.0, 0.16, 0.06, 18)


def hose(q, t, pts, r=0.34, gap=3.0, ch="Hardware", clamp="Gold"):
    """A cable with a sleeve every few studs and a nut on both ends. Close up it has a wound skin."""
    path = pipe(q, ch, [V(p) for p in pts], r, 4, 2)
    steps = [(b - a).length for a, b in zip(path, path[1:])]
    long = sum(steps)
    n = max(1, int(long / gap))
    for i in range(n + 2):
        left = min(long * i / (n + 1), long - 0.01)
        for a, b, step in zip(path, path[1:], steps):
            if left <= step:
                end = i in (0, n + 1)
                c, w = a.lerp(b, left / step), (b - a).normalized() * (0.42 if end else 0.24)
                big = r * (1.8 if end else 1.6)
                husk(q, "Detail" if end else clamp, c - w, c + w, [(0, big), (1, big)], 5, end)
                husk(t, "Detail" if end else clamp, c - w * 1.05, c + w * 1.05, [(0, r), (0.05, big * 0.9), (0.12, big * 1.04), (0.88, big * 1.04), (0.95, big * 0.9), (1, r)], 12)
                break
            left -= step
    for a, b in zip(path, path[1:]):
        f, k = along(a, b), (b - a).length
        for j in range(int(k / 0.3)):
            husk(t, ch, f @ V(0, 0, j * 0.3 + 0.04), f @ V(0, 0, j * 0.3 + 0.26), [(0, r * 1.02), (0.5, r * 1.22), (1, r * 1.02)], 10)


# ---------------------------------------------------------------- the shell plates

# Half of the cut of a plate: how far around, (across, up).
ARCH = ((0.0, 0.0, 1.0), (0.42, 0.55, 0.86), (0.76, 0.96, 0.34), (1.0, 0.98, -0.34))
US = (-1, -0.76, -0.42, 0, 0.42, 0.76, 1)


class Plate:
    """A thick plate that floats over a path. `spot(f, u)` is a point on it: f from its upper to its lower end, u from one skirt
    (-1) over the ridge (0) to the other. The skirts rise in the middle by `notch`, so that an eye can look out from under them."""

    def __init__(self, at, sizes, t0, t1, lift=(1.0, 1.0), grow=(0.86, 1.12), notch=0.0, peak=0.14, tuck=0.1, cut=ARCH, flip=1, slant=0.0):
        self.at, self.sizes, self.t0, self.t1 = at, sizes, t0, t1
        self.lift, self.grow, self.notch, self.peak, self.tuck, self.cut, self.flip, self.slant = lift, grow, notch, peak, tuck, cut, flip, slant

    def ways(self, f):
        c, d = self.at(self.t0 + (self.t1 - self.t0) * f)
        return c, d, d.cross(SIDE).normalized() * self.flip

    def spot(self, f, u):
        x = abs(u) * (1 - self.notch * max(0.0, 1 - ((f - 0.5) / 0.32) ** 2))
        g = f + self.slant * u + (1 - abs(u) ** 1.2) * (self.peak * f**3 + self.tuck * (1 - f) ** 3)
        c, _, n = self.ways(g)
        a, b = sized(self.sizes, self.t0 + (self.t1 - self.t0) * g)
        for (x0, y0, z0), (x1, y1, z1) in zip(self.cut, self.cut[1:]):
            if x <= x1:
                k = (x - x0) / (x1 - x0)
                break
        y, z = y0 + (y1 - y0) * k, z0 + (z1 - z0) * k
        big = self.grow[0] + (self.grow[1] - self.grow[0]) * f
        up = self.lift[0] + (self.lift[1] - self.lift[0]) * f
        return c + n * (up + z * b * big) + SIDE * math.copysign(1, u) * y * a * big

    def out(self, f, u):
        e = 0.03
        g, w = min(max(f, e), 1 - e), min(max(u, -1 + e), 1 - e)
        n = (self.spot(g + e, w) - self.spot(g - e, w)).cross(self.spot(g, w + e) - self.spot(g, w - e)).normalized()
        return n if n.dot(self.ways(f)[2] + SIDE * u * 2) > 0 else -n

    def over(self, f, u, h):
        return self.spot(f, u) + self.out(f, u) * h


def plate(q, t, s, ch="Primary", edge="Accent", thick=0.42, line_="Gold", rows=None, us=US, lip=0.26):
    """The plate itself, with a thin edge in another color all around, and a gold line inside that edge."""
    fs = rows or ([0, 0.24, 0.38, 0.5, 0.62, 0.76, 1] if s.notch else [0, 0.3, 0.7, 1])
    rings = []
    for f in fs:
        rings.append([tuple(s.spot(f, u)) for u in us] + [tuple(s.over(f, u, -thick)) for u in (0.97, 0.6, -0.6, -0.97)])
    q.loft(ch, FLAT, rings)
    # The upper end only has its edge close up: the plate before it hides most of it.
    for to, way in ((q, [(f, -1) for f in fs] + [(1, u) for u in us[1:-1]] + [(f, 1) for f in fs[::-1]]), (t, [(0, u) for u in us])):
        rings, pts = [], [s.spot(f, u) for f, u in way]
        for i, (f, u) in enumerate(way):
            n = s.out(f, u)
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            o = d.cross(n)
            o = o if o.dot(pts[i] - s.spot(0.5, 0)) > 0 else -o
            rings.append([tuple(pts[i] + o * x + n * h) for x, h in ((0.1, -thick - 0.08), (0.12, 0.17), (-lip, -0.06))])
        sheet(to, edge, rings)
    if line_:
        way = [(0.13 + 0.74 * i / 12, -0.86) for i in range(13)] + [(0.87, -0.86 + 1.72 * i / 16) for i in range(1, 16)]
        way += [(0.87 - 0.74 * i / 12, 0.86) for i in range(13)] + [(0.13, 0.86 - 1.72 * i / 16) for i in range(1, 16)]
        strip(t, line_, [s.spot(*w) for w in way], [s.out(*w) for w in way], 0.075, 0.08, True)


def panel(q, t, s, f0, f1, u0, u1, ch="Secondary", high=0.24, stud="Gold"):
    """A second layer that lies on a plate, with cut corners and studs. u0 and u1 on one side."""
    rows = []
    for f, x, y in ((f0, 0.22, 0.12), (f0 + (f1 - f0) * 0.22, 0, 0), (f0 + (f1 - f0) * 0.7, 0, 0), (f1, 0.3, 0.1)):
        a, b = u0 + (u1 - u0) * x, u1 - (u1 - u0) * y
        a2, b2 = a + (b - a) * 0.12, b - (b - a) * 0.12
        rows.append([tuple(s.over(f, a, -0.1)), tuple(s.over(f, a2, high)), tuple(s.over(f, b2, high)), tuple(s.over(f, b, -0.1))])
    q.loft(ch, FLAT, rows)
    for f, k in ((0.24, 0.18), (0.24, 0.82), (0.7, 0.18), (0.7, 0.82)):
        g, u = f0 + (f1 - f0) * f, u0 + (u1 - u0) * k
        bolt(t, s.over(g, u, high - 0.03), s.out(g, u), 0.13, stud)


def slit(q, t, s, f0, f1, wide=0.42):
    """An eye that is nearly shut, along the ridge of a plate: a line of light between two heavy lids."""
    fs = [f0 + (f1 - f0) * k for k in (0, 0.45, 1)]
    ways = [s.out(f, 0) for f in fs]
    with tint(lambda p: blend([WHITE, PALE, VENOM], (p - s.spot(fs[1], 0)).length / 2.4)):
        ridge(q, "Glow", [s.over(f, 0, 0.1) for f in fs], ways, [0.04, wide, 0.04], 0.16)
    d, n = s.ways(0.5)[1:]
    for k in (1, -1):
        pts = [s.over(f0 - 0.1, 0, 0.05), *(s.over(f, 0, 0.0) + SIDE * k * x - n * 0.04 for f, x in ((f0 + (f1 - f0) * 0.18, wide * 0.95), (f0 + (f1 - f0) * 0.55, wide * 1.6), (f1 - (f1 - f0) * 0.1, wide * 0.9))), s.over(f1 + 0.08, 0, 0.05)]
        ridge(q, "Accent", pts, [n] * 5, [0.03, 0.16, 0.24, 0.16, 0.03], 0.42, sink=0.1)
    for i in range(5):  # lashes, close up
        f = f0 + (f1 - f0) * (0.15 + 0.175 * i)
        for k in (1, -1):
            a, b = s.over(f, k * 0.17, 0.05), s.over(f - 0.04, k * 0.3, 0.05)
            strip(t, "Gold", [a, b], [n] * 2, 0.05, 0.07)


# ---------------------------------------------------------------- the nightmare


def eye(q, t, c, out, way, long, high):
    """An eye with a slit in it, in a thick black socket. The edge of a plate is its lid. `way` runs along the leg."""
    c, out, way = V(c), V(out).normalized(), V(way).normalized()
    up = out.cross(way).normalized()
    n = 10
    big = min(long, high)
    oval = lambda k, h, n=n: [c + way * math.cos(TAU * i / n) * long * k + up * math.sin(TAU * i / n) * high * k * (1 - 0.35 * abs(math.cos(TAU * i / n)) ** 3) + out * h for i in range(n)]

    def look(p):
        k = ((p - c).dot(way) / long) ** 2 + ((p - c).dot(up) / high) ** 2
        return blend([WHITE, PALE, VENOM, MOSS], (k**0.5 - 0.15) * 1.1)

    with tint(look):
        skin(q, "Glow", [[tuple(p) for p in oval(k, h * big)] for k, h in ((1.02, -0.4), (0.8, 0.32), (0.4, 0.55))], True)
        for i in range(22):  # rays of the iris
            w = TAU * i / 22
            pts = [c + (way * math.cos(w) * long + up * math.sin(w) * high * (1 - 0.35 * abs(math.cos(w)) ** 3)) * k + out * (h * big + 0.02) for k, h in ((0.3, 0.56), (0.55, 0.46), (0.78, 0.32))]
            with tint(WHITE if i % 2 else VENOM):
                ridge(t, "Glow", pts, [out] * 3, [0.02, 0.06, 0.03], 0.05)
    # The slit.
    f = face(c + out * big * 0.4, way, up, out)
    skin(q, "Hardware", [[tuple(f @ V(x * k, y * k, z)) for x, y in ((0, -high * 0.8), (long * 0.15, 0), (0, high * 0.8), (-long * 0.15, 0))] for k, z in ((1.0, 0), (0.9, big * 0.28))], True)
    rim_ = oval(1.1, 0.0)
    sheet(q, "Hardware", [[p + (p - c).normalized() * x + out * h for x, h in ((0.28, -0.55), (0.16, 0.3), (-0.14, 0.05))] for p in rim_], True)
    fine = oval(1.2, 0.27, 30)
    strip(t, "Gold", fine, [out] * 30, 0.07, 0.09, True)


def maw(q, t, c, out, r, teeth=7, sides=10):
    """The end of a joint: the round mouth of a nightmare. Teeth point in at a light deep in its throat."""
    c, out = V(c), V(out).normalized()
    u = V(0, 0, 1)
    v = out.cross(u)
    at = lambda w, k, h: c + (u * math.cos(w) + v * math.sin(w)) * r * k + out * h
    q.loft("Accent", along(c, c + out), [[(math.cos(TAU * i / sides) * r * k, math.sin(TAU * i / sides) * r * k, h) for i in range(sides)] for h, k in ((-0.1, 1.0), (0.38, 0.92), (0.1, 0.74))], False)
    husk(q, "Hardware", c - out * 0.1, c + out * 0.14, [(0, r * 0.84), (1, r * 0.84)], sides, True)
    with tint(lambda p: blend([WHITE, PALE, VENOM, MOSS], (p - c).length / r / 0.55)):
        husk(q, "Glow", c + out * 0.1, c + out * 0.42, [(0, r * 0.56), (0.55, r * 0.46), (1, r * 0.14)], 8, True)
    for i in range(teeth):
        w = TAU * (i + 0.5) / teeth
        pipe(q, "Gold", [at(w, 0.84, 0.22), at(w, 0.52, 0.66), at(w, 0.22, 0.58)], lambda k: (0.17 * r, 0.11 * r, 0.02)[round(k * 2)], 3, 1)
        w += TAU * 0.5 / teeth
        pipe(t, "Detail", [at(w, 0.76, 0.16), at(w, 0.6, 0.42), at(w, 0.46, 0.42)], lambda k: (0.09 * r, 0.06 * r, 0.02)[round(k * 2)], 5, 1)
    for i in range(20):
        w = TAU * i / 20
        bolt(t, at(w, 0.93, 0.33), out, 0.09, "Gold")


def joint(q, t, c, r, half, band_="Primary", teeth=7, sides=12):
    """A joint across the leg: a black drum with armored bands and gold lines, and a mouth on both ends."""
    c = V(c)
    lathe(q, "Hardware", c - SIDE * half, c + SIDE * half, [(0, r * 0.9), (1, r * 0.9)], sides)
    for s in (1, -1):
        f = c + SIDE * s * half * 0.68
        husk(q, band_, f - SIDE * half * 0.26, f + SIDE * half * 0.26, [(0, r * 0.88), (0.12, r * 1.06), (0.88, r * 1.06), (1, r * 0.88)], sides)
        ring_line(t, "Accent", f, SIDE, r * 1.055, 0.36, 0.13, 24)
        ring_line(q, "Gold", c + SIDE * s * half * 0.3, SIDE, r * 0.88, 0.4, 0.2, sides)
        maw(q, t, c + SIDE * s * half, SIDE * s, r * 0.96, teeth, sides)
        for i in range(12):
            w = TAU * (i + 0.5) / 12
            o = V(math.cos(w), 0, math.sin(w))
            bolt(t, f + o * r * 1.02 + SIDE * half * (0.16 if i % 2 else -0.16), o, 0.13, "Gold")
        for i in range(16):
            w = TAU * i / 16
            o = V(math.cos(w), 0, math.sin(w))
            beam(t, "Detail", c + o * r * 0.88 + SIDE * s * half * 0.09, c + o * r * 0.88 + SIDE * s * half * 0.24, 0.12, 0.12)
    ring_line(q, "Detail", c, SIDE, r * 0.88, 0.6, 0.24, sides)


def bone(q, t, a, b, ch="Primary", count=6, start=2.8, stop=2.6, wide=1.0):
    """The spine of the blade: black vertebrae with a red edged plate on both flanks, light between them, and a thorn on the inside."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    n = d.cross(SIDE).normalized()
    long = (b - a).length
    bar(q, "Hardware", a + d * 1.2, b - d * 0.8, 0.8 * wide, 0.85)
    step = (long - start - stop) / count
    for i in range(count):
        c = a + d * (start + step * (i + 0.5))
        k = 1 - 0.2 * i / count
        w, h = 1.35 * wide * k, 1.4 * k
        q.loft("Hardware", FLAT, [[tuple(c + d * x + SIDE * y * w * m + n * z * h * m) for y, z in box(-1, -1, 1, 1, 0.35)] for x, m in ((-1.3, 0.8), (-0.6, 1.0), (1.25, 0.9))])
        for s in (1, -1):
            f = face(c + SIDE * s * w, d, n, SIDE * s)
            shape = [(-1.4, -0.3 * h), (-0.55, -1.02 * h), (1.2, -0.72 * h), (0.75, 0), (1.2, 0.72 * h), (-0.55, 1.02 * h), (-1.4, 0.3 * h)]
            for ch_, g, z0, z1 in (("Accent", 1.13, -0.1, 0.16), (ch, 1.0, 0.0, 0.36)):
                skin(q, ch_, [[tuple(f @ V(x * m, y * m, z)) for x, y in shape] for z, m in ((z0, g), (z1, g * 0.94))], True)
            for x, y in ((-0.85, 0.0), (-0.3, 0.6 * h), (-0.3, -0.6 * h)):
                bolt(t, f @ V(x, y, 0.35), SIDE * s, 0.13, "Gold")
            for y in (0.28, -0.28):
                strip(t, "Gold", [f @ V(-0.5, y * h, 0.35), f @ V(0.55, y * h * 0.8, 0.35)], [SIDE * s] * 2, 0.05, 0.05)
        talon(q, [c - n * h * 0.8 - d * 0.3, c - n * (h + 0.75) + d * 0.1, c - n * (h + 1.05) + d * 1.1], 0.6, sides=3)
        if i < count - 1:
            m = c + d * step / 2
            with tint(lambda p, m=m: blend([PALE, VENOM, MOSS], (p - m).length / 1.7)):
                bar(q, "Glow", m - d * 0.4, m + d * 0.4, w * 0.8, h * 0.8)
                for z in (-0.5, 0, 0.5):  # bars over the light, close up
                    for s in (1, -1):
                        bar(t, "Detail", m - d * 0.42 + n * z * h + SIDE * s * w * 0.8, m + d * 0.42 + n * z * h + SIDE * s * w * 0.8, 0.07, 0.07)


def rear(q, t, ring="Accent"):
    """The round bearing on the mech, out to the edge of the block."""
    a, x = V(-15, 0, 0), V(1, 0, 0)
    lathe(q, "Hardware", a + x * 0.25, a + x * 2.0, [(0, 3.05), (0.12, 3.3), (0.6, 3.3), (1, 2.3)], 12)
    husk(q, ring, a + x * 0.72, a + x * 1.08, [(0, 3.2), (0.2, 3.5), (0.8, 3.5), (1, 3.2)], 12)
    ring_line(t, "Gold", a + x * 1.45, x, 3.1, 0.4, 0.2, 12)
    lathe(q, "Gold", a, a + x * 0.4, [(0, 2.0), (0, 2.4), (1, 2.5), (1, 1.9), (0, 2.0)], 12)
    lathe(q, "Detail", a, a + x * 0.4, [(0, 0.85), (1, 1.15)], 8)
    for i in range(6):
        w = TAU * (i + 0.5) / 6
        o = V(0, math.cos(w), math.sin(w))
        bar(q, "Hardware", a + x * 0.3 + o * 0.9, a + x * 0.3 + o * 2.05, 0.22, 0.22)
        for k in (0, 1):
            w2 = TAU * (i + 0.5 * k) / 6
            o2 = V(0, math.cos(w2), math.sin(w2))
            bolt(t, a + x * 0.3 + o2 * 2.78, -x, 0.17, "Detail")
            bolt(t, a + x * 0.16 + V(0, math.cos(w2 + 0.2), math.sin(w2 + 0.2)) * 2.2, V(1, 0, 0), 0.1, "Hardware")
    for i in range(24):
        w = TAU * i / 24
        o = V(0, math.cos(w), math.sin(w))
        beam(t, "Detail", a + x * 1.15 + o * 3.28, a + x * 1.35 + o * 3.28, 0.16, 0.1)


def lug_(q, t, a, b, w, ch="Hardware"):
    """A bracket from the frame to a pin, with a foot."""
    a, b = V(a), V(b)
    d = (b - a).normalized()
    bar(q, ch, a, b, w, w * 0.8, True)
    bar(q, "Detail", a - d * 0.1, a + d * 0.55, w * 1.3, w * 1.15, True)
    for s in (1, -1):
        for f in (0.45, 0.7):
            bolt(t, a.lerp(b, f) + SIDE * s * w, SIDE * s, 0.16, "Gold")


# ---------------------------------------------------------------- this leg

ARC = line([(-8.7, 18.0), (-4.0, 16.7), (0.4, 13.7), (3.7, 9.2), (5.9, 4.0), (7.1, -0.9), (7.5, -4.2)], 8)
BODY = [(0.16, 0.16), (1.1, 0.95), (1.85, 1.45), (2.1, 1.65), (1.95, 1.5), (1.4, 1.1), (0.2, 0.2)]
SHELLS = [(0.5, 0.5), (1.9, 1.3), (2.75, 1.75), (3.1, 2.0), (2.75, 1.85), (2.1, 1.4), (1.1, 0.8)]


def ghost_body(q, t, at, sizes, t0, t1, rows, turns=2.2, steps=16):
    """The light itself: a dark body with veins, and bright strands that wind around it."""

    def ring_(u, sides):
        c, d = at(u)
        n = d.cross(SIDE).normalized()
        a, b = sized(sizes, u)
        return [tuple(c + SIDE * a * math.cos(TAU * i / sides) + n * b * math.sin(TAU * i / sides)) for i in range(sides)]

    with tint(ghost):
        q.loft("Glow", FLAT, [ring_(t0 + (t1 - t0) * i / rows, 7) for i in range(rows + 1)])
    for k in range(6):
        pts, far = [], k > 1
        count = steps if not far else steps * 2
        for i in range(count + 1):
            u = t0 + (t1 - t0) * (0.03 + 0.94 * i / count)
            c, d = at(u)
            n = d.cross(SIDE).normalized()
            a, b = sized(sizes, u)
            w = TAU * (k / 2 + turns * i / count) if not far else TAU * (k / 4 - turns * 0.7 * i / count) + 0.5 * math.sin(i * 0.9 + k)
            pts.append(c + (SIDE * a * math.cos(w) + n * b * math.sin(w)) * 1.04)
        with tint(PALE if far else WHITE):
            pipe(t if far else q, "Glow", pts, lambda u, far=far: 0.05 + (0.09 if far else 0.24) * math.sin(math.pi * u) ** 0.6, 3 if not far else 5, 1)


def ribs(q, s, body, f, long=1.0, r=0.5, wide=1.0):
    """A pair of the crawler's own legs: they start under the skirts of a plate and close around the light."""
    c, d, n = s.ways(f)
    a, b = sized(body, s.t0 + (s.t1 - s.t0) * f)
    for k in (1, -1):
        root = s.over(f, k * 0.86, -0.3)
        y = abs(root.y)
        pts = bow(root, V(c.x, k * (y + 2.0 * wide), c.z) - n * b * 1.7, V(c.x, k * a * 0.55, c.z) - n * (b + 1.5 * long) + d * 0.6 * long, 3)
        talon(q, pts, r)


def pillars(q, s, body, spots):
    """The beams of light that carry a plate."""
    for f in spots:
        c, _, n = s.ways(f)
        b = sized(body, s.t0 + (s.t1 - s.t0) * f)[1]
        with tint(PALE):
            husk(q, "Glow", c + n * b * 0.7, s.over(f, 0, -0.3), [(0, 0.75), (0.5, 0.3), (1, 0.6)], 5)


def shell_plate(q, t, at, sizes, t0, t1, notch, lift, cuts=True, thorn=1.0, **more):
    s = Plate(at, sizes, t0, t1, lift=lift, notch=notch, **more)
    plate(q, t, s)
    top = 0.74
    for k in (1, -1):
        panel(q, t, s, 0.2, 0.84, k * (0.33 if cuts else 0.13), k * (0.74 if cuts else top))
    if cuts:
        slit(q, t, s, 0.22, 0.74)
    if thorn:
        c, d, n = s.ways(1.0)
        p = s.spot(0.93, 0)
        talon(q, [p - d * 0.9 - n * 0.25, p + n * 0.55 * thorn + d * 0.35 * thorn, p + n * 0.8 * thorn + d * 1.7 * thorn], 0.46 * thorn**0.5)
    return s


def thigh(q, t):
    rear(q, t)
    joint(q, t, HIP, 2.0, 3.6, teeth=6, sides=10)
    bar(q, "Hardware", HIP, KNEE, 1.1, 1.05)
    path = line([HIP + WAY * u + RISE * h for u, h in ((0.0, 1.5), (3.6, 2.2), (7.6, 2.2), (11.4, 0.9))])
    body = [(1.0, 0.8), (2.3, 1.5), (2.2, 1.5), (0.9, 0.8)]
    sizes = [(2.6, 1.6), (3.5, 2.1), (3.4, 2.1), (2.3, 1.4)]
    ghost_body(q, t, path, body, 0.0, 1.0, 9, 1.4, 8)
    for t0, t1, notch in ((0.0, 0.26, 0.0), (0.32, 0.68, 0.42), (0.745, 0.96, 0.0)):
        s = shell_plate(q, t, path, sizes, t0, t1, notch, (0.45, 1.0), cuts=bool(notch), thorn=0.8 if t1 < 0.9 else 0)
        pillars(t, s, body, (0.5,))
        if t0 < 0.7:
            ribs(q, s, body, 0.9, 0.3, 0.45, 0.6)
        if notch:
            c, d, n = s.ways(0.5)
            for k in (1, -1):
                eye(q, t, c + SIDE * k * 2.35 - n * 0.3, SIDE * k + n * 0.2, d, 1.75, 1.2)
    # What drives the knee: two rams under the bone, on brackets with a shaft, and a cable on each flank.
    a, b = HIP + V(1.8, 0, -3.1), KNEE + V(-2.0, 0, -3.4)
    lug_(q, t, HIP + V(1.0, 0, -0.8), a, 0.7)
    lug_(q, t, KNEE - WAY * 1.9, b, 0.7)
    for k in (1, -1):
        ram(q, t, a + SIDE * k * 1.45, b + SIDE * k * 1.45, 0.6)
        hose(q, t, [HIP + V(0.9, k * 2.6, -1.9), HIP + V(4.2, k * 2.7, -1.2), HIP + V(7.6, k * 2.3, 1.0), KNEE + V(-2.2, k * 1.9, -1.0)], 0.32)
    for i in range(3):  # keys under the bone
        c = HIP + WAY * (4.0 + 2.5 * i)
        bar(q, "Detail", c - WAY * 0.45, c + WAY * 0.45, 1.35, 1.3, True)
        beam(t, "Gold", c - WAY * 0.22 - RISE * 1.3, c + WAY * 0.22 - RISE * 1.3, 0.7, 0.2, 0.1)


def arm(q, t, a, tt, w=0.8):
    """An arm from the knee that ends in a clamp around the light."""
    c, d = ARC(tt)
    n = d.cross(SIDE).normalized()
    ga, gb = sized(BODY, tt)
    hoop_(q, "Hardware", c, d, ga, gb, 0.6, 0.5, 9)
    hoop_(q, "Gold", c, d, ga + 0.4, gb + 0.4, 0.22, 0.26, 9)
    a, b = V(a), c - n * (gb + 0.3)
    way = (b - a).normalized()
    bar(q, "Hardware", a, b, w, w)
    beam(q, "Detail", b - way * 0.9, b + way * 0.2, w * 1.3, w * 1.25, 0.25)
    up = way.cross(SIDE).normalized()
    long = (b - a).length
    for s in (1, -1):
        f = face(a.lerp(b, 0.5) + SIDE * s * w, way, up, SIDE * s)
        shape = [(-long * 0.42, -0.6), (long * 0.28, -0.95), (long * 0.36, 0), (long * 0.28, 0.95), (-long * 0.42, 0.6)]
        for ch, g, z0, z1 in (("Accent", 1.0, -0.1, 0.18), ("Primary", 0.86, 0.0, 0.42)):
            skin(q, ch, [[tuple(f @ V(x * (0.95 if g < 1 else 1), y * g * m, z)) for x, y in shape] for z, m in ((z0, 1.1), (z1, 1.0))], True)
        for x in (-0.3, 0.0, 0.24):
            bolt(t, f @ V(x * long, 0, 0.4), SIDE * s, 0.16, "Gold")


def scythe(q, t):
    """The long blade that rises from the ankle: four pieces that overlap like the leg of a crab, split by a vein of light."""
    at = line([(12.0, -12.4), (12.05, -8.0), (12.2, -2.0), (12.8, 3.6), (14.3, 9.9)], 8)
    sizes = [(1.0, 0.9), (1.75, 1.35), (1.8, 1.4), (1.25, 1.05), (0.05, 0.05)]
    cut = [(0.0, 1.0), (1.0, 0.34), (0.6, 0.12), (0.6, -0.12), (1.0, -0.34), (0.0, -1.0)]
    cut += [(-y, z) for y, z in cut[-2:0:-1]]

    def ring_(u, k):
        c, d = at(u)
        n = d.cross(SIDE).normalized()
        a, b = sized(sizes, u)
        return [tuple(c + SIDE * y * a * k + n * z * b * k) for y, z in cut]

    with tint(lambda p: blend([VENOM, PALE, WHITE, PALE], (p.z + 12) / 21)):
        for s in (1, -1):
            pts = [at(u)[0] + SIDE * s * sized(sizes, u)[0] * 0.62 for u in (0.03, 0.2, 0.4, 0.6, 0.78, 0.92)]
            pipe(q, "Glow", pts, lambda u: 0.32 - 0.22 * u, 4, 1)
    for i, (u0, u1) in enumerate(((0.0, 0.26), (0.25, 0.49), (0.48, 0.71), (0.7, 1.0))):
        last = i == 3
        steps = ((0.0, 0.84), (0.12, 0.96), (0.5, 1.0), (1.0, 1.0)) if last else ((0.0, 0.84), (0.12, 0.97), (0.9, 1.14), (1.0, 1.02))
        q.loft("Primary", FLAT, [ring_(u0 + (u1 - u0) * f, k) for f, k in steps])
        for j in (0, 5):  # the two cutting edges
            pts = [V(*ring_(u0 + (u1 - u0) * f, k)[j]) for f, k in steps]
            ways = [(p - at(u0 + (u1 - u0) * f)[0]).normalized() for p, (f, _) in zip(pts, steps)]
            if last:
                pts, ways = pts[:3] + [at(0.99)[0]], ways[:3] + [ways[2]]
            ridge(q, "Accent", pts, ways, [0.24, 0.24, 0.24, 0.24 if not last else 0.08], 0.24, sink=0.12)
        if not last:
            c, d = at(u1 - 0.02)
            n = d.cross(SIDE).normalized()
            b = sized(sizes, u1)[1]
            side = n if n.x > 0 else -n
            talon(q, bow(c + side * b * 0.75 - d * 1.2, c + side * (b + 0.35) - d * 0.4, c + side * (b + 0.12) + d * 1.3), 0.4)
            pts = [V(*p) for p in ring_(u0 + (u1 - u0) * 0.9, 1.14)]
            c, d = at(u0 + (u1 - u0) * 0.9)
            for half in (pts[0:2], pts[4:6], pts[5:7], pts[9:] + pts[:1]):  # gold lines across the end of a piece
                strip(t, "Gold", half, [(p - c).normalized() for p in half], 0.11, 0.12)
            c, d = at(u0 + (u1 - u0) * 0.5)
            a, b = sized(sizes, u0 + (u1 - u0) * 0.5)
            m = d.cross(SIDE).normalized()
            for s in (1, -1):  # a clasp over the vein
                bar(q, "Gold", c + SIDE * s * a * 0.95 - m * b * 0.42, c + SIDE * s * a * 0.95 + m * b * 0.42, 0.22, 0.28, True)
        # A second layer on each of its four faces, with a gold line on it.
        for j, far in ((1, 0), (4, 5), (9, 0), (6, 5)):
            rows = []
            for f in (0.24, 0.8) if not last else (0.16, 0.72):
                near_, edge_ = (V(*ring_(u0 + (u1 - u0) * f, 1 + 0.12 * f if not last else 1.0)[i]) for i in (j, far))
                rows.append((near_.lerp(edge_, 0.16), near_.lerp(edge_, 0.66)))
            up = (rows[0][1] - rows[0][0]).cross(rows[1][0] - rows[0][0]).normalized()
            up = up if up.dot(rows[0][0] - at(u0 + (u1 - u0) * 0.24)[0]) > 0 else -up
            mid = (rows[0][0] + rows[0][1] + rows[1][0] + rows[1][1]) / 4
            four = [rows[0][0], rows[0][1], rows[1][1], rows[1][0]]
            skin(q, "Secondary", [[p + (mid - p) * g + up * h for p in four] for g, h in ((0.0, -0.1), (0.08, 0.16))], True)
            strip(t, "Gold", [(rows[0][0] + rows[0][1]) / 2 * 0.86 + mid * 0.14 + up * 0.15, (rows[1][0] + rows[1][1]) / 2 * 0.86 + mid * 0.14 + up * 0.15], [up] * 2, 0.06, 0.06)
    # Two stays from the spine hold it.
    for f, u in ((0.72, 0.42), (0.86, 0.2)):
        a = KNEE.lerp(ANKLE, f)
        b = at(u)[0] - V(sized(sizes, u)[1] * 0.7, 0, 0)
        bar(q, "Hardware", a, b, 0.62, 0.6)
        for ch, f in (("Gold", 0.66), ("Detail", 0.42)):
            husk(q, ch, a.lerp(b, f - 0.07), a.lerp(b, f + 0.07), [(0, 0.86), (0.2, 1.02), (0.8, 1.02), (1, 0.86)], 6)


PLATES = (  # from, to, how far its skirts rise for an eye, how high it floats at both ends, the size of its thorn
    (0.03, 0.17, 0.0, (0.3, 0.75), 0.7),
    (0.225, 0.365, 0.42, (0.6, 1.25), 0.9),
    (0.425, 0.59, 0.45, (0.8, 1.5), 1.1),
    (0.65, 0.78, 0.42, (0.7, 1.35), 0.9),
    (0.835, 0.945, 0.0, (0.5, 0.95), 0.6),
)


def shin(q, t):
    joint(q, t, KNEE, 2.7, 3.7)
    bone(q, t, KNEE, ANKLE)
    ghost_body(q, t, ARC, BODY, 0.02, 0.98, 16, 2.3, 14)
    arm(q, t, KNEE + V(0.2, 0, 1.4), 0.395)
    arm(q, t, KNEE + V(1.6, 0, 0.2), 0.62)
    for i, (t0, t1, notch, lift, thorn) in enumerate(PLATES):
        s = shell_plate(q, t, ARC, SHELLS, t0, t1, notch, lift, i in (1, 2, 3), thorn)
        pillars(t, s, BODY, (0.2, 0.75) if notch else (0.5,))
        if notch:
            c, d, n = s.ways(0.5)
            a, b = sized(BODY, (t0 + t1) / 2)
            big = 1.12 if i == 2 else 0.92
            for k in (1, -1):
                eye(q, t, c + SIDE * k * (a + 0.12), SIDE * k + n * 0.12, d, (0.95 * b + 0.35) * big, 0.82 * b * big)
            ribs(q, s, BODY, 0.02, 0.9)
            ribs(q, s, BODY, 0.95, 0.9)
        elif i:
            ribs(q, s, BODY, 0.5, 0.7, 0.42, 0.7)
    # The horn at its upper end.
    c, d = ARC(0.05)
    talon(q, [c + d * 1.6, c - d * 0.2, c - d * 1.8 + V(0, 0, 0.15), V(-10.2, 0, 19.7)], 0.8, sides=6)
    # What bends it: two rams on the inside, and a cable on each flank of the spine.
    a, b = KNEE + V(-1.0, 0, -3.5), KNEE.lerp(ANKLE, 0.62) + V(-2.8, 0, -1.8)
    lug_(q, t, KNEE + V(-0.3, 0, -1.6), a, 0.7)
    lug_(q, t, KNEE.lerp(ANKLE, 0.66), b, 0.7)
    for k in (1, -1):
        ram(q, t, a + SIDE * k * 1.6, b + SIDE * k * 1.6, 0.62)
        n = -OUT
        hose(q, t, [KNEE + SHIN * 2.4 + SIDE * k * 1.6 + n * 1.0, KNEE + SHIN * 7 + SIDE * k * 1.95 + n * 1.35, KNEE + SHIN * 15 + SIDE * k * 1.8 + n * 1.25, ANKLE - SHIN * 2.2 + SIDE * k * 1.3 + n * 0.6], 0.3)
    scythe(q, t)
    # A cuff over the ankle.
    c = ANKLE - SHIN * 2.7
    hoop_(q, "Primary", c, SHIN, 1.35, 1.4, 0.8, 0.55, 10)
    hoop_(q, "Accent", c, SHIN, 1.85, 1.9, 0.24, 0.2, 10)


def foot(q, t):
    joint(q, t, ANKLE, 1.8, 2.9, teeth=6, sides=10)
    d = (TIP - ANKLE).normalized()
    n = d.cross(SIDE).normalized()
    at = line([ANKLE + d * 0.4, ANKLE + d * 2.6, ANKLE + d * 5.0 + n * 0.05, TIP], 6)
    # The talon: a black keel with a red edge in front and behind and a vein of light on each flank.
    sizes = [(1.3, 1.3), (1.45, 1.5), (0.95, 1.1), (0.04, 0.04)]
    cut = [(0.0, 1.0), (0.95, 0.3), (0.62, 0.1), (0.62, -0.14), (0.95, -0.32), (0.0, -1.0)]
    cut += [(-y, z) for y, z in cut[-2:0:-1]]

    def ring_(u, k=1.0):
        c, w = at(u)
        m = w.cross(SIDE).normalized()
        a, b = sized(sizes, u)
        return [tuple(c + SIDE * y * a * k + m * z * b * k) for y, z in cut]

    q.loft("Hardware", FLAT, [ring_(u) for u in (0.0, 0.3, 0.65, 1.0)])
    with tint(lambda p: blend([WHITE, PALE, VENOM], (ANKLE - p).length / 7)):
        for s in (1, -1):
            pipe(q, "Glow", [at(u)[0] + SIDE * s * sized(sizes, u)[0] * 0.68 for u in (0.1, 0.34, 0.58, 0.86)], lambda u: 0.34 - 0.24 * u, 4, 1)
    for j in (0, 5):
        us = (0.05, 0.3, 0.55, 0.78, 0.98)
        pts = [V(*ring_(u, 1.0)[j]) for u in us]
        ridge(q, "Accent", pts, [(p - at(u)[0]).normalized() for p, u in zip(pts, us)], [0.3, 0.3, 0.26, 0.2, 0.06], 0.26, sink=0.14)
    # Two plates in front, one over the other, and one behind.
    cut2 = [(x, y, z if x < 1 else 0.02) for x, y, z in ARCH]
    for u0, u1, grow, flip in ((0.02, 0.36, (1.0, 1.22), 1), (0.33, 0.55, (0.96, 1.12), 1), (0.04, 0.44, (0.95, 1.18), -1)):
        s = Plate(at, [(a * 1.12, b) for a, b in sizes], u0, u1, lift=(0.05, 0.12), grow=grow, peak=0.5, tuck=0.0, flip=flip, cut=cut2)
        plate(q, t, s, rows=[0, 0.55, 1], us=(-1, -0.7, 0, 0.7, 1), thick=0.3, lip=0.2)
        for k in (1, -1):
            panel(t, t, s, 0.18, 0.8, k * 0.16, k * 0.7, high=0.18)
    # Dew claws beside the ankle.
    for s in (1, -1):
        r = ANKLE + SIDE * s * 2.0 + d * 1.5
        talon(q, bow(r - n * 0.4, r + d * 1.4 - n * 1.2 + SIDE * s * 0.8, r + d * 2.9 - n * 0.6 - SIDE * s * 0.2, 3), 0.52)


def make(name, paints, shine, thigh_, shin_, foot_, table=MESHES):
    b = Remake(name, (30, 12, 40), paints, table)
    b.shine = shine
    TINTS.clear()
    TREE[0] = None
    for node, build_it in (("thigh", thigh_), ("shin", shin_), ("foot", foot_)):
        q, t = b.node(f"keep{node}", soft=0), b.node(f"trim{node}", soft=0, ornament=True)
        # One bolt of each color that is neither: a mesh of nothing but kept and close-up faces would keep the close-up ones,
        # torn to shards, in the far model.
        plain = b.node(node, soft=0)
        NODES[:] = [q, t, plain]
        build_it(q, t)
        at, half = {"thigh": (HIP, 3.5), "shin": (KNEE, 3.7), "foot": (ANKLE, 2.9)}[node]
        for i, ch in enumerate(("Primary", "Secondary", "Gold", "Detail", "Glow")):
            a = TAU * i / 5
            with tint(PALE):
                bolt(plain, at + SIDE * half * 0.98 + V(math.cos(a), 0, math.sin(a)) * 0.4, SIDE, 0.12, ch)
    return b


def build():
    return make("ForbiddenSpiderLeg", PAINTS, SHINE, thigh, shin, foot)
