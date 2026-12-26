"""Warband Crawler: a spider leg whose hooked blade is banner red crab plates over a burning pink-red core, with a war beast's eye on the knee, two long brass horns and a crest that curls back over the thigh.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22.
x is out, y is sideways across the leg's side view, z is up. Joints: hip (-15,0,0), knee (-1,0,6.6), ankle (12,0,-13.2),
tip (14,0,-20). The other two Warlord spider legs use the small pieces of this one. The big and medium shapes are built low
and clean into `keep` nodes; the `trim` nodes hold bolts and rivets that only show close up."""

from kit.remake import *  # noqa: F403

GRADE = "Warlord"
PAINTS = dict(
    Primary="#a81f30",  # banner red
    Secondary="#35303c",  # near black plate
    Gold="#d6a444",  # brass
    Ivory="#e6dabd",
    Hardware="#141519",
    Detail="#767d88",
    Glow="#ff2f66",
)
GLOW = "#ff2f66"
PLAIN = 9000
MESHES = {}
for node, cap in (("thigh", "Thigh"), ("shin", "Shin"), ("foot", "Foot")):
    for channel, holds in (
        ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Gold", "Ivory")),
        ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
    ):
        MESHES[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]

V = lambda *a: Vector(a)
SIDE = V(0, 1, 0)
HIP, KNEE, ANKLE, TIP = V(-12.8, 0, 0), V(-1, 0, 6.6), V(12, 0, -13.2), V(14, 0, -20)
WAY = (KNEE - HIP).normalized()
RISE = V(-WAY.z, 0, WAY.x)
SHIN = (ANKLE - KNEE).normalized()
OUT = V(-SHIN.z, 0, SHIN.x)
# The cut of a shell: (across, up). A keel on top, sloped cheeks, upright flanks and a narrower floor.
CUT = [(-1.0, -0.45), (-1.0, 0.2), (-0.7, 0.75), (-0.2, 0.9), (0, 1.0), (0.2, 0.9), (0.7, 0.75), (1.0, 0.2), (1.0, -0.45), (0.6, -0.65), (-0.6, -0.65)]


# ---------------------------------------------------------------- small pieces, all low and clean


def line(points, steps=10):
    """A smooth path through points of the side view (x, z) or in space. Returns at(t) -> point, way."""
    pts = [V(p[0], 0, p[1]) if len(p) == 2 else V(*p) for p in points]
    path = curve(pts, steps)

    def at(t):
        x = min(max(t, 0), 1) * (len(path) - 1)
        i = min(int(x), len(path) - 2)
        return path[i].lerp(path[i + 1], x - i), (path[i + 1] - path[i]).normalized()

    return at


def sized(sizes, t):
    x = min(max(t, 0), 1) * (len(sizes) - 1)
    i = min(int(x), len(sizes) - 2)
    return [a + (b - a) * (x - i) for a, b in zip(sizes[i], sizes[i + 1])]


def lathe(q, ch, a, b, prof, sides=12):
    q.turned(ch, a, b, prof, sides)


def rod(q, ch, a, b, r, sides=6):
    q.turned(ch, a, b, [(0, r), (1, r)], sides)


def collar(q, ch, c, way, r, w=0.6, sides=6):
    c, way = Vector(c), Vector(way).normalized()
    q.turned(ch, c - way * w / 2, c + way * w / 2, [(0, r), (1, r * 0.92)], sides)


def bolt(q, at, way, r=0.32, ch="Gold"):
    """A flat-topped four-sided stud."""
    at, way = Vector(at), Vector(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    bm = q.mesh[ch]
    low, top = ([bm.verts.new(at + way * h + (u * x + v * y) * r * k) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for h, k in ((-0.1, 1.15), (r, 0.65)))
    for i in range(4):
        bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
    bm.faces.new(top)


def beam(q, ch, a, b, wy, wz, c=0.3):
    """A chamfered square bar from a to b: wy to each side across the leg, wz in the side view."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    n = d.cross(SIDE).normalized()
    q.loft(ch, FLAT, [[tuple(p + SIDE * y + n * z) for y, z in box(-wy, -wz, wy, wz, min(c, wy * 0.7, wz * 0.7))] for p in (a, b)])


def spike(q, ch, root, way, long, r, sides=4, base="Hardware"):
    root, way = Vector(root), Vector(way).normalized()
    if base:
        lathe(q, base, root - way * r * 0.5, root + way * r * 0.6, [(0, r * 1.35), (0.7, r * 1.35), (1, r * 1.05)], sides + 1)
    pipe(q, ch, [root, root + way * long * 0.55, root + way * long], lambda t: (r, r * 0.6, 0.08)[round(t * 2)], sides, 1)


def horn(q, ch, pts, radii, sides=8, smooth=4):
    at = lambda t: sized([(r,) for r in radii], t)[0]
    return pipe(q, ch, pts, at, sides, smooth)


def ram(q, a, b, r, barrel="Secondary"):
    """A hydraulic ram with a gland ring, and an eye on a cross pin at both ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    m = a.lerp(b, 0.56)
    rod(q, barrel, a + d * 0.3, m, r, 7)
    collar(q, "Gold", m, d, r * 1.35, 0.6, 7)
    rod(q, "Detail", m, b - d * 0.3, r * 0.55, 4)
    collar(q, "Gold", a.lerp(b, 0.3), d, r * 1.18, 0.45, 5)
    for e in (a, b):
        rod(q, "Hardware", e - SIDE * r * 1.25, e + SIDE * r * 1.25, r, 6)


def hose(q, pts, r=0.36, gap=2.95, ch="Hardware", clamp="Gold"):
    """A hose with a sleeve at least every `gap` studs, and a nut at both ends."""
    path = pipe(q, ch, pts, r, 3, 2)
    long = sum((b - a).length for a, b in zip(path, path[1:]))
    n = max(1, int(long / gap))
    for i in range(n + 2):
        left = min(long * i / (n + 1), long - 0.01)
        for a, b in zip(path, path[1:]):
            if left <= (b - a).length:
                end = i in (0, n + 1)
                collar(q, "Detail" if end else clamp, a.lerp(b, left / (b - a).length), b - a, r * (1.9 if end else 1.6), 0.7 if end else 0.45, 4)
                break
            left -= (b - a).length


def shell_(q, ch, at, sizes, t0, t1, grow=1.0, lift=0.0, flare=1.12, n=4, flip=1):
    """One plate of armor along a path, flared at its lower edge over the next one. Returns place(t, u, h): a point on it,
    u from -1 to 1 across and h a height over the floor, and the way out there."""

    def ways(t):
        c, d = at(t)
        return c, d, d.cross(SIDE).normalized() * flip

    def ring_(t, k):
        c, d, nn = ways(t)
        a, b = sized(sizes, t)
        return [tuple(c + nn * lift + SIDE * (x * a * grow * k) + nn * (y * b * grow * k)) for x, y in CUT]

    span = t1 - t0
    ts = [(t0, 0.86), (t0 + span * 0.08, 1.0)]
    ts += [(t0 + span * (0.08 + 0.84 * i / n), 1.0 + (flare - 1.04) * i / n) for i in range(1, n)]
    ts += [(t1 - span * 0.06, flare), (t1, flare * 0.95)]
    q.loft(ch, FLAT, [ring_(t, k) for t, k in ts])

    def place(t, u, more=0.0):
        c, d, nn = ways(t)
        a, b = sized(sizes, t)
        x = abs(u)
        y = 1.0 - 0.25 * x / 0.7 if x <= 0.7 else 0.75 - 0.55 * (x - 0.7) / 0.3
        k = grow * (1.0 + (flare - 1.04) * (t - t0) / span)
        out = (nn * (1 - x * 0.45) + SIDE * u).normalized()
        return c + nn * lift + SIDE * (u * a * k) + nn * (y * b * k) + out * more, out

    place.ring = ring_
    place.ways = ways
    return place


def rim(q, place, t, k=1.14, r=0.24, ch="Gold"):
    """A lip around the top and flanks of a plate, at its lower edge."""
    ring_ = place.ring(t, k)
    pts = [V(*ring_[i]) for i in (0, 1, 2, 4, 6, 7, 8)]
    pipe(q, ch, pts, r, 4, 1)


def keel(q, place, t0, t1, r=0.3, ch="Gold", n=4):
    pipe(q, ch, [place(t0 + (t1 - t0) * i / n, 0, 0.05)[0] for i in range(n + 1)], r, 3, 1)


def cheek(q, t, place, t0, t1, ch="Secondary", u0=0.2, u1=0.8, edge="Gold"):
    """A raised second plate on each cheek, with two studs."""
    for s in (1, -1):
        rings = []
        for tt, a, b in ((t0, u0 + 0.12, u1 - 0.12), (t0 + (t1 - t0) * 0.3, u0, u1), ((t0 + t1) / 2 + (t1 - t0) * 0.15, u0, u1), (t1, u0 + 0.14, u1 - 0.1)):
            rings.append([place(tt, s * a, -0.2)[0], place(tt, s * a, 0.3)[0], place(tt, s * b, 0.3)[0], place(tt, s * b, -0.2)[0]])
        q.loft(ch, FLAT, [[tuple(p) for p in r] for r in rings])
        for f in (0.27, 0.75):
            p, out = place(t0 + (t1 - t0) * f, s * (u0 + u1) / 2, 0.3)
            bolt(t, p, out, 0.3, edge)


def studs(t, place, t0, t1, us=(-0.92, -0.45, 0.45, 0.92), ch="Gold"):
    """A row of rivets along the lower edge of a plate, close up only."""
    for u in us:
        for f in (0.12, 0.84):
            p, out = place(t0 + (t1 - t0) * f, u, 0.05)
            bolt(t, p, out, 0.22, ch)


def vents(q, t, place, sizes, tt, long, grow=1.0, plate="Secondary", glow=True, solid=False):
    """On each flank a framed hatch with slits: lit ones or dark ones. With `solid` every slat is one closed box that stays
    in the far model."""
    c, d, n = place.ways(tt)
    a, b = sized(sizes, tt)
    for s in (1, -1):
        f = face(c + SIDE * s * a * grow * 1.02 - n * b * 0.12, d, n, SIDE * s)
        h = min(b * grow * 0.62, 2.2)
        q.slab(plate, f, box(-long / 2, -h / 2, long / 2, h / 2), 0.34, 0.1)
        for i in (-1, 0, 1):
            ch, at_ = "Glow" if glow and i == 0 else "Detail", f @ Matrix.Translation((i * long * 0.27, 0, 0.3))
            if solid:
                w, k = long * 0.08, h * 0.34
                q.loft(ch, at_, [[(x, y, z) for x, y in ((-w, -k), (w, -k), (w, k), (-w, k))] for z in (-0.05, 0.19)])
            else:
                (t if i else q).slab(ch, at_, box(-long * 0.08, -h * 0.34, long * 0.08, h * 0.34), 0.14, 0.02)
        for i in (-1, 1):
            bolt(t, f @ V(i * long * 0.42, h * 0.32, 0.34), SIDE * s, 0.2)


def belly(q, t, place, sizes, tt, grow=1.0):
    """What the floor of a plate carries, so that it is not bare from below: a hatch with a port and two straps."""
    c, d, n = place.ways(tt)
    a, b = sized(sizes, tt)
    w = a * grow * 0.6
    at = c - n * b * grow * 0.66
    f = face(at, d, SIDE, -n)
    q.slab("Detail", f, box(-1.1, -w, 1.1, w), 0.35, 0.1)
    lathe(q, "Gold", at - n * 0.2, at - n * 0.7, [(0, min(w * 0.55, 0.85)), (1, min(w * 0.45, 0.7))], 6)
    lathe(t, "Glow", at - n * 0.6, at - n * 0.82, [(0, min(w * 0.28, 0.4)), (1, 0.15)], 6)
    for u in (-0.7, 0.7):
        for s in (-1, 1):
            bolt(t, f @ V(u, s * w * 0.7, 0.35), -n, 0.22)


def drum(q, t, at, r, half, ring="Primary", eye=False, bands=False):
    """A joint across the leg: a banded black barrel with a brass flange, a hub, and on the knee a war beast's eye."""
    at = Vector(at)
    lathe(q, "Hardware", at - SIDE * half, at + SIDE * half, [(0, r * 0.75), (0.05, r * 0.97), (0.95, r * 0.97), (1, r * 0.75)], 11)
    for s in (-1, 1):
        for f, ch, to in ((0.3, "Gold", t), (0.56, ring, q), (0.83, "Detail", q if bands else t)):
            collar(to, ch, at + SIDE * s * half * f, SIDE, r * 1.08, half * 0.18, 12)
        e = at + SIDE * s * half
        out = SIDE * s
        lathe(q, "Gold", e - out * 0.15, e + out * 0.4, [(0, r * 0.84), (1, r * 0.74)], 10)
        for i in range(8):
            a = TAU * i / 8
            bolt(t, e + out * 0.38 + V(math.cos(a), 0, math.sin(a)) * r * 0.69, out, r * 0.085, "Detail")
        for i in range(12):  # ribs round the barrel, close up only
            a = TAU * (i + 0.5) / 12
            way = V(math.cos(a), 0, math.sin(a))
            beam(t, "Detail", at + way * r * 0.98 + SIDE * s * half * 0.37, at + way * r * 0.98 + SIDE * s * half * 0.51, 0.16, 0.16)
        if eye:
            lathe(q, "Hardware", e + out * 0.3, e + out * 0.62, [(0, r * 0.66), (1, r * 0.62)], 10)
            lathe(q, "Glow", e + out * 0.5, e + out * 0.9, [(0, r * 0.5), (0.6, r * 0.42), (1, r * 0.2)], 10)
            # the slit of the pupil, and heavy brass lids over and under it
            f = face(e + out * 0.86, V(1, 0, 0), V(0, 0, 1), out)
            q.slab("Hardware", f, [(0, -r * 0.46), (r * 0.13, 0), (0, r * 0.46), (-r * 0.13, 0)], 0.2, 0.04)
            for k in (1, -1):
                pts = [e + out * 0.78 + V(x * r, 0, k * z * r) for x, z in ((-0.68, 0.0), (-0.35, 0.42), (0.02, 0.54), (0.38, 0.4), (0.7, 0.0))]
                pipe(q, "Gold", pts, lambda u: 0.22 + 0.16 * math.sin(math.pi * u), 4, 1)
        else:
            lathe(q, ring, e + out * 0.3, e + out * 0.72, [(0, r * 0.52), (1, r * 0.42)], 10)
            lathe(q, "Gold", e + out * 0.66, e + out * 0.95, [(0, r * 0.24), (1, r * 0.14)], 6)


def mount(q, t, accent="Primary"):
    """The round black bearing on the mech, out to the edge of the block."""
    a = V(-15, 0, 0)
    lathe(q, "Hardware", a, a + V(1.9, 0, 0), [(0, 2.9), (0.15, 3.3), (0.55, 3.3), (1, 2.4)], 14)
    collar(q, "Gold", a + V(0.95, 0, 0), (1, 0, 0), 3.65, 0.55, 12)
    collar(q, accent, a + V(1.75, 0, 0), (1, 0, 0), 3.0, 0.5, 12)
    lathe(q, "Gold", a - V(0.3, 0, 0), a + V(0.1, 0, 0), [(0, 1.0), (1, 1.3)], 7)
    for i in range(8):
        w = TAU * i / 8 + 0.3
        bolt(t, a + V(0.12, math.cos(w) * 2.3, math.sin(w) * 2.3), (-1, 0, 0), 0.34, "Detail")


def saddle(q, t, a, b, w=1.0, pin_ch="Gold"):
    """A stay from a joint or the spine to a plate, with a foot on both ends and a cross pin."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    beam(q, "Hardware", a, b, w, w * 0.8)
    for s in (1, -1):
        beam(t, "Detail", a + d * 0.3 + SIDE * s * (w + 0.1), b - d * 0.2 + SIDE * s * (w + 0.1), 0.24, 0.4)
    for p in (a.lerp(b, 0.33), a.lerp(b, 0.7)):
        rod(t, pin_ch, p - SIDE * (w + 0.6), p + SIDE * (w + 0.6), 0.34, 6)
    beam(t, "Detail", b - d * 0.5, b + d * 0.2, w + 0.5, w * 1.15)


def spine(q, t, a=KNEE, b=ANKLE, ch="Secondary", gap=2.6):
    """The bone of the blade, inside the bend: ribs with brass keys, lit slits between them and a cable on each flank."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    n = d.cross(SIDE).normalized()
    beam(q, "Hardware", a + d * 1.5, b - d * 1.0, 1.0, 1.0)
    length = (b - a).length - 4.0
    count = int(length / gap)
    for i in range(count):
        c = a + d * (2.8 + length * (i + 0.5) / count)
        beam(q, ch, c - d * 0.55, c + d * 0.55, 1.45, 1.4, 0.5)
        beam(q, "Gold", c - d * 0.3 - n * 1.4, c + d * 0.3 - n * 1.4, 0.7, 0.26, 0.15)
        bolt(t, c + SIDE * 1.45, SIDE, 0.28, "Detail")
        bolt(t, c - SIDE * 1.45, -SIDE, 0.28, "Detail")
        if i < count - 1:
            m = c + d * length / count / 2
            beam(q, "Glow", m - d * 0.22 - n * 0.95, m + d * 0.22 - n * 0.95, 0.66, 0.16, 0.05)
            beam(t, "Detail", m - d * 0.2, m + d * 0.2, 1.2, 1.2)
    for s in (1, -1):
        hose(q, [a + d * 1.2 + SIDE * s * 1.2 - n * 0.6, a + d * 5 + SIDE * s * 2.0 - n * 0.4, b - d * 5 + SIDE * s * 2.0 - n * 0.4, b - d * 0.8 + SIDE * s * 1.4], 0.32, 2.95)


def rams(q, a, b, y, r):
    """Two rams across the inside of a bend, with a shaft through both ends."""
    a, b = Vector(a), Vector(b)
    for s in (1, -1):
        ram(q, a + SIDE * s * y, b + SIDE * s * y, r)
    for e in (a, b):
        rod(q, "Detail", e - SIDE * (y + r * 1.6), e + SIDE * (y + r * 1.6), r * 0.45, 6)


def shin_rams(q, y=1.9):
    a, b = KNEE + V(-0.8, 0, -3.6), KNEE.lerp(ANKLE, 0.66) + V(-2.5, 0, -1.5)
    rams(q, a, b, y, 0.66)
    saddle(q, q, KNEE + V(-0.2, 0, -1.6), a, 0.7)
    saddle(q, q, KNEE.lerp(ANKLE, 0.72), b, 0.7)


def cuff(q, t, ch="Primary", spikes="Ivory"):
    """A spiked band around the lower end of the blade, over the ankle."""
    c = ANKLE - SHIN * 3.6
    lathe(q, ch, c - SHIN * 1.1, c + SHIN * 1.1, [(0, 2.3), (0.12, 2.75), (0.88, 2.75), (1, 2.3)], 10)
    for s in (-1, 1):
        collar(q, "Gold", c + SHIN * s * 0.98, SHIN, 2.95, 0.45, 10)
    u = SHIN.cross(SIDE).normalized()
    for i in range(6):
        a = TAU * (i + 0.5) / 6
        way = u * math.cos(a) + SIDE * math.sin(a)
        spike(q, spikes, c + way * 2.65, way - SHIN * 0.25, 1.35, 0.42, 4, None)
    beam(q, "Hardware", c, ANKLE, 1.3, 1.2)


def thigh_frame(q, t, hose_clamp="Gold"):
    """What every thigh of these legs has: the bearing, the hip and the bone, two rams under it and two hoses."""
    mount(q, t)
    drum(q, t, HIP, 2.45, 3.7)
    beam(q, "Hardware", HIP, KNEE, 1.1, 1.0)
    a, b = HIP + V(2.0, 0, -3.3), KNEE + V(-1.8, 0, -3.5)
    rams(q, a, b, 1.5, 0.62)
    saddle(q, t, HIP + V(1.2, 0, -1.0), a, 0.75)
    saddle(q, t, KNEE - WAY * 1.6, b, 0.75)
    for s in (1, -1):
        hose(q, [HIP + V(0.8, s * 2.9, -1.7), HIP + V(4.4, s * 3.1, -1.0), HIP + V(8.0, s * 2.6, 0.6), KNEE + V(-2.0, s * 2.6, -1.4)], 0.34, 2.95, clamp=hose_clamp)


def point(q, t, ch="Secondary", flank="Primary", trim="Gold", claws="Ivory"):
    """The foot: the ankle drum, then four blades around a core that close in one point."""
    drum(q, t, ANKLE, 1.85, 3.0, flank)
    d = (TIP - ANKLE).normalized()
    out = V(-d.z, 0, d.x)
    long = (TIP - ANKLE).length

    def on(u):
        return ANKLE + d * u

    pipe(q, "Hardware", [on(0.3), on(2.4), on(4.6), on(long - 0.35)], lambda u: (1.6, 1.5, 0.95, 0.12)[round(u * 3)], 7, 1)
    collar(q, "Glow", on(2.15), d, 1.75, 0.55, 10)
    collar(q, trim, on(2.8), d, 2.05, 0.6, 10)
    for way, c, wide in ((out, ch, 1.0), (-out, ch, 1.0), (SIDE, flank, 0.85), (-SIDE, flank, 0.85)):
        side = d.cross(way).normalized()
        rings = []
        for u, off, w, th in ((1.3, 1.45, 0.6, 0.4), (2.8, 2.05, 0.95, 0.55), (4.9, 1.2, 0.7, 0.42), (long, 0.04, 0.06, 0.05)):
            p = on(u) + way * off
            rings.append([tuple(p + side * wide * w * x + way * th * y) for x, y in ((-1, 0), (-0.4, 0.7), (0, 1.0), (0.4, 0.7), (1, 0), (0, -0.8))])
        q.loft(c, FLAT, rings)
        pipe(q, trim, [on(1.5) + way * 1.9, on(2.9) + way * 2.65, on(4.9) + way * 1.65], 0.18, 4, 1)
        bolt(q, on(3.5) + way * 2.25, way, 0.3, trim)
    for s in (1, -1):  # two dew claws beside the ankle
        for a in (-0.5, 0.5):
            way = (out * math.sin(a) + d * math.cos(a)).normalized()
            p = ANKLE + way * 2.1 + SIDE * s * 2.5
            pipe(q, claws, [p - way * 0.5, p + way * 0.7, p + way * 1.8 - SIDE * s * 0.5], lambda u: (0.6, 0.45, 0.08)[round(u * 2)], 5, 1)


def make(name, paints, shine, thigh, shin, foot, clean=False):
    b = Remake(name, (30, 12, 40), paints, MESHES)
    b.shine = shine
    for node, build_it in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        q = b.node(f"keep{node}", soft=0)
        build_it(q, b.node(f"trim{node}", soft=0, ornament=True))
    # With `clean`, one more bolt of each color on every joint. A mesh with nothing but kept and close-up faces would keep the
    # close-up ones, torn to shards, in the far model.
    for node, at, half, r in (("thigh", HIP, 3.7, 2.45), ("shin", KNEE, 3.8, 3.0), ("foot", ANKLE, 3.0, 1.85)) if clean else ():
        q = b.node(node, soft=0)
        for i, ch in enumerate(("Primary", "Secondary", "Gold", "Detail", "Glow")):
            a = TAU * (i + 0.5) / 8
            bolt(q, at + SIDE * (half + 0.38) + V(math.cos(a), 0, math.sin(a)) * r * 0.69, SIDE, 0.14, ch)
    return b


SHINE = dict(Primary=(0.45, 0.32), Secondary=(0.6, 0.4), Gold=(0.9, 0.26), Ivory=(0.0, 0.5), Hardware=(0.55, 0.38), Detail=(0.85, 0.32))


# ---------------------------------------------------------------- this leg


BLADE = line([(-11.4, 15.8), (-7.0, 17.0), (-2.4, 15.0), (1.8, 11.4), (5.2, 6.6), (7.6, 1.6), (9.2, -3.2), (10.6, -7.2), (11.6, -9.6)], 8)
SIZES = [(0.5, 0.5), (1.6, 1.5), (2.7, 2.4), (3.6, 3.0), (3.7, 3.0), (3.3, 2.8), (2.8, 2.4), (2.3, 2.0), (1.9, 1.7)]


def thigh(q, t):
    thigh_frame(q, t)
    at = line([HIP + WAY * 1.8 + RISE * 1.0, HIP + WAY * 6.0 + RISE * 1.7, HIP + WAY * 11.6 + RISE * 0.9])
    sizes = [(2.0, 1.7), (3.4, 2.9), (3.1, 2.6), (1.8, 1.5)]
    # A burning core that shows in the seams between three plates.
    core = shell_(q, "Glow", at, sizes, 0.06, 0.94, 0.62, flare=1.04, n=2)
    for tt in (0.34, 0.69):
        rim(q, core, tt, 1.08, 0.28, "Detail")
    for i, (t0, t1) in enumerate(((0.0, 0.31), (0.37, 0.66), (0.72, 1.0))):
        p = shell_(q, "Primary", at, sizes, t0, t1, 1.0, n=2, flip=-1 if RISE.dot(at(0.5)[1].cross(SIDE)) < 0 else 1)
        rim(q, p, t1 - (t1 - t0) * 0.08)
        studs(t, p, t0, t1)
        keel(q, p, t0 + 0.04, t1 - 0.05, n=2)
        cheek(q, q, p, t0 + 0.05, t1 - 0.08)
        vents(q, t, p, sizes, (t0 + t1) / 2, 2.6, glow=i == 1, solid=True)
        spot, out = p((t0 + t1) / 2, 0, 0.1)
        spike(q, "Ivory", spot, out - WAY * 0.5, 1.9, 0.52)


def horns(q, t):
    """The two long brass horns beside the blade, each on a shaft through the spine: ringed every 2.2 studs, thinner toward
    the tip, and seated at the lower end in a dark socket with a pointed brass cap."""
    radii = [0.06, 0.38, 0.66, 0.92, 1.0]
    for s in (1, -1):
        pts = [V(-9.2, s * 5.2, 12.2), V(-4.4, s * 5.1, 12.0), V(0.6, s * 4.8, 8.8), V(5.4, s * 4.1, 2.2), V(8.6, s * 3.2, -5.6)]
        path = horn(q, "Gold", pts, radii, 6, 3)
        steps = [(b - a).length for a, b in zip(path, path[1:])]
        long = sum(steps)

        def spot(far):
            """The point `far` studs from the tip, the way the horn runs there and how thick it is."""
            for i, step in enumerate(steps):
                if far <= step or i == len(steps) - 1:
                    f = min(far / step, 1.0)
                    return path[i].lerp(path[i + 1], f), (path[i + 1] - path[i]).normalized(), sized([(r,) for r in radii], (i + f) / len(steps))[0]
                far -= step

        far, i = 3.0, 0
        while far < long - 1.6:
            c, way, r = spot(far)
            collar(q, "Hardware" if i % 2 else "Gold", c, way, r * 1.3 + 0.08, 0.5 if i % 2 else 0.75, 6)
            far, i = far + 2.2, i + 1
        end, way, r = spot(long)
        lathe(q, "Hardware", end - way * 1.0, end + way * 0.4, [(0, r * 1.25), (0.2, r * 1.55), (1, r * 1.4)], 8)
        lathe(q, "Gold", end + way * 0.3, end + way * 2.3, [(0, r * 1.05), (0.45, r * 0.7), (1, 0.05)], 6)
        for k in range(4):
            u = way.orthogonal().normalized()
            out = u * math.cos(TAU * k / 4) + way.cross(u) * math.sin(TAU * k / 4)
            bolt(q, end - way * 0.3 + out * r * 1.42, out, 0.26, "Detail")
        for f in (0.52, 0.94):  # the mounts
            p, way, r = spot(long * f)
            foot_ = KNEE + SHIN * max(0.0, (p - KNEE).dot(SHIN))
            rod(q, "Detail", V(foot_.x, s * 0.8, foot_.z), p, 0.45, 6)
            m = V(foot_.x, s * 0.8, foot_.z).lerp(p, 0.55)
            collar(t, "Hardware", m, p - V(foot_.x, s * 0.8, foot_.z), 0.75, 0.7, 8)
            collar(q, "Primary", p, way, r * 1.45, 0.8, 8)


def shin(q, t):
    drum(q, t, KNEE, 3.0, 3.8, "Primary", eye=True, bands=True)
    spine(q, t)
    shin_rams(q)
    core = shell_(q, "Glow", BLADE, SIZES, 0.1, 0.97, 0.6, flare=1.04, n=8)
    for tt in (0.2175, 0.4025, 0.5875, 0.7625, 0.895):  # a dark hoop half covers each seam
        rim(q, core, tt, 1.08, 0.3, "Detail")
    cuts = ((0.04, 0.2), (0.235, 0.385), (0.42, 0.57), (0.605, 0.745), (0.78, 0.88), (0.91, 1.0))
    for i, (t0, t1) in enumerate(cuts):
        p = shell_(q, "Primary", BLADE, SIZES, t0, t1, 1.0, flare=1.15, n=3)
        rim(q, p, t1 - (t1 - t0) * 0.08, 1.17, 0.27)
        studs(t, p, t0, t1)
        tm = (t0 + t1) / 2
        if i < 5:
            keel(q, p, t0 + 0.015, t1 - 0.02, 0.32, n=2)
            cheek(q, q, p, t0 + 0.015, t1 - 0.03)
            vents(q, t, p, SIZES, tm, max(1.7, min(2.8, (t1 - t0) * 17)), glow=i % 2 == 0, solid=True)
        else:
            cheek(q, q, p, t0 + 0.01, t1 - 0.02, "Secondary", 0.1, 0.7)
        if i:
            belly(q, t, p, SIZES, tm)
        if 0 < i < 4:
            spot, out = p(t0 + 0.04, 0, 0.0)
            spike(q, "Ivory", spot, out * 0.8 - BLADE(t0)[1] * 0.7, 2.6 - 0.35 * i, 0.55)
    # The crest ends in one long curled point.
    tip, d = BLADE(0.05)
    horn(q, "Secondary", [tip, tip - d * 1.6 + V(0, 0, -0.5), V(-13.2, 0, 14.2), V(-13.9, 0, 12.2)], [0.9, 0.7, 0.45, 0.05], 6, 3)
    for f in (0.02, 0.06):
        c, dd = BLADE(f)
        collar(q, "Gold", c, dd, sized(SIZES, f)[0] * 1.35, 0.45, 8)
    # Stays that hold the blade off the knee and the spine.
    for a, tt in ((KNEE + V(0.2, 0, 1.6), 0.3), (KNEE + SHIN * 6.0, 0.52), (KNEE + SHIN * 13.0, 0.72), (KNEE + SHIN * 19.0, 0.89)):
        c, d = BLADE(tt)
        n = d.cross(SIDE).normalized()
        saddle(q, t, a, c - n * sized(SIZES, tt)[1] * 0.62, 0.8)
    horns(q, t)
    cuff(q, t)


def foot(q, t):
    point(q, t)


def build():
    return make("WarlordSpiderLeg", PAINTS, SHINE, thigh, shin, foot, clean=True)
