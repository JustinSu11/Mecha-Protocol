"""Crag Walker: a thin, high arched spider leg whose thigh is a crag of mossy boulders with teal crystals in its cracks, strapped
with bronze, over a column of slate slabs and a stone-ringed stake.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0),
knee (1.5,0,13.6), ankle (11.2,0,-6.5), tip (14.2,0,-20).

The other two Colossus arched legs use the small pieces of this one. The shapes are built low and clean into `keep` nodes, so
the far model is the whole model; rivets, pebbles and chips that only show close up are in `trim` nodes."""

import random

from kit.remake import *  # noqa: F403
from mathutils.bvhtree import BVHTree

GRADE = "Colossus"
PLAIN = 10400
PAINTS = dict(
    Primary="#5d7a4c",  # moss
    Secondary="#787f7b",  # slate
    Accent="#bd9254",  # bronze
    Hardware="#17191d",
    Detail="#8d8f92",
    Glow="#1ec8a8",
)
GLOW = "#1ec8a8"

V = Vector
SIDE = V((0, 1, 0))


def meshes():
    out = {}
    for node in ("thigh", "shin", "foot"):
        for channel, holds in (("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent",)),
                               ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",))):
            out[f"{channel}.{node.title()}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    return out


MESHES = meshes()


def P(x, z, y=0.0):
    return V((x, y, z))


HIP, KNEE, ANKLE, TIP = P(-15, 0), P(1.5, 13.6), P(11.2, -6.5), P(14.2, -19.95)


class Seg:
    """A straight piece of the leg in its side view: t along it, h out of its outer face, y sideways."""

    def __init__(self, a, b):
        self.a = V(a)
        self.u = (V(b) - self.a).normalized()
        n = V((-self.u.z, 0, self.u.x))
        self.n = n if n.x * 0.3 + n.z > 0 or n.x > 0.7 else -n
        self.long = (V(b) - self.a).length

    def __call__(self, t, h=0.0, y=0.0):
        return self.a + self.u * t + self.n * h + SIDE * y


THIGH = Seg(P(-13.0, 0.0), KNEE)
SHIN = Seg(KNEE, ANKLE)


# ---------------------------------------------------------------- shapes


def prism(k, ch, seg, outline, y0, y1, c=0.18):
    """A slab with cut edges: its (t, h) outline in the side view of `seg`, from y0 to y1 sideways."""
    pts = [Vector((t, h)) for t, h in outline]
    mid = sum(pts, Vector((0, 0))) / len(pts)

    def ring_(y, cut):
        out = []
        for p in pts:
            d = p - mid
            q = p - Vector((math.copysign(min(cut, abs(d.x) * 0.5), d.x), math.copysign(min(cut, abs(d.y) * 0.5), d.y)))
            out.append(tuple(seg(q.x, q.y, y)))
        return out

    lo, hi = min(y0, y1), max(y0, y1)
    rings = [ring_(lo, c), ring_(lo + c, 0), ring_(hi - c, 0), ring_(hi, c)]
    if lo > 0:  # a plate on a flank shows no cut edge on its buried side
        rings = [ring_(lo, 0)] + rings[2:]
    elif hi < 0:
        rings = rings[:2] + [ring_(hi, 0)]
    k.loft(ch, FLAT, rings)


def oct2(t0, t1, h0, h1, c=0.6):
    c = min(c, (t1 - t0) * 0.3, (h1 - h0) * 0.3)
    return [(t0 + c, h0), (t1 - c, h0), (t1, h0 + c), (t1, h1 - c), (t1 - c, h1), (t0 + c, h1), (t0, h1 - c), (t0, h0 + c)]


def bolt(q, at, way, r=0.34, ch="Accent"):
    """A flush bolt: a pyramid with a flat top."""
    at, way = V(at), V(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    bm = q.mesh[ch]
    low, top = ([bm.verts.new(at + way * h + (u * x + v * y) * r * k) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for h, k in ((-0.1, 1.1), (0.3, 0.72)))
    for i in range(4):
        bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
    bm.faces.new(top)


def rivet_(q, at, way, r=0.26, ch="Accent"):
    """A round rivet, only for close up."""
    at, way = V(at), V(way).normalized()
    q.turned(ch, at - way * 0.15, at + way * r, [(0, r), (0.6, r), (0.85, r * 0.75), (1, r * 0.3)], 8)


def pin(k, ch, a, b, r, sides=10, c=0.14):
    long = (V(b) - V(a)).length
    c = min(c, long * 0.3, r * 0.5)
    k.turned(ch, a, b, [(0, r - c), (c / long, r), (1 - c / long, r), (1, r - c)], sides)


def bar(k, ch, a, b, w, y):
    a, b = V(a), V(b)
    n = (b - a).normalized().cross(SIDE).normalized()
    c = min(w, y) * 0.3
    sec = [(-w + c, -y), (w - c, -y), (w, -y + c), (w, y - c), (w - c, y), (-w + c, y), (-w, y - c), (-w, -y + c)]
    k.loft(ch, FLAT, [[tuple(p + n * i + SIDE * j) for i, j in sec] for p in (a, b)])


def hose(k, pts, r=0.3, every=2.9):
    """A black hose with a bronze clamp every few studs and a fitting on both ends."""
    path = pipe(k, "Hardware", [V(p) for p in pts], r, 4, 2)
    gone = 0.8
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.2:
            gone = 0.0
            d = (b - a).normalized()
            k.turned("Accent", b - d * 0.24, b + d * 0.24, [(0, r + 0.18), (1, r + 0.18)], 6)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        d = (f - e).normalized()
        k.turned("Detail", e - d * 0.15, e + d * 0.75, [(0, r + 0.22), (1, r + 0.22)], 6)


def ram(k, a, b, r=0.6):
    """A ram: stone-gray sleeve, bright rod, bronze collars and an eye at each end."""
    a, b = V(a), V(b)
    d = b - a
    pin(k, "Secondary", a + d * 0.05, a + d * 0.56, r, 8)
    pin(k, "Accent", a + d * 0.47, a + d * 0.57, r * 1.25, 8, 0.08)
    pin(k, "Accent", a + d * 0.14, a + d * 0.22, r * 1.2, 8, 0.08)
    k.turned("Detail", a + d * 0.54, a + d * 0.96, [(0, r * 0.58), (1, r * 0.58)], 8)
    pin(k, "Hardware", a + d * 0.76, a + d * 0.83, r * 0.85, 8, 0.08)
    for e in (a, b):
        pin(k, "Hardware", e - SIDE * r * 1.25, e + SIDE * r * 1.25, r * 0.95, 8)
        for s in (1, -1):
            bolt(k, e + SIDE * s * r * 1.2, SIDE * s, r * 0.6, "Accent")


def crystal(q, at, way, long, r, sides=5):
    """A pointed teal crystal that grows out of a crack."""
    at, way = V(at), V(way).normalized()
    q.turned("Glow", at - way * 0.3, at + way * long, [(0, r * 0.75), (0.7, r), (1, 0.06)], sides)


def cluster(k, m, at, way, size=1.0, spread=SIDE):
    at, way, spread = V(at), V(way).normalized(), V(spread).normalized()
    other = way.cross(spread).normalized()
    crystal(k, at, way, 2.3 * size, 0.55 * size)
    crystal(k, at + spread * 0.6 * size, way + spread * 0.55, 1.6 * size, 0.42 * size)
    crystal(k, at - spread * 0.55 * size, way - spread * 0.5 + other * 0.25, 1.35 * size, 0.38 * size)
    for i, (a, b) in enumerate(((0.3, 0.7), (-0.4, -0.7), (0.8, -0.3), (-0.8, 0.35))):
        crystal(m, at + spread * a * size + other * b * size, way + spread * a * 0.7 + other * b * 0.7, (0.85 + 0.1 * i) * size, 0.22 * size)


# (cos, sin) of a squarish cross-section with cut corners: across h and y.
SHAPE = [(1.0, 0.0), (0.92, 0.55), (0.6, 0.93), (0.0, 1.0), (-0.62, 0.92), (-0.95, 0.5), (-1.0, -0.05), (-0.9, -0.6), (-0.55, -0.95), (0.05, -1.0),
         (0.62, -0.9), (0.93, -0.52)]


def rock(k, seg, rings, seed, ch="Secondary", jit=0.09):
    """A faceted boulder along `seg`: rings of (t, h of its middle, half height, half width). Returns its corners, as
    (t, h of the middle, [(h, y) from the middle]) for each ring, so that moss can lie on them."""
    rnd = random.Random(seed)
    ridge = [1.06 if i % 2 == 0 else 1.0 - rnd.uniform(0.6, 1.6) * jit for i in range(7)]  # the same all along: long edges
    ridge[0] = 1.0
    made = []
    for t, h, hh, hy in rings:
        pts = []
        for i, f in enumerate(ridge):
            a = TAU * i / 7
            c, d = math.cos(a), math.sin(a)
            box_ = 1.0 / max(abs(c), abs(d)) ** 0.3
            g = min(1.07, f * rnd.uniform(1 - jit * 0.8, 1 + jit * 0.35))
            pts.append((c * box_ * hh * g, d * box_ * hy * g))
        made.append((t + rnd.uniform(-0.2, 0.2), h, pts))
    k.loft(ch, FLAT, [[tuple(seg(t, h + a, b)) for a, b in pts] for t, h, pts in made])
    return made


def moss(k, seg, made, seed, lift=1.08, drop=(2, 3), thick=0.45, ch="Primary"):
    """A thick ragged carpet over the outer face of a boulder, with tongues that hang down its flanks."""
    rnd = random.Random(seed)
    rings = []
    for n, (t, h, pts) in enumerate(made):
        low = drop[n % len(drop)]
        t += -0.14 if n == 0 else 0.14 if n == len(made) - 1 else 0.0  # its ends never lie in the rock's
        arc_ = [pts[j % 7] for j in range(-low, low + 1)]
        outer = [(a * lift + 0.15, b * lift) for a, b in arc_]
        inner = [(a * (1 - thick / 3), b * (1 - thick / 3)) for a, b in reversed(arc_)]
        def even(p, m=5):  # the same number of points on every ring
            return [p[round(x * (len(p) - 1) / (m - 1))] for x in range(m)]
        rings.append([tuple(seg(t, h + a, b)) for a, b in even(outer) + even(inner)])
    k.loft(ch, FLAT, rings)


def band(k, m, seg, t, h, hh, hy, wide=0.9, ch="Accent", grow=1.2):
    """A forged strap around a boulder, with a keystone lock on each flank."""
    k.loft(ch, FLAT, [[tuple(seg(t + d, h + a * hh * grow, b * hy * grow)) for a, b in SHAPE] for d in (-wide / 2, wide / 2)])
    for s in (1, -1):
        y = s * hy * grow
        prism(k, "Hardware", seg, oct2(t - 0.95, t + 0.95, h - 1.0, h + 1.0, 0.35), y - s * 0.35, y + s * 0.35, 0.1)
        bolt(k, seg(t, h, y + s * 0.35), SIDE * s, 0.55, "Accent")
        for a, b in ((0.82, 0.62), (-0.82, 0.62)):
            rivet_(m, seg(t, h + a * hh * grow * 0.93, s * hy * grow * b * 1.2), SIDE * s + seg.n * a, 0.28, "Detail")
    for a in (0.45, -0.45):
        bolt(m, seg(t, h + hh * grow * (1 - abs(a) * 0.15), a * hy), seg.n, 0.34, "Detail")


def pebbles(m, seg, t0, t1, h, y, seed, n=7):
    """Small chips of stone and tufts of moss stuck on a face, only close up."""
    rnd = random.Random(seed)
    for i in range(n):
        for s in (1, -1):
            at = seg(rnd.uniform(t0, t1), h + rnd.uniform(-1.4, 1.4), s * y)
            r = rnd.uniform(0.3, 0.55)
            m.turned("Primary" if i % 3 == 0 else "Secondary", at - SIDE * s * 0.3, at + SIDE * s * r * 0.8, [(0, r), (0.6, r * 0.8), (1, r * 0.25)], 5)


def drum(k, m, at, half, r, cap="Secondary", n=6, eye=True):
    """A joint: a millstone on each end of a black drum, bronze tyres, and a crystal eye behind a bronze cross."""
    at = V(at)
    pin(k, "Hardware", at - SIDE * half, at + SIDE * half, r * 0.88, 14)
    for y in (-half * 0.55, half * 0.55):
        pin(k, "Accent", at + SIDE * (y - 0.34), at + SIDE * (y + 0.34), r + 0.1, 14, 0.1)
    pin(k, "Detail", at - SIDE * 0.25, at + SIDE * 0.25, r + 0.04, 14, 0.08)
    for s in (1, -1):
        e, o = at + SIDE * (s * half), SIDE * s
        pin(k, cap, e - o * 0.15, e + o * 0.4, r * 1.03, 12, 0.16)
        pin(k, "Hardware", e + o * 0.3, e + o * 0.55, r * 0.6, 12, 0.06)
        if eye:
            k.turned("Glow", e + o * 0.5, e + o * 0.82, [(0, r * 0.42), (1, r * 0.3)], 10)
            for d in (V((1, 0, 1)).normalized(), V((1, 0, -1)).normalized()):
                bar(k, "Accent", e + o * 0.95 - d * r * 0.55, e + o * 0.95 + d * r * 0.55, 0.2, 0.14)
            pin(k, "Accent", e + o * 0.8, e + o * 1.22, r * 0.17, 8)
        for i in range(n):
            a = TAU * i / n
            d = V((math.cos(a), 0, math.sin(a)))
            bolt(k, e + o * 0.4 + d * r * 0.8, o, r * 0.15, "Accent")
            rivet_(m, e + o * 0.4 + V((math.cos(a + TAU / n / 2), 0, math.sin(a + TAU / n / 2))) * r * 0.8, o, r * 0.07, "Detail")
    # stone lugs around the barrel, so that the back of the drum is never bare
    for i in range(8):
        a = TAU * i / 8 + 0.2
        d, w = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a)))
        k.loft(cap, FLAT, [[tuple(at + d * (r * 0.86 + b) + w * a_ + SIDE * y) for a_, b in ((-0.45, 0), (0.45, 0), (0.3, 0.45), (-0.3, 0.45))] for y in (-half * 0.3, half * 0.3)])


def mount(k, m):
    """The round black bearing on the mech, and behind it the drum the thigh turns on."""
    pin(k, "Hardware", HIP + V((0.3, 0, 0)), HIP + V((1.6, 0, 0)), 3.1, 14, 0.2)
    pin(k, "Accent", HIP + V((0.8, 0, 0)), HIP + V((1.35, 0, 0)), 3.4, 14, 0.12)
    k.turned("Detail", HIP + V((0.1, 0, 0)), HIP + V((0.5, 0, 0)), [(0, 1.5), (1, 1.9)], 12)
    k.turned("Hardware", HIP, HIP + V((0.3, 0, 0)), [(0, 0.8), (1, 0.9)], 10)
    for i in range(8):
        a = TAU * i / 8
        bolt(k, HIP + V((0.35, math.cos(a) * 2.45, math.sin(a) * 2.45)), (-1, 0, 0), 0.36)
    drum(k, m, HIP + V((2.4, 0, 0)), 2.7, 2.1, "Secondary", 5)


def studs(b):
    """One tiny stud of each color inside every joint drum, so that no mesh holds only kept and close-up faces."""
    for node, at in (("thigh", HIP + V((2.4, 0, 0))), ("shin", KNEE), ("foot", ANKLE)):
        q = b.node(node, soft=0)
        for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
            a = TAU * i / 5
            bolt(q, at + V((math.cos(a), 0, math.sin(a))) * 0.6, SIDE, 0.14, ch)


def make(name, paints, thigh_, shin_, foot_):
    b = Remake(name, (30, 12, 40), paints, MESHES)
    b.shine = dict(Primary=(0.0, 0.65), Secondary=(0.1, 0.6), Accent=(0.85, 0.3), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    b.main.bevel = 0
    for node, build_ in (("thigh", thigh_), ("shin", shin_), ("foot", foot_)):
        build_(b.node(f"keep{node}", soft=0), b.node(f"trim{node}", soft=0, ornament=True))
    studs(b)
    return b


# ---------------------------------------------------------------- the Crag Walker


def boulder(k, at, way, out, long, wide, high, seed, ch="Secondary", sides=5):
    """A small uneven boulder that sits on a face: `way` is its long way, `out` the way out, and the three sizes are halves."""
    at, way = V(at), V(way).normalized()
    out = V(out)
    out = (out - way * out.dot(way)).normalized()
    across = way.cross(out)
    rnd = random.Random(seed)
    rings = []
    for h, size in ((-0.5, 0.9), (0.45, 1.0), (1.0, 0.55)):
        ring = []
        for i in range(sides):
            a = TAU * i / sides + rnd.uniform(-0.25, 0.25) + seed
            c, d = math.cos(a), math.sin(a)
            r = size * rnd.uniform(0.82, 1.18)
            ring.append(tuple(at + way * long * r * math.copysign(abs(c) ** 0.7, c) + across * wide * r * math.copysign(abs(d) ** 0.7, d) + out * high * (h + (rnd.uniform(-0.25, 0.25) if h > 0 else 0))))
        rings.append(ring)
    k.loft(ch, FLAT, rings)


def solid(k, ch, pts, faces):
    """A closed solid with shared corners, so that every face of it looks outward."""
    bm = k.mesh[ch]
    made = [bm.verts.new(p) for p in pts]
    for f in faces:
        bm.faces.new([made[i] for i in f])


def gem(k, at, way, long, r, turn=0.0):
    """One whole four-sided crystal with a bright side and a dark green side, its root sunk under `at`: each half is a closed
    solid of its own color, so that no face of it can be missing."""
    at, way = V(at), V(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    for ch, start in (("Glow", 0), ("Primary", 2)):
        around = [u * math.cos(TAU * i / 4 + turn) + v * math.sin(TAU * i / 4 + turn) for i in range(start, start + 3)]
        pts = [at - way * 0.6 + d * r * 0.8 for d in around] + [at + way * long * 0.7 + d * r for d in around] + [at + way * long]
        sides = [(i, (i + 1) % 3, 3 + (i + 1) % 3, 3 + i) for i in range(3)] + [(3, 4, 6), (4, 5, 6), (5, 3, 6)]
        solid(k, ch, pts, sides + [(2, 1, 0)])


def seated(k, at, way):
    """The spot on the stone or the moss that is already there, straight under `at`."""
    at, way = V(at), V(way).normalized()
    hits = []
    for ch in ("Secondary", "Primary"):
        bm = k.mesh[ch]
        bm.verts.index_update()
        tree = BVHTree.FromPolygons([x.co.copy() for x in bm.verts], [[x.index for x in f.verts] for f in bm.faces])
        hit = tree.ray_cast(at + way * 4, -way, 9)[0]
        if hit:
            hits.append(hit)
    return max(hits, key=lambda h: h.dot(way)) if hits else at


def geode(k, at, way, size=1.0, spread=SIDE, count=3):
    """Three or four crystals out of one stone socket that sits in the rock."""
    way, spread = V(way).normalized(), V(spread).normalized()
    at = seated(k, at, way)
    other = way.cross(spread).normalized()
    k.turned("Secondary", at - way * 0.9, at + way * 0.45, [(0, 1.05 * size), (1, 1.15 * size)], 5)
    for a, b, long, r in ((0.0, 0.0, 3.0, 0.6), (0.6, 0.2, 2.2, 0.46), (-0.55, 0.25, 1.9, 0.44), (0.05, -0.6, 1.7, 0.42))[:count]:
        gem(k, at + (spread * a + other * b) * size, way + (spread * a + other * b) * 0.45, long * size, r * size)

# the three boulders of the thigh: rings of (t, h, half height, half width)
CRAGS = (
    [(1.7, 1.2, 2.2, 2.6), (2.9, 2.1, 3.5, 3.9), (5.2, 2.5, 3.9, 4.3), (7.0, 2.2, 3.1, 3.4)],
    [(7.9, 1.6, 2.5, 2.7), (8.9, 2.0, 3.2, 3.5), (11.2, 1.8, 3.0, 3.3), (12.6, 1.4, 2.4, 2.6)],
    [(13.5, 1.0, 1.8, 2.0), (14.4, 1.4, 2.4, 2.7), (16.4, 1.1, 2.1, 2.3), (17.6, 0.9, 1.5, 1.7)],
)


def thigh(k, m):
    mount(k, m)
    T = THIGH
    bar(k, "Hardware", T(0.3, -0.2), T(19.4, -0.2), 1.0, 1.1)
    for i, rings in enumerate(CRAGS):
        made = rock(k, T, rings, 11 + i, jit=0.14)
        if i:
            moss(k, T, made[0:3] if i != 1 else made[1:], 21 + i, drop=((2, 2, 1) if i != 1 else (2, 1, 2)))
    band(k, m, T, 4.1, 2.35, 3.75, 4.15, 1.0)
    band(k, m, T, 10.1, 1.9, 3.15, 3.45, 0.95)
    band(k, m, T, 15.4, 1.25, 2.3, 2.55, 0.85)
    # rocks on the first boulder, next to the mount, with moss on their upper edges
    for n, (t, h, y, long, wide) in enumerate(((3.3, 4.4, -1.9, 1.35, 1.75), (3.4, 4.3, 1.9, 1.5, 1.7), (5.9, 5.8, 1.7, 1.7, 1.9), (6.0, 5.7, -1.9, 1.5, 1.8))):
        out = T.n + SIDE * (0.32 if y > 0 else -0.32)
        boulder(k, T(t, h, y), T.u + SIDE * (n - 1.5) * 0.12, out, long, wide, 1.0, n + 3, "Secondary", 6)
        boulder(k, T(t + long * 0.45, h + 0.8, y * 1.05), T.u, out, long * 0.6, wide * 0.8, 0.42, n + 9, "Primary")
    # two rocks that break the moss of the middle boulder
    for t, y, seed in ((9.7, -1.5, 5), (11.4, 1.0, 8)):
        boulder(k, T(t, 5.0, y), T.u + SIDE * 0.3, T.n + SIDE * y * 0.35, 1.3, 1.45, 0.8, seed)
    # one group of crystals on each boulder
    geode(k, T(5.6, 6.0, -0.2), T.n + T.u * 0.3 - SIDE * 0.2, 1.05, T.u, 4)
    geode(k, T(8.5, 5.4, 1.5), T.n + T.u * 0.1 + SIDE * 0.55, 0.95, T.u)
    geode(k, T(13.3, 3.9, -1.3), T.n + T.u * 0.1 - SIDE * 0.55, 0.85, T.u)
    # peaks of slate on the two big boulders
    for t, h, r, long in ((5.9, 5.5, 1.3, 1.9), (10.9, 4.3, 1.05, 1.6), (16.5, 2.9, 0.8, 1.3)):
        a = T(t, h - 0.4)
        k.turned("Secondary", a, a + T.n * long - T.u * 0.5, [(0, r), (0.45, r * 0.75), (1, 0.15)], 4)
    for s in (1, -1):
        # slate ledges bolted to the flanks
        prism(k, "Secondary", T, [(2.6, -0.4), (6.2, -0.1), (5.6, 1.0), (3.1, 0.8)], s * 3.55, s * 4.35, 0.18)
        bolt(m, T(4.6, 0.3, s * 4.35), SIDE * s, 0.36)
    pebbles(m, T, 2.6, 6.6, 1.6, 3.75, 31)
    pebbles(m, T, 8.6, 12.0, 1.4, 2.95, 32, 5)
    pebbles(m, T, 14.2, 17.0, 1.0, 2.15, 33, 4)
    # the ram across the inside of the bend, on lugs under both ends
    ram(k, T(2.6, -4.1), T(15.4, -3.1), 0.66)
    for s in (1, -1):
        prism(k, "Accent", T, [(1.6, -0.2), (4.2, -0.2), (3.3, -4.4), (2.0, -4.4)], s * 0.82, s * 1.35, 0.14)
        prism(k, "Accent", T, [(14.0, -0.2), (17.0, -0.2), (16.0, -3.5), (14.8, -3.5)], s * 0.82, s * 1.35, 0.14)
        hose(k, [T(1.8, -0.7, s * 2.1), T(5.5, -2.1, s * 2.2), T(9.8, -2.1, s * 2.0), T(15.6, -0.7, s * 1.9)], 0.3)
        for t in (7.6, 11.6):
            prism(k, "Secondary", T, oct2(t - 0.8, t + 0.8, -1.5, 0.4, 0.3), s * 0.95, s * 1.75, 0.14)
            bolt(m, T(t, -0.6, s * 1.75), SIDE * s, 0.34)


# the slate slabs of the shin, each over the next: rings of (t, h, half height, half width)
SLATES = (
    [(2.4, 1.8, 1.4, 2.6), (3.4, 2.2, 1.9, 3.4), (7.4, 2.6, 2.25, 3.8), (8.4, 2.6, 2.1, 3.6)],
    [(7.9, 2.4, 1.6, 3.2), (8.9, 2.5, 2.0, 3.8), (12.6, 2.6, 2.45, 4.3), (13.6, 2.6, 2.3, 4.1)],
    [(13.1, 2.2, 1.7, 3.6), (14.1, 2.3, 2.1, 4.2), (17.6, 2.3, 2.55, 4.7), (18.6, 2.2, 2.4, 4.5)],
    [(18.1, 1.8, 1.7, 3.8), (19.0, 1.8, 2.1, 4.5), (22.4, 1.2, 2.3, 4.6), (23.4, 0.9, 1.8, 4.0)],
)


def shin(k, m):
    S = SHIN
    drum(k, m, KNEE, 3.0, 2.6, "Secondary", 6)
    bar(k, "Hardware", S(0.0, 0.2), S(S.long, 0.1), 0.95, 1.2)
    for i, rings in enumerate(SLATES):
        made = rock(k, S, rings, 41 + i, "Secondary", 0.07)
        # moss that has settled on the ledge at the top of each slab
        moss(k, S, made[0:2], 51 + i, 1.09, ((2, 1) if i % 2 else (1, 2)))
        # uneven boulders over the outer face and round its edges, with moss in the gaps
        ht = rings[2][1] + rings[2][2]
        t0, t1, wy = rings[0][0] + 0.9, rings[3][0] - 0.3, rings[1][3]
        low = i == len(SLATES) - 1
        s_ = 1 if i % 2 else -1
        # (along, across, half long, half wide, half high), the last number is how far it sits down the edge
        sits = ((0.27, s_ * 0.52, 0.3, 0.4, 0.95, 0.6), (0.34, -s_ * 0.22, 0.25, 0.36, 0.75, 0.0), (0.73, s_ * 0.12, 0.27, 0.4, 0.85, 0.0), (0.76, -s_ * 0.6, 0.23, 0.34, 0.8, 0.9), (0.72, s_ * 0.62, 0.22, 0.32, 0.65, 1.0))
        for j, (u, y, long, wide, high, down) in enumerate(sits):
            drop_ = -0.55 if low and u > 0.55 else 0.0
            at = S(t0 + (t1 - t0) * u, ht + drop_ - down * 0.8, y * wy)
            boulder(k, at, S.u + SIDE * (j % 2 - 0.5) * 0.4, S.n + SIDE * y * 0.9, (t1 - t0) * long, wy * wide, high, i * 3 + j + 17, "Secondary", 5)
        for u, y in ((0.52, s_ * 0.36), (0.22, -s_ * 0.55)):
            boulder(k, S(t0 + (t1 - t0) * u, ht + 0.05 - abs(y), y * wy), S.u, S.n + SIDE * y, 1.15, 0.95, 0.7, int(i * 7 + u * 10), "Primary")
        # one group of crystals on each slab, leaning out over a flank
        geode(k, S(t0 + (t1 - t0) * (0.55 if not low else 0.45), ht + 0.1, -s_ * 0.5 * wy), S.n * (0.6 if not low else 0.15) - S.u * 0.35 - SIDE * s_ * 0.75, 1.2 if not low else 0.95, S.u)
        if low:  # over the bare lower edge of the last slab
            for y in (-0.42, 0.36):
                boulder(k, S(22.7, 2.75, y * wy), S.u, S.n + SIDE * y * 0.4, 1.2 + y * 0.3, wy * 0.34, 0.6, int(40 + y * 9), "Secondary")
        t0, t1 = rings[1][0], rings[2][0]
        mid, h, hy = (t0 + t1) / 2, rings[2][1], rings[1][3]
        for s in (1, -1):
            # a stone plate on the flank with a crystal in a bronze socket
            prism(k, "Hardware", S, oct2(t0 - 0.1, t1 - 0.2, h - 1.6, h + 0.7, 0.5), s * (hy - 0.35), s * (hy + 0.42), 0.1)
            prism(k, "Secondary", S, oct2(t0 + 0.25, t1 - 0.55, h - 1.3, h + 0.4, 0.45), s * (hy + 0.36), s * (hy + 0.82), 0.16)
            at = S(mid - 0.15, h - 0.45, s * (hy + 0.8))
            pin(k, "Accent", at - SIDE * s * 0.1, at + SIDE * s * 0.3, 0.78, 8, 0.08)
            m.turned("Detail", at + SIDE * s * 0.25, at + SIDE * s * 0.65, [(0, 0.45), (1, 0.2)], 6)
            for t, dh in ((t0 + 0.75, -0.9), (t1 - 1.0, -0.9), (t0 + 0.75, 0.0), (t1 - 1.0, 0.0)):
                bolt(m, S(t, h + dh - 0.05, s * (hy + 0.82)), SIDE * s, 0.27)
        pebbles(m, S, t0, t1, h + 1.3, hy - 0.15, 61 + i, 3)
    for t, h, hh, hy in ((8.2, 2.55, 2.25, 3.85), (13.35, 2.55, 2.45, 4.3), (18.35, 2.2, 2.55, 4.45)):
        band(k, m, S, t, h, hh, hy, 0.75)
    # the ram and the hoses on the inner side
    ram(k, S(2.4, -2.9), S(18.6, -2.5), 0.55)
    for t0, t1, h in ((1.0, 3.8, -3.2), (17.2, 20.0, -2.8)):
        prism(k, "Accent", S, [(t0, 0.0), (t1, 0.0), (t1 - 0.6, h), (t0 + 0.6, h)], -0.45, 0.45, 0.12)
    for s in (1, -1):
        hose(k, [S(0.9, -0.8, s * 2.2), S(5.5, -1.7, s * 2.3), S(11.0, -1.5, s * 2.3), S(16.0, -1.6, s * 2.2), S(20.0, -0.1, s * 1.8)], 0.3)
        for t in (7.0, 12.0):
            prism(k, "Secondary", S, oct2(t - 0.8, t + 0.8, -1.2, 0.6, 0.3), s * 1.0, s * 1.85, 0.14)
            bolt(m, S(t, -0.4, s * 1.85), SIDE * s, 0.34)


def foot(k, m):
    drum(k, m, ANKLE, 2.7, 1.9, "Secondary", 5)
    a, b = ANKLE, TIP
    u = (b - a).normalized()
    at = lambda t: a.lerp(b, t)
    k.turned("Hardware", at(0.02), at(0.7), [(0, 1.2), (1, 0.95)], 10)
    for t, r, ch, w in ((0.19, 1.9, "Secondary", 1.4), (0.3, 1.45, "Accent", 0.5), (0.44, 1.8, "Secondary", 1.3), (0.58, 1.45, "Accent", 0.6)):
        pin(k, ch, at(t) - u * w / 2, at(t) + u * w / 2, r, 8, 0.25)
    # a moss stone collar, then the slate point in bronze claws
    k.turned("Primary", at(0.63), at(0.72), [(0, 1.45), (0.35, 1.75), (1, 1.4)], 8)
    pin(k, "Accent", at(0.715), at(0.75), 1.5, 10, 0.08)
    k.turned("Secondary", at(0.74), at(1.0), [(0, 1.3), (0.3, 1.0), (1, 0.07)], 6)
    F = Seg(a, b)
    for s in (1, -1):
        prism(k, "Accent", F, [(9.0, -1.25), (11.7, -0.65), (11.7, -0.3), (9.0, -0.45)], s * 0.55, s * 1.3, 0.1)
        prism(k, "Accent", F, [(9.0, 1.25), (11.7, 0.65), (11.7, 0.3), (9.0, 0.45)], s * 0.55, s * 1.3, 0.1)
        prism(k, "Primary", F, [(0.6, -1.3), (2.2, -1.9), (4.6, -1.1), (4.6, 1.1), (2.2, 1.9), (0.6, 1.3)], s * 1.55, s * 2.15, 0.2)
        for t in (1.7, 3.4):
            bolt(k, F(t, 0, s * 2.15), SIDE * s, 0.34)
        rivet_(m, F(2.55, 1.0, s * 2.15), SIDE * s, 0.26, "Detail")
        rivet_(m, F(2.55, -1.0, s * 2.15), SIDE * s, 0.26, "Detail")


def build():
    return make("ColossusArchSpiderLeg", PAINTS, thigh, shin, foot)
