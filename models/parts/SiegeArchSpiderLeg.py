"""Siege Ladder: a thin, high arched spider leg with an armored buffer cylinder along the arch, a shin of two slab sleeves over a
red shock spring, and a ringed pile-driver stake.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0),
knee (1.5,0,13.6), ankle (11.2,0,-6.5), tip (14.2,0,-20).

The other two Siege arched legs use the small pieces of this one. Everything is built low and clean into `keep` nodes."""

from kit.remake import *  # noqa: F403
from kit.tier_siege import LOOK, V  # noqa: F401

GRADE = "Siege"
PLAIN = 9500
PAINTS = {"Primary": "#3b4046", "Secondary": "#6a7077", "Accent": "#7c2a22", "Hardware": "#121315", "Detail": "#8b8c8a"}
MESHES = {f"{c}.{n.title()}": [(f"keep{n}", (c,))] for n in ("thigh", "shin", "foot") for c in PAINTS}

SIDE = V(0, 1, 0)


def P(x, z, y=0.0):
    return V(x, y, z)


HIP, KNEE, ANKLE, TIP = P(-15, 0), P(1.5, 13.6), P(11.2, -6.5), P(14.2, -19.95)


class Seg:
    """A straight piece of the leg in its side view: t along it, h out of its outer face, y sideways."""

    def __init__(self, a, b):
        self.a = Vector(a)
        self.u = (Vector(b) - self.a).normalized()
        n = V(-self.u.z, 0, self.u.x)
        self.n = n if n.x * 0.3 + n.z > 0 or n.x > 0.7 else -n
        self.long = (Vector(b) - self.a).length

    def __call__(self, t, h=0.0, y=0.0):
        return self.a + self.u * t + self.n * h + SIDE * y


THIGH = Seg(P(-13.0, 0.0), KNEE)
SHIN = Seg(KNEE, ANKLE)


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
    # a plate on a flank shows no cut edge on its buried side
    if lo > 0:
        rings = [ring_(lo, 0)] + rings[2:]
    elif hi < 0:
        rings = rings[:2] + [ring_(hi, 0)]
    k.loft(ch, FLAT, rings)


def oct2(t0, t1, h0, h1, c=0.6):
    """A plate with cut corners in (t, h)."""
    c = min(c, (t1 - t0) * 0.3, (h1 - h0) * 0.3)
    return [(t0 + c, h0), (t1 - c, h0), (t1, h0 + c), (t1, h1 - c), (t1 - c, h1), (t0 + c, h1), (t0, h1 - c), (t0, h0 + c)]


def rivet(k, at, out, r=0.36, ch="Accent"):
    """The huge domed rivet of the grade, with few triangles."""
    at, n = Vector(at), Vector(out).normalized()
    k.turned(ch, at - n * 0.08, at + n * r * 0.9, [(0, r), (1, r * 0.55)], 5)


def pin(k, ch, a, b, r, sides=10, c=0.14):
    """A short round piece with cut ends."""
    long = (Vector(b) - Vector(a)).length
    c = min(c, long * 0.3, r * 0.5)
    k.turned(ch, a, b, [(0, r - c), (c / long, r), (1 - c / long, r), (1, r - c)], sides)


def keyblock(k, seg, t, h, y, w=1.5, high=1.3, d=0.5, ch="Accent", dot="Detail"):
    """A dovetail block on a flank that locks two slabs together. y is the face it sits on."""
    s = 1 if y >= 0 else -1
    o = [(-0.5, -0.5), (-0.18, -0.28), (0.18, -0.28), (0.5, -0.5), (0.5, 0.5), (0.18, 0.28), (-0.18, 0.28), (-0.5, 0.5)]
    prism(k, ch, seg, [(t + a * w, h + b * high) for a, b in o], y - s * 0.1, y + s * d, 0.1)
    rivet(k, seg(t, h, y + s * d), SIDE * s, 0.27, dot)


def slabs(k, seg, t0, t1, h0, h1, half, outer="Secondary", under="Primary", rivets=True, c=0.7):
    """Slab armor in layers with stepped edges on both flanks, a dark gap between the layers."""
    prism(k, under, seg, oct2(t0, t1, h0, h1, c), -half, half, 0.22)
    for s in (1, -1):
        prism(k, "Hardware", seg, oct2(t0 + 0.55, t1 - 0.55, h0 + 0.5, h1 - 0.5, c * 0.6), s * (half - 0.1), s * (half + 0.22), 0.05)
        prism(k, outer, seg, oct2(t0 + 0.4, t1 - 0.4, h0 + 0.36, h1 - 0.36, c * 0.7), s * (half + 0.18), s * (half + 0.64), 0.16)
        if rivets:
            for t in (t0 + 1.15, t1 - 1.15):
                for h in (h0 + 1.05, h1 - 1.05):
                    rivet(k, seg(t, h, s * (half + 0.64)), SIDE * s, 0.34)


def bar(k, ch, a, b, w, y):
    """A square bone or bracket from a to b."""
    a, b = Vector(a), Vector(b)
    n = (b - a).normalized().cross(SIDE).normalized()
    c = min(w, y) * 0.3
    sec = [(-w + c, -y), (w - c, -y), (w, -y + c), (w, y - c), (w - c, y), (-w + c, y), (-w, y - c), (-w, -y + c)]
    k.loft(ch, FLAT, [[tuple(p + n * i + SIDE * j) for i, j in sec] for p in (a, b)])


def drum(k, at, half, r, cap="Primary", n=6):
    """A joint across the leg: a black drum with steel bands, a capped end with a red hub and a ring of rivets."""
    at = Vector(at)
    pin(k, "Hardware", at - SIDE * half, at + SIDE * half, r * 0.9, 14)
    for y in (-half * 0.56, half * 0.56):
        pin(k, "Secondary", at + SIDE * (y - 0.32), at + SIDE * (y + 0.32), r + 0.08, 14, 0.1)
    pin(k, "Detail", at - SIDE * 0.25, at + SIDE * 0.25, r + 0.02, 14, 0.08)
    for s in (1, -1):
        e, o = at + SIDE * (s * half), SIDE * s
        pin(k, cap, e - o * 0.15, e + o * 0.32, r, 14, 0.14)
        pin(k, "Detail", e + o * 0.28, e + o * 0.5, r * 0.52, 12, 0.06)
        k.turned("Accent", e + o * 0.45, e + o * 0.85, [(0, r * 0.34), (1, r * 0.2)], 8)
        for i in range(n):
            a = TAU * i / n + 0.4
            rivet(k, e + o * 0.3 + V(math.cos(a), 0, math.sin(a)) * r * 0.76, o, r * 0.13, "Accent")


def mount(k):
    """The round black bearing on the mech, and behind it the drum the thigh turns on."""
    pin(k, "Hardware", HIP + V(0.35, 0, 0), HIP + V(1.6, 0, 0), 3.0, 14, 0.2)
    pin(k, "Secondary", HIP + V(0.8, 0, 0), HIP + V(1.35, 0, 0), 3.3, 14, 0.12)
    k.turned("Detail", HIP + V(0.12, 0, 0), HIP + V(0.55, 0, 0), [(0, 1.5), (1, 1.9)], 12)
    k.turned("Accent", HIP, HIP + V(0.3, 0, 0), [(0, 0.8), (1, 0.9)], 8)
    for i in range(6):
        a = TAU * i / 6
        rivet(k, HIP + V(0.35, math.cos(a) * 2.45, math.sin(a) * 2.45), (-1, 0, 0), 0.36)
    drum(k, HIP + V(2.4, 0, 0), 2.7, 2.1, "Secondary", 5)


def ram(k, a, b, r=0.6):
    """A shock absorber: fat sleeve, bright rod, red collar and an eye at each end."""
    a, b = Vector(a), Vector(b)
    d = b - a
    pin(k, "Primary", a + d * 0.05, a + d * 0.56, r, 8)
    pin(k, "Accent", a + d * 0.47, a + d * 0.57, r * 1.22, 8, 0.08)
    pin(k, "Secondary", a + d * 0.14, a + d * 0.22, r * 1.18, 8, 0.08)
    k.turned("Detail", a + d * 0.54, a + d * 0.96, [(0, r * 0.58), (1, r * 0.58)], 8)
    pin(k, "Secondary", a + d * 0.76, a + d * 0.83, r * 0.82, 8, 0.08)
    for e in (a, b):
        pin(k, "Hardware", e - SIDE * r * 1.25, e + SIDE * r * 1.25, r * 0.95, 8)
        for s in (1, -1):
            rivet(k, e + SIDE * s * r * 1.2, SIDE * s, r * 0.55, "Detail")


def hose(k, pts, r=0.3, every=2.9):
    """A black hose with a steel clamp every few studs and a red fitting on both ends."""
    path = pipe(k, "Hardware", [Vector(p) for p in pts], r, 5, 2)
    gone = 0.8
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.2:
            gone = 0.0
            d = (b - a).normalized()
            k.turned("Detail", b - d * 0.22, b + d * 0.22, [(0, r + 0.14), (1, r + 0.14)], 6)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        d = (f - e).normalized()
        k.turned("Accent", e - d * 0.15, e + d * 0.75, [(0, r + 0.2), (1, r + 0.2)], 6)


def rib(k, seg, t0, t1, h0, rise0, rise1, y, ch="Primary"):
    """A buttress rib: a wedge standing on a face at height h0, on the middle plane y."""
    prism(k, ch, seg, [(t0, h0 - 0.2), (t1, h0 - 0.2), (t1, h0 + rise1), (t0, h0 + rise0)], y - 0.35, y + 0.35, 0.1)


def scar(k, at, along_, up, s, long=1.1):
    """A short bright gouge on a flank."""
    a, u, n = Vector(at), Vector(along_).normalized(), Vector(up).normalized()
    pts = [a - u * long / 2, a - n * 0.13, a + u * long / 2, a + n * 0.13]
    k.loft("Detail", FLAT, [[tuple(p - SIDE * s * 0.05) for p in pts], [tuple(p + SIDE * s * 0.08) for p in pts]])


def make(name, *builders):
    b = Remake(name, (30, 12, 40), PAINTS, MESHES)
    b.shine = LOOK
    b.main.bevel = 0
    for node, build_ in zip(("thigh", "shin", "foot"), builders):
        build_(b.node("keep" + node, soft=0))
    return b


# ---------------------------------------------------------------- the Siege Ladder


def cylinder(k, T):
    """The buffer cylinder along the arch: an armored barrel in thick riveted hoops."""
    a, b = T(4.2, 2.35), T(14.6, 2.35)
    u = T.u
    pin(k, "Hardware", a, b, 1.55, 12)
    pin(k, "Secondary", T(5.0, 2.35), T(13.8, 2.35), 1.9, 12, 0.2)
    for t, r, ch in ((5.0, 2.3, "Primary"), (8.0, 2.18, "Accent"), (10.8, 2.18, "Accent"), (13.8, 2.3, "Primary")):
        pin(k, ch, T(t, 2.35) - u * 0.45, T(t, 2.35) + u * 0.45, r, 12, 0.14)
    for t in (6.5, 9.4, 12.3):
        for s in (1, -1):
            prism(k, "Primary", T, oct2(t - 0.95, t + 0.95, 1.55, 3.15, 0.4), s * 1.7, s * 2.2, 0.14)
            rivet(k, T(t, 2.35, s * 2.2), SIDE * s, 0.42)
        prism(k, "Primary", T, oct2(t - 0.85, t + 0.85, 3.9, 4.55, 0.2), -0.8, 0.8, 0.14)


def thigh(k):
    mount(k)
    T = THIGH
    # the rail under the cylinder, with rungs up to it
    bar(k, "Hardware", T(0.6, -0.1), T(19.6, -0.1), 0.75, 0.9)
    prism(k, "Primary", T, oct2(2.6, 17.8, -0.95, -0.1, 0.3), -1.45, 1.45, 0.2)
    for t in (6.2, 9.4, 12.6):
        bar(k, "Secondary", T(t, -0.3), T(t, 1.4), 0.5, 1.2)
        for s in (1, -1):
            rivet(k, T(t, -0.5, s * 1.45), SIDE * s, 0.34)
    cylinder(k, T)
    # the two end brackets in layers, the upper one with the gland of the piston
    slabs(k, T, 1.5, 5.0, -1.3, 4.2, 2.0)
    slabs(k, T, 14.6, 18.6, -1.3, 4.3, 2.1)
    for t0, t1 in ((1.8, 4.7), (14.9, 18.3)):
        prism(k, "Primary", T, oct2(t0, t1, 4.1, 4.75, 0.25), -1.3, 1.3, 0.16)
        for t in (t0 + 0.7, t1 - 0.7):
            rivet(k, T(t, 4.75), T.n, 0.38)
    for s in (1, -1):
        keyblock(k, T, 16.6, 1.5, s * 2.74, 1.9, 1.5)
        keyblock(k, T, 3.25, 1.5, s * 2.64, 1.5, 1.4)
        scar(k, T(15.8, 2.6, s * 2.74), T.u + T.n * 0.6, T.n, s, 0.9)
    rib(k, T, 18.4, 20.2, 1.0, 2.0, 0.2, 0.0)
    # the shock absorber across the inside of the bend, on lugs from both brackets
    a, b = T(1.9, -3.2), T(15.0, -2.6)
    ram(k, a, b, 0.62)
    for s in (1, -1):
        prism(k, "Primary", T, [(1.0, -0.8), (3.2, -0.8), (2.6, -3.5), (1.3, -3.5)], s * 0.78, s * 1.3, 0.14)
        prism(k, "Primary", T, [(14.0, -1.0), (16.8, -1.0), (15.7, -3.0), (14.4, -3.0)], s * 0.78, s * 1.3, 0.14)
        hose(k, [T(1.4, -0.6, s * 2.1), T(5.0, -1.5, s * 2.0), T(9.5, -1.7, s * 1.9), T(14.9, -0.9, s * 2.2)], 0.3)


def sleeve(k, S, t0, t1, h0, h1, half, outer):
    """One armor sleeve of the shin: layered slabs, a ridge block on the outer face and keyed blocks."""
    slabs(k, S, t0, t1, h0, h1, half, outer, "Primary" if outer == "Secondary" else "Secondary", c=0.8)
    mid = (t0 + t1) / 2
    prism(k, "Secondary" if outer == "Primary" else "Primary", S, [(t0 + 0.8, h1 - 0.2), (t1 - 0.8, h1 - 0.2), (t1 - 1.6, h1 + 0.6), (t0 + 1.6, h1 + 0.6)], -1.15, 1.15, 0.16)
    reach = max(0.0, (t1 - t0) / 2 - 2.0)  # the rivets stay on the block's flat top
    for t in (mid - 1.3, mid + 1.3) if reach > 0.5 else ():  # a short block has no room for them
        rivet(k, S(t, h1 + 0.6), S.n, 0.4)
    for s in (1, -1):
        keyblock(k, S, mid, (h0 + h1) / 2, s * (half + 0.64), 1.7, 1.6)


def stake(k, a=ANKLE, b=TIP):
    """A pile-driver stake: a dark rod in stepped rings down to one steel point."""
    u = (b - a).normalized()
    at = lambda t: a.lerp(b, t)
    k.turned("Hardware", at(0.02), at(0.74), [(0, 1.15), (1, 0.9)], 10)
    for t, r, ch, w in ((0.17, 1.85, "Secondary", 1.1), (0.27, 1.55, "Accent", 0.45), (0.4, 1.75, "Primary", 1.1), (0.54, 1.55, "Secondary", 0.8), (0.67, 1.4, "Primary", 0.8)):
        pin(k, ch, at(t) - u * w / 2, at(t) + u * w / 2, r, 14, 0.2)
    pin(k, "Accent", at(0.73), at(0.77), 1.15, 12, 0.08)
    k.turned("Detail", at(0.75), at(1.0), [(0, 1.05), (0.3, 0.8), (1, 0.06)], 10)


def shin(k):
    S = SHIN
    drum(k, KNEE, 3.0, 2.5, "Primary", 5)
    bar(k, "Hardware", S(0.0, 0.2), S(S.long, 0.2), 0.95, 0.95)
    sleeve(k, S, 3.0, 12.0, -0.8, 2.9, 1.6, "Secondary")
    rib(k, S, 1.4, 4.2, 1.4, 0.3, 2.0, 0.0, "Secondary")
    # the shock spring between the sleeves
    a, b = S(11.8, 1.0), S(17.8, 1.0)
    k.turned("Detail", a, b, [(0, 0.85), (1, 0.85)], 10)
    coil(k, "Accent", S(12.6, 1.0), S(17.0, 1.0), 1.55, 4, 0.36, 4, 10)
    for t in (12.3, 17.4):
        pin(k, "Secondary", S(t - 0.35, 1.0), S(t + 0.35, 1.0), 2.0, 12, 0.14)
    sleeve(k, S, 17.4, 21.6, -0.9, 3.2, 1.7, "Primary")
    for s in (1, -1):
        # guide rods beside the spring, seated in both sleeves
        pin(k, "Secondary", S(11.4, -0.4, s * 1.35), S(18.2, -0.4, s * 1.35), 0.4, 8)
        pin(k, "Primary", S(14.3, -0.4, s * 1.35), S(15.3, -0.4, s * 1.35), 0.58, 8)
        hose(k, [S(0.8, -0.6, s * 2.0), S(5.0, -1.5, s * 2.2), S(11.0, -1.4, s * 2.2), S(16.0, -1.7, s * 2.1), S(19.5, -0.2, s * 2.0)], 0.3)
    ram(k, S(2.2, -2.5), S(17.6, -2.0), 0.55)
    for t0, t1, h in ((0.8, 3.6, -2.8), (16.4, 18.8, -2.3)):
        prism(k, "Primary", S, [(t0, 0.0), (t1, 0.0), (t1 - 0.6, h), (t0 + 0.6, h)], -0.45, 0.45, 0.12)


def foot(k):
    drum(k, ANKLE, 2.7, 1.9, "Secondary", 5)
    stake(k)
    u = (TIP - ANKLE).normalized()
    F = Seg(ANKLE, TIP)
    for s in (1, -1):
        prism(k, "Primary", F, [(0.6, -1.3), (2.0, -1.9), (4.4, -1.1), (4.4, 1.1), (2.0, 1.9), (0.6, 1.3)], s * 1.55, s * 2.1, 0.16)
        for t in (1.7, 3.3):
            rivet(k, F(t, 0, s * 2.1), SIDE * s, 0.34)


def build():
    return make("SiegeArchSpiderLeg", thigh, shin, foot)
