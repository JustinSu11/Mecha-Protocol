"""Richter Stilt: an arched spider leg as a broken piece of the earth, a cracked ocher crust over dark rock with a molten light.

References from the sheet: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); and the spider legs
Justin approved on 2026-12-22.
y is sideways across the leg's side view, x is out, z is up. Joints: hip (-15,0,0), knee (1.5,0,13.6), ankle (11.2,0,-6.5),
tip (14.2,0,-20).

The other two Cataclysm arched legs use the small pieces of this one. The shapes of a leg are built low and clean into `keep`
nodes, so that the far model is the whole shape; rivets, braids, pebbles and ribs that only show close up are in `trim` nodes."""

import random

from kit.remake import *  # noqa: F403

GRADE = "Cataclysm"
PLAIN = 10400
PAINTS = dict(
    Primary="#b87820",  # ocher earth
    Secondary="#3c302c",  # dark rock
    Accent="#e8c27a",  # dry sand
    Gold="#e8c27a",
    Hardware="#17181c",
    Detail="#a2a6ac",
    Glow="#ffd21e",
)
GLOW = "#ffd21e"


def meshes():
    out = {}
    for node in ("thigh", "shin", "foot"):
        cap = node.title()
        for channel, holds in (
            ("Primary", ("Primary",)), ("Secondary", ("Secondary",)), ("Accent", ("Accent", "Gold")),
            ("Detail", ("Detail", "Hardware")), ("Glow", ("Glow",)),
        ):
            out[f"{channel}.{cap}"] = [(node, holds), (f"keep{node}", holds), (f"trim{node}", holds)]
    return out


MESHES = meshes()

V = Vector
SIDE = V((0, 1, 0))


def P(x, z, y=0.0):
    """A point in the side view of the leg."""
    return V((x, y, z))


HIP, KNEE, ANKLE, TIP = P(-15, 0), P(1.5, 13.6), P(11.2, -6.5), P(14.2, -19.95)
CLIMB = (KNEE - HIP).normalized()
CROWN = V((-CLIMB.z, 0, CLIMB.x))
FALL = (ANKLE - KNEE).normalized()
FRONT = V((-FALL.z, 0, FALL.x))


def th(t, h=0.0, y=0.0):
    """t studs from the hip toward the knee, h studs above that line."""
    return HIP + CLIMB * t + CROWN * h + SIDE * y


def sh(t, h=0.0, y=0.0):
    """t studs from the knee toward the ankle, h studs in front of that line."""
    return KNEE + FALL * t + FRONT * h + SIDE * y


# ---------------------------------------------------------------- shared small pieces


def lathe(q, ch, a, b, prof, sides=14):
    q.turned(ch, a, b, prof, sides)


def bolt(q, at, way, r=0.3, ch="Detail"):
    """A flush bolt: a pyramid with a flat top."""
    at, way = V(at), V(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    bm = q.mesh[ch]
    low, top = ([bm.verts.new(at + way * h + (u * x + v * y) * r * k) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for h, k in ((-0.12, 1.1), (0.3, 0.72)))
    for i in range(4):
        bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
    bm.faces.new(top)


def rivet_(q, at, way, r=0.26, ch="Detail"):
    """A round rivet with a washer, only for close up."""
    if getattr(q, "sparse", False):
        return
    at, way = V(at), V(way).normalized()
    q.turned(ch, at - way * 0.15, at + way * r * 1.1, [(0, r * 1.3), (0.45, r * 1.3), (0.46, r), (0.75, r * 0.9), (1, r * 0.35)], 9)


def chunk(q, ch, at, size, seed, way=(0, 0, 1)):
    """A broken stone: an eight-cornered block with every corner knocked somewhere else, longer along `way`."""
    d = random.Random(seed)
    at, w = V(at), V(way).normalized()
    u = w.orthogonal().normalized()
    v = w.cross(u)
    rings = []
    for z, k in ((-1.0, 0.55), (-0.15, 1.0), (0.95, 0.5)):
        ring_ = []
        for i in range(5):
            a = TAU * i / 5 + d.uniform(-0.35, 0.35) + seed
            r = size * k * d.uniform(0.7, 1.15)
            ring_.append(tuple(at + u * math.cos(a) * r + v * math.sin(a) * r + w * size * (z + d.uniform(-0.18, 0.18))))
        rings.append(ring_)
    q.loft(ch, FLAT, rings)


def hose(k, m, pts, r=0.3, every=3.0, ch="Hardware", band_="Accent"):
    """A feed hose with clamps every few studs and a nut on both ends. A braid is wound around it close up."""
    path = pipe(k, ch, [V(p) for p in pts], r, 4, 2)
    gone = every * 0.4
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= every and (path[-1] - b).length > 1.3:
            gone = 0.0
            d = (b - a).normalized()
            lathe(k, band_, b - d * 0.28, b + d * 0.28, [(0, r * 1.65), (1, r * 1.65)], 4)
    for e, f in ((path[0], path[1]), (path[-1], path[-2])):
        d = (f - e).normalized()
        lathe(k, "Detail", e - d * 0.25, e + d * 0.9, [(0, r * 1.7), (0.7, r * 1.7), (1, r * 1.15)], 6)
        lathe(m, band_, e + d * 0.85, e + d * 1.25, [(0, r * 1.35), (1, r * 1.35)], 14)
    spiral = []
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        f = along(a, b)
        for j in range(6):
            angle = i * 2.9 + j * 1.05
            spiral.append(f @ V((math.cos(angle) * r * 1.05, math.sin(angle) * r * 1.05, (b - a).length * j / 6)))
    pipe(m, "Detail", spiral, 0.09, 5, 1)


def ram(k, m, a, b, r=0.6, band_="Accent"):
    """A hydraulic ram: a black barrel with glands, a bright rod and an eye on a pin at both ends."""
    a, b = V(a), V(b)
    d = b - a
    mid, u = a + d * 0.57, d.normalized()
    lathe(k, "Hardware", a, mid, [(0, r * 0.7), (0.05, r), (0.95, r), (1, r * 0.8)], 8)
    lathe(k, "Detail", mid - u * 0.15, b, [(0, r * 0.58), (1, r * 0.58)], 6)
    for p, s in ((a + u * 0.7, 1.28), (a.lerp(mid, 0.5), 1.18), (mid - u * 0.3, 1.34), (mid.lerp(b, 0.55), 0.9)):
        lathe(k if s != 1.18 else m, band_, p - u * 0.3, p + u * 0.3, [(0, r * s), (1, r * s)], 8)
    for e in (a, b):
        lathe(k, "Hardware", e - SIDE * r * 1.25, e + SIDE * r * 1.25, [(0, r * 0.75), (0.15, r), (0.85, r), (1, r * 0.75)], 6)
        for s in (-1, 1):
            bolt(m, e + SIDE * s * r * 1.2, SIDE * s, r * 0.55)
    for f in (0.17, 0.39, 0.48):
        c = a + d * f
        lathe(m, "Detail", c - u * 0.14, c + u * 0.14, [(0, r * 1.02), (0.5, r * 1.16), (1, r * 1.02)], 20)
    side = u.orthogonal().normalized()
    for s in () if getattr(m, "sparse", False) else (-1, 1):
        pipe(m, "Detail", [a + u * 1.0 + side * s * r * 1.15, mid - u * 0.4 + side * s * r * 1.15], 0.12, 6, 1)


def beam(k, m, a, b, wide, high, rib="Detail"):
    """The black bone of a segment, with bright ribs and pins on its flanks."""
    a, b = V(a), V(b)
    f = along(a, b, (0, 1, 0))
    n = (b - a).length
    c = min(wide, high) * 0.4
    k.loft("Hardware", f, [[(x, y, z) for x, y in box(-wide, -high, wide, high, c)] for z in (0, n)])
    count = max(1, int(n / 3.2))
    for i in range(count):
        z = n * (i + 0.5) / count
        k.loft(rib, f, [[(x * s, y * s, z + dz) for x, y in box(-wide, -high, wide, high, c)] for dz, s in ((-0.24, 1.16), (0.24, 1.16))])
        if i < count - 1:
            zz = z + n / count * 0.5
            for s in () if getattr(m, "sparse", False) else (-1, 1):
                m.turned("Detail", f @ V((0, 0, zz)) + SIDE * s * (wide - 0.1), f @ V((0, 0, zz)) + SIDE * s * (wide + 0.3), [(0, 0.45), (0.7, 0.45), (1, 0.25)], 10)


def drum(k, m, at, r, half, ch="Primary", band_="Accent", eye=True):
    """A joint across the leg: a black barrel between two painted flanges, a band, bolts, cooling ribs and a light half hidden."""
    at = V(at)
    prof = [(0, r * 0.78), (0.05, r), (0.2, r), (0.23, r * 0.82), (0.77, r * 0.82), (0.8, r), (0.95, r), (1, r * 0.78)]
    lathe(k, "Hardware", at - SIDE * half, at + SIDE * half, prof, 12)
    lathe(k, ch, at - SIDE * half * 0.4, at + SIDE * half * 0.4, [(0, r * 0.96), (1, r * 0.96)], 12)
    lathe(k, band_, at - SIDE * half * 0.12, at + SIDE * half * 0.12, [(0, r * 1.05), (1, r * 1.05)], 12)
    for i in range(6):  # clamp bars across the barrel
        a = TAU * i / 6 + 0.25
        o = V((math.cos(a), 0, math.sin(a)))
        c = at + o * r * 0.98
        k.loft("Detail", face(c, SIDE, o.cross(SIDE), o), [[(x * s, y * s, z) for x, y in box(-half * 0.55, -0.24, half * 0.55, 0.24)] for z, s in ((-0.2, 1.0), (0.24, 0.86))])
    for s in (-1, 1):
        e = at + SIDE * s * half
        lathe(k, band_, e - SIDE * s * 0.15, e + SIDE * s * 0.3, [(0, r * 0.76), (0.6, r * 0.76), (1, r * 0.64)], 10)
        lathe(k, "Hardware", e + SIDE * s * 0.2, e + SIDE * s * 0.5, [(0, r * 0.52), (1, r * 0.48)], 8)
        if eye:
            lathe(k, "Glow", e + SIDE * s * 0.42, e + SIDE * s * 0.66, [(0, r * 0.3), (1, r * 0.12)], 6)
            lathe(m, "Detail", e + SIDE * s * 0.45, e + SIDE * s * 0.75, [(0, r * 0.13), (1, r * 0.09)], 12)
        for i in range(4):
            a = TAU * i / 4 + 0.4
            bolt(k, e + SIDE * s * 0.28 + V((math.cos(a), 0, math.sin(a))) * r * 0.63, SIDE * s, r * 0.11)
        for i in range(14):  # cooling ribs around the barrel, close up
            a = TAU * i / 14
            o = V((math.cos(a), 0, math.sin(a)))
            c = at + SIDE * s * half * 0.42 + o * r * 0.82
            pipe(m, "Detail", [c, c + SIDE * s * half * 0.3], 0.15, 7, 1)
        for i in range(12):
            a = TAU * i / 12
            rivet_(m, e - SIDE * s * half * 0.12 + V((math.cos(a), 0, math.sin(a))) * r * 0.98, (math.cos(a), 0, math.sin(a)), r * 0.09)


def mount(k, m, ch="Primary", band_="Accent"):
    """The black bearing on the mech at the hip, and the joint beside it."""
    lathe(k, "Hardware", HIP + V((0.45, 0, 0)), HIP + V((1.6, 0, 0)), [(0, 3.0), (0.15, 3.35), (0.8, 3.35), (1, 2.9)], 14)
    lathe(k, band_, HIP, HIP + V((0.7, 0, 0)), [(0, 2.3), (0, 2.9), (1, 2.9), (1, 2.3), (0, 2.3)], 14)
    lathe(k, "Detail", HIP + V((0.1, 0, 0)), HIP + V((0.7, 0, 0)), [(0, 0.8), (1, 1.1)], 10)
    for i in range(6):
        a = TAU * i / 6
        o = V((0.3, math.cos(a), math.sin(a)))
        pipe(m, "Detail", [HIP + o * 0.9, HIP + V((0.3, o.y * 2.5, o.z * 2.5))], 0.26, 8, 1)
    lathe(k, ch, HIP + V((1.4, 0, 0)), HIP + V((2.05, 0, 0)), [(0, 2.7), (0.6, 2.7), (1, 2.3)], 14)
    for i in range(5):
        a = TAU * i / 5 + 0.2
        bolt(k, HIP + V((1.55, math.cos(a) * 3.05, math.sin(a) * 3.05)), (1, 0, 0), 0.26)
    drum(k, m, HIP + V((2.9, 0, 0)), 2.2, 2.9, ch, band_, False)


# ---------------------------------------------------------------- masses: a path, a section around it and skin laid on it


class Way:
    """A smooth path through points, with the side it faces. `sizes` is (half width across the leg, half thickness) along it."""

    def __init__(self, points, sizes, out):
        self.path = curve([V(p) for p in points], 10)
        self.sizes, self.out = sizes, V(out)

    def at(self, t):
        x = min(max(t, 0), 1) * (len(self.path) - 1)
        i = min(int(x), len(self.path) - 2)
        return self.path[i].lerp(self.path[i + 1], x - i)

    def size(self, t):
        x = min(max(t, 0), 1) * (len(self.sizes) - 1)
        i = min(int(x), len(self.sizes) - 2)
        return [a + (b - a) * (x - i) for a, b in zip(self.sizes[i], self.sizes[i + 1])]

    def way(self, t):
        return (self.at(min(1, t + 0.03)) - self.at(max(0, t - 0.03))).normalized()

    def up(self, t):
        d = self.way(t)
        n = V((-d.z, 0, d.x)).normalized()
        return n if n.dot(self.out) > 0 else -n

    def surf(self, t, s, lift=0.0, grow=1.0):
        """A point on the skin and the way out of it. s is degrees around the path: 0 the crown, 90 the +y flank, 180 the belly."""
        a, b = self.size(t)
        n = self.up(t)
        c, si = math.cos(math.radians(s)), math.sin(math.radians(s))
        u = math.copysign(abs(si) ** 0.65, si)
        v = math.copysign(abs(c) ** 0.65, c)
        out = (n * (c / max(b, 0.1)) + SIDE * (si / max(a, 0.1))).normalized()
        return self.at(t) + SIDE * (u * a * grow) + n * (v * b * grow) + out * lift, out


def core(q, ch, w, t0, t1, grow=1.0, steps=5, sides=10):
    """The closed body of a mass, ends drawn in."""
    rings = []
    ts = [(t0, 0.55)] + [(t0 + (t1 - t0) * (0.08 + 0.84 * i / steps), 1.0) for i in range(steps + 1)] + [(t1, 0.55)]
    for t, k in ts:
        rings.append([tuple(w.surf(t, 360 * i / sides + 18, 0, grow * k)[0]) for i in range(sides)])
    q.loft(ch, FLAT, rings)


def skin(q, ch, w, grid, thick=0.45, inner=False, slope=0.0, low=-0.12):
    """A thick sheet on a mass. grid[i][j] is (t, s, lift): the rows go along the path, the columns around it."""
    bm = q.mesh[ch]
    n, m = len(grid), len(grid[0])
    top, bot = [], []
    for i, row_ in enumerate(grid):
        a, b = [], []
        for j, (t, s, lift) in enumerate(row_):
            p, out = w.surf(t, s, lift)
            b.append(bm.verts.new(p + out * low))
            inx, jnx = min(max(i, 0.0 + slope), n - 1 - slope), min(max(j, 0.0 + slope), m - 1 - slope)
            if slope and (inx != i or jnx != j):
                i0, j0 = min(int(inx), n - 2), min(int(jnx), m - 2)
                fi, fj = inx - i0, jnx - j0
                c = [grid[i0][j0], grid[i0 + 1][j0], grid[i0][j0 + 1], grid[i0 + 1][j0 + 1]]
                wts = [(1 - fi) * (1 - fj), fi * (1 - fj), (1 - fi) * fj, fi * fj]
                p, out = w.surf(*[sum(v[k] * f for v, f in zip(c, wts)) for k in range(3)])
            a.append(bm.verts.new(p + out * thick))
        top.append(a)
        bot.append(b)

    def quad(*vs):
        kept = []
        for v in vs:
            if all((v.co - o.co).length > 1e-4 for o in kept):
                kept.append(v)
        if len(kept) > 2:
            bm.faces.new(kept)

    for i in range(n - 1):
        for j in range(m - 1):
            quad(top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1])
            if inner:
                quad(bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j])
    for i in range(n - 1):
        quad(bot[i][0], bot[i + 1][0], top[i + 1][0], top[i][0])
        quad(bot[i + 1][m - 1], bot[i][m - 1], top[i][m - 1], top[i + 1][m - 1])
    for j in range(m - 1):
        quad(bot[0][j + 1], bot[0][j], top[0][j], top[0][j + 1])
        quad(bot[n - 1][j], bot[n - 1][j + 1], top[n - 1][j + 1], top[n - 1][j])


def joint_studs(b):
    """One tiny stud of each color inside every joint drum. A mesh with nothing but kept and close-up faces would keep the close-up
    ones, torn to shards, in the far model."""
    for node, at, half, r in (("thigh", HIP + V((2.9, 0, 0)), 2.9, 2.2), ("shin", KNEE, 3.2, 2.9), ("foot", ANKLE, 2.4, 2.0)):
        q = b.node(node, soft=0)
        for i, ch in enumerate(("Primary", "Secondary", "Accent", "Detail", "Glow")):
            a = TAU * i / 5
            bolt(q, at + SIDE * (half + 0.4) + V((math.cos(a), 0, math.sin(a))) * r * 0.42, SIDE, 0.1, ch)


def make(name, paints, thigh_, shin_, foot_, sparse=False):
    b = Remake(name, (30, 12, 40), paints, MESHES)
    b.shine = dict(Primary=(0.35, 0.45), Secondary=(0.35, 0.55), Accent=(0.6, 0.35), Gold=(0.6, 0.35), Hardware=(0.5, 0.35), Detail=(0.85, 0.35))
    for node, build_ in (("thigh", thigh_), ("shin", shin_), ("foot", foot_)):
        keep, trim = b.node(f"keep{node}", soft=0), b.node(f"trim{node}", soft=0, ornament=True)
        trim.sparse = sparse
        build_(keep, trim)
    joint_studs(b)
    return b


# ---------------------------------------------------------------- the masses of this leg's outline, the same for all three

HIPMASS = Way([P(-12.9, 2.0), P(-10.4, 4.6), P(-7.5, 7.0)], [(1.8, 1.1), (2.9, 2.0), (2.7, 1.9), (1.8, 1.3)], CROWN)
KNEEMASS = Way([P(-5.0, 10.4), P(-2.0, 13.6), P(1.2, 15.4), P(4.5, 15.0)], [(1.9, 1.2), (3.0, 2.1), (3.1, 2.1), (2.6, 1.7), (1.4, 0.8)], CROWN)
BLOCK = Way([P(9.2, 2.6), P(11.3, -1.4), P(12.2, -7.2)], [(1.8, 1.0), (2.9, 1.7), (3.6, 1.8), (2.8, 1.1)], (1, 0, 0.45))
NECK = (P(-8.0, 6.8), P(-4.4, 10.8))
RAIL = [P(3.6, 12.4), P(6.0, 9.4), P(8.2, 4.8), P(10.0, 1.0)]
COLLARS = ((-6.9, 8.1), (-5.3, 9.8))
SHINCOLLARS = ((5.8, 9.7, 3.0, 9.6), (8.0, 5.2, 5.2, 4.4))
TOE = P(12.3, -12.6)


def thigh_frame(k, m, ch="Primary", band_="Accent", collar=None, neck=True):
    """Everything of the thigh but its two masses: mount, bone, neck, ram and hoses."""
    mount(k, m, ch, band_)
    beam(k, m, th(2.4), KNEE - CLIMB * 1.6, 1.0, 1.05)
    if neck:
        a, b = NECK
        pipe(k, "Glow", [a - CLIMB * 0.6, b + CLIMB * 0.6], 0.95, 10, 1)
        d = (b - a).normalized()
        across_ = V((-d.z, 0, d.x))
        for s in (-1, 1):  # rails that half cover the light
            for o in (across_ * 0.95, SIDE * 1.0):
                pipe(k, "Hardware", [a - d * 0.8 + o * s, b + d * 0.8 + o * s], 0.27, 6, 1)
        for x, z in COLLARS:
            c = P(x, z)
            collar(k, m, c, d, 1.0)
            beam(k, m, c - across_ * 0.8 if across_.z > 0 else c + across_ * 0.8, c - CROWN * 2.6, 0.5, 0.45)
    # The ram under the arch, on a bracket at each end.
    a, b = th(4.6, -2.9), th(17.4, -3.3)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.15, b + SIDE * s * 1.15, 0.56, band_)
        hose(k, m, [th(2.8, -0.7, s * 2.3), th(6.0, -1.0, s * 1.9), th(11.0, -0.4, s * 1.7), th(16.0, -1.1, s * 1.9), th(19.5, -0.2, s * 2.4)], 0.3, 3.0, "Hardware", band_)
    for p, q_ in ((th(4.0), a), (th(18.0), b)):
        beam(k, m, p, q_, 0.55, 0.7, band_)
        pipe(k, "Detail", [q_ - SIDE * 2.2, q_ + SIDE * 2.2], 0.34, 8, 1)
    c = a.lerp(b, 0.5)
    lathe(k, band_, c - SIDE * 1.5, c + SIDE * 1.5, [(0, 0.45), (0.1, 0.62), (0.9, 0.62), (1, 0.45)], 8)
    beam(k, m, th(10.8), c, 0.4, 0.55, band_)


def shin_frame(k, m, ch="Primary", band_="Accent", collar=None, rail=True):
    """Everything of the shin but its big mass: knee, bone, rail with collars, ram and hoses."""
    drum(k, m, KNEE, 2.8, 3.2, ch, band_)
    beam(k, m, sh(1.6), sh(21.4), 0.85, 0.95)
    if rail:
        pipe(k, "Glow", [KNEE.lerp(RAIL[0], 0.4), *RAIL], 0.8, 6, 2)
        for s in (-1, 1):
            pipe(k, "Hardware", [V(p) + SIDE * s * 0.95 for p in (KNEE, *RAIL)], 0.3, 4, 2)
            pipe(m, "Hardware", [KNEE + V((0.9, 0, 0.2)), *[V(p) + V((0.8, 0, 0.35)) * 1 + SIDE * s * 0.35 for p in RAIL]], 0.24, 4, 2)
    for x, z, bx, bz in SHINCOLLARS if rail else ():
        c = P(x, z)
        collar(k, m, c, FALL, 1.05)
        beam(k, m, c - V((0.6, 0, 0.3)), P(bx - 0.2, bz - 0.6), 0.55, 0.5)
    a, b = sh(3.4, -2.7), sh(16.4, -2.4)
    for s in (-1, 1):
        ram(k, m, a + SIDE * s * 1.15, b + SIDE * s * 1.15, 0.52, band_)
        hose(k, m, [sh(1.2, -1.6, s * 2.6), sh(5.0, -0.6, s * 1.8), sh(10.0, -1.2, s * 1.5), sh(15.0, -0.5, s * 1.6), sh(20.0, -0.8, s * 2.0)], 0.28, 3.0, "Hardware", band_)
    for p, q_ in ((sh(2.6), a), (sh(16.4), b)):
        beam(k, m, p, q_, 0.5, 0.65, band_)
        pipe(k, "Detail", [q_ - SIDE * 2.0, q_ + SIDE * 2.0], 0.32, 8, 1)


def foot_frame(k, m, ch="Primary", band_="Accent"):
    """The ankle drum and the one long point, black with a steel edge."""
    drum(k, m, ANKLE, 2.0, 2.4, ch, band_)
    pts = [ANKLE, TOE, TIP]
    pipe(k, "Hardware", pts, lambda t: max(0.06, 1.5 * (1 - t) ** 0.55), 8, 6)
    for t, r in ((0.27, 1.55), (0.6, 1.12)):
        c = ANKLE.lerp(TOE, t * 2) if t < 0.5 else TOE.lerp(TIP, t * 2 - 1)
        d = (TIP - ANKLE).normalized()
        lathe(k, band_, c - d * 0.35, c + d * 0.35, [(0, r), (1, r - 0.08)], 10)
        lathe(m, "Detail", c - d * 0.65, c - d * 0.4, [(0, r), (1, r)], 16)
    for s in (-1, 1):
        for i in range(5):
            p = ANKLE.lerp(TIP, 0.18 + i * 0.13)
            rivet_(m, p + SIDE * s * (1.4 - i * 0.2), SIDE * s, 0.22)


# ---------------------------------------------------------------- Richter Stilt: a cracked crust over rock


def crust(k, m, w, cuts, seed, t0=0.0, t1=1.0, spans=((-50, 46), (57, 94), (-94, -57), (103, 257))):
    """Broken plates of earth around a mass, with crooked gaps between them where the molten light shows."""
    d = random.Random(seed)
    core(k, "Secondary", w, t0 + 0.02, t1 - 0.02, 0.74, 4, 9)
    core(k, "Glow", w, t0 + 0.05, t1 - 0.05, 1.0, 4, 12)
    edges = [t0, *cuts, t1]
    count = len(edges) - 1
    # Each cut zigzags, and both plates beside it follow the same line.
    zig = [[0.0 if i in (0, count) else (0.045 if (j + i) % 2 else -0.045) * d.uniform(0.6, 1.4) for j in range(3)] for i in range(count + 1)]
    for si, (s0, s1) in enumerate(spans):
        for i in range(count):
            gap = 0.03
            a0, a1 = edges[i] + (gap if i else 0), edges[i + 1] - (gap if i < count - 1 else 0)
            lift = d.uniform(0.0, 0.28)
            wob = [d.uniform(-9, 9) for _ in range(3)]
            grid = []
            for r in range(3):
                f = r / 2
                row_ = []
                for j in range(5 if si == 3 else 3):
                    g = j / (4 if si == 3 else 2)
                    t = (a0 + zig[i][j % 3] * (si % 2 * 2 - 1)) * (1 - f) + (a1 + zig[i + 1][j % 3] * (si % 2 * 2 - 1)) * f
                    s = s0 + (s1 - s0) * g + (wob[r] * 0.7 if j == 0 else -wob[r] * 0.7 if j == (4 if si == 3 else 2) else 0)
                    row_.append((t, s, lift))
                grid.append(row_)
            # A plate of dark rock, and the ocher crust inset on it: a dark edge on both sides of every seam.
            skin(k, "Secondary", w, grid, 0.42, False, 0.16)
            if si != 3:
                n = len(grid[0]) - 1
                face_ = [
                    [(t + (0.04, 0.0, -0.04)[r], s + (7 if j == 0 else -7 if j == n else 0), lf) for j, (t, s, lf) in enumerate(row_)]
                    for r, row_ in enumerate(grid)
                ]
                skin(k, "Primary", w, face_, 0.62, False, 0.16, 0.3)
            # A raised stratum on the middle of the plate, its own broken shape.
            mid, ms = (a0 + a1) / 2, (s0 + s1) / 2
            ht, hs = (a1 - a0) * 0.3, (s1 - s0) * 0.27
            top = [
                [(mid - ht, ms - hs * 0.6, lift + 0.4), (mid - ht * 1.15, ms + hs, lift + 0.4)],
                [(mid + ht * 0.1, ms - hs, lift + 0.4), (mid - ht * 0.2, ms + hs * 0.45, lift + 0.4)],
                [(mid + ht, ms - hs * 0.35, lift + 0.4), (mid + ht * 0.7, ms + hs * 0.8, lift + 0.4)],
            ]
            skin(m if si == 3 else k, "Primary" if si == 3 else "Accent" if si == 0 and i % 2 == 0 else "Secondary" if (i + si) % 2 else "Primary", w, top, 0.34, False, 0.12, 0.0)
            # A crack that splits the plate, and iron bolts in its corners.
            crack = [w.surf(a0 + (a1 - a0) * f, ms + (s1 - s0) * o, lift + 0.56)[0] for f, o in ((0.04, 0.34), (0.3, 0.24), (0.42, 0.4), (0.74, 0.22), (0.96, 0.33))]
            if si in (1, 2):
                pipe(m, "Secondary", crack, 0.11, 5, 1)
            for f, g in ((0.2, 0.2), (0.8, 0.8)):
                    p, out = w.surf(a0 + (a1 - a0) * f, s0 + (s1 - s0) * g, lift + 0.62)
                    bolt(m, p, out, 0.24)
            for n in range(1):  # gravel baked on the crust
                p, out = w.surf(a0 + (a1 - a0) * d.uniform(0.08, 0.92), s0 + (s1 - s0) * d.uniform(0.06, 0.94), lift + 0.5)
                chunk(m, "Primary" if n % 3 else "Secondary", p, d.uniform(0.14, 0.24), seed + n * 7 + i, out)
    # Iron staples that hold the crust together across the cracks.
    for i, c in enumerate(cuts):
        for s in (-4, 91, -88):
            a, oa = w.surf(c - 0.07, s, 0.4)
            b, ob = w.surf(c + 0.07, s, 0.4)
            pipe(m, "Detail", [a, a + oa * 0.5, b + ob * 0.5, b], 0.2, 4, 1)


def rock_collar(k, m, c, d, size):
    """A ring of broken rock around the light, held by an iron band."""
    u = V((-d.z, 0, d.x)).normalized()
    lathe(k, "Secondary", c - d * 0.75, c + d * 0.75, [(0, 1.3 * size), (0.2, 1.75 * size), (0.75, 1.65 * size), (1, 1.25 * size)], 6)
    lathe(k, "Detail", c - d * 0.22, c + d * 0.22, [(0, 1.86 * size), (1, 1.86 * size)], 8)
    for i, o in enumerate((u * 1.0, u * -1.0, SIDE * 1.0, SIDE * -1.0)):
        chunk(k, "Primary", c + o * 1.65 * size + d * (0.35 if i % 2 else -0.35), 0.66, 31 + i, d)
        bolt(m, c + (o + (SIDE if i < 2 else u) * 0.55).normalized() * 1.84 * size, o, 0.24)
    for i in range(10):
        a = TAU * i / 10 + 0.2
        o = u * math.cos(a) + SIDE * math.sin(a)
        if i % 5 == 0:
            chunk(m, "Secondary", c + o * 1.55 * size + d * 0.55, 0.24, i + 3, o)


def shards(k, m, spots, seed=5):
    """Loose slabs of the crust that circle the leg."""
    d = random.Random(seed)
    for i, (x, y, z, size) in enumerate(spots):
        at = P(x, z, y)
        way = V((d.uniform(-1, 1), d.uniform(-1, 1), d.uniform(-0.4, 1))).normalized()
        chunk(k, "Secondary", at, size, i * 3 + 1, way)
        chunk(k, "Primary", at + way * size * 0.72, size * 0.7, i * 5 + 2, way)
        for n in range(1):
            o = V((d.uniform(-1, 1), d.uniform(-1, 1), d.uniform(-1, 1))).normalized()
            chunk(m, "Accent" if n % 2 else "Secondary", at + o * size * 1.45, size * 0.2, i + n * 11, o)


def richter(m, k, at, r, half):
    """The seismograph on a joint: a sand white dial on both faces with the trace of a quake across it."""
    for s in (-1, 1):
        e = at + SIDE * s * (half + 0.45)
        lathe(k, "Accent", e, e + SIDE * s * 0.4, [(0, r), (0.7, r), (1, r * 0.9)], 14)
        trace = [(-0.86, 0), (-0.55, 0), (-0.4, 0.22), (-0.26, -0.34), (-0.08, 0.66), (0.12, -0.7), (0.3, 0.4), (0.44, -0.16), (0.56, 0), (0.86, 0)]
        pipe(k, "Hardware", [e + SIDE * s * 0.45 + V((x * r, 0, z * r)) for x, z in trace], 0.14, 4, 1)
        for i in range(16):
            a = TAU * i / 16
            o = V((math.cos(a), 0, math.sin(a)))
            pipe(m, "Hardware", [e + SIDE * s * 0.42 + o * r * 0.74, e + SIDE * s * 0.42 + o * r * 0.9], 0.07, 4, 1)


def thigh(k, m):
    thigh_frame(k, m, "Primary", "Accent", rock_collar)
    crust(k, m, HIPMASS, (0.52,), 11)
    crust(k, m, KNEEMASS, (0.34, 0.67), 23, 0.0, 0.97)
    # A saddle of iron under each mass, down to the bone.
    for w, t, bone in ((HIPMASS, 0.3, th(4.6)), (HIPMASS, 0.75, th(8.8)), (KNEEMASS, 0.25, th(16.4)), (KNEEMASS, 0.56, th(20.6))):
        p, _ = w.surf(t, 180, -0.3)
        beam(k, m, bone, p, 0.75, 0.6)
    # The fault spine: tipped slabs of rock along the crown, biggest at the knee.
    for w, t, size in ((HIPMASS, 0.32, 0.75), (HIPMASS, 0.72, 0.7), (KNEEMASS, 0.2, 0.75), (KNEEMASS, 0.5, 0.85), (KNEEMASS, 0.8, 0.7)):
        p, out = w.surf(t, 4, 0.6)
        chunk(k, "Secondary", p, size, int(t * 100), out - w.way(t) * 0.7)
        chunk(k, "Accent", p + out * size * 0.7 - w.way(t) * size * 0.45, size * 0.55, int(t * 70), out - w.way(t))
    # The knee mass ends in a broken stone beak.
    chunk(k, "Secondary", KNEEMASS.at(0.98), 1.0, 8, KNEEMASS.way(1.0))
    shards(k, m, [(-12.6, 3.6, 7.6, 0.75), (-9.0, -3.9, 9.6, 0.8), (-6.2, 4.6, 4.2, 0.6), (-4.2, -4.7, 15.4, 0.75), (1.4, 4.9, 17.3, 0.65), (-7.2, 1.0, 11.8, 0.55)], 5)


def shin(k, m):
    shin_frame(k, m, "Primary", "Accent", rock_collar)
    richter(m, k, KNEE, 1.85, 3.2)
    crust(k, m, BLOCK, (0.36, 0.68), 41)
    for t, s_t in ((0.28, 12.6), (0.8, 19.6)):
        p, _ = BLOCK.surf(t, 180, -0.3)
        beam(k, m, sh(s_t), p, 0.9, 0.7)
    for t, size in ((0.2, 0.65), (0.53, 0.8), (0.83, 0.65)):
        p, out = BLOCK.surf(t, 2, 0.5)
        chunk(k, "Secondary", p, size, int(t * 90), out - BLOCK.way(t) * 0.8)
    shards(k, m, [(8.0, 4.4, 11.8, 0.65), (12.8, -3.8, 4.4, 0.75), (8.4, 4.8, -0.6, 0.6), (13.8, 3.6, 2.4, 0.55)], 9)


def foot(k, m):
    foot_frame(k, m, "Primary", "Accent")
    guard = Way([P(12.2, -8.0), P(13.0, -11.6), P(13.5, -15.2)], [(1.8, 0.9), (1.75, 0.95), (1.2, 0.7), (0.3, 0.25)], (1, 0, 0.2))
    crust(k, m, guard, (0.47,), 57, 0.0, 1.0, ((-55, 55), (66, 118), (-118, -66), (128, 232)))
    for s in (-1, 1):
        chunk(k, "Secondary", ANKLE + V((0.4, s * 2.0, -2.2)), 0.85, 12 + s, (0.2, 0, -1))
        chunk(k, "Primary", ANKLE + V((0.7, s * 1.6, -3.4)), 0.6, 15 + s, (0.2, 0, -1))


def build():
    return make("CataclysmArchSpiderLeg", PAINTS, thigh, shin, foot, sparse=True)
