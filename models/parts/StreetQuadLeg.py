"""Fire Hydrant: a garage-built four-legged mech leg, a short thigh up to a high knee and one heavy round blade with a ribbed
cap, cobalt covers with a twin white stripe, coil-overs and polished pipes, down to one point.

The leg follows the scorpion of the reference sheet (photo by Paisley Scotland, CC BY) and the walkers of Generation Zero
(https://store.steampowered.com/app/704270). The finish follows side pipes (https://www.stainlessheaders.com/sidepipes).
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5).

The other two Street four-legged legs use the small pieces of this one. Everything is built low and clean into `keep` nodes, so
that the far model is the whole model."""

from kit.tier_street import *  # noqa: F403

GRADE = "Street"
PLAIN = 9800
PAINTS = dict(STREET, Detail="#5d636d", Accent="#c8ccd2")
MESHES = {
    f"{mesh}.{node.title()}": [(f"keep{node}", colors)]
    for node in ("thigh", "shin", "foot")
    for mesh, colors in (
        ("Primary", ("Primary",)),
        ("Secondary", ("Secondary", "Ivory")),
        ("Accent", ("Accent", "Copper", "Red", "Foam", "Gold")),
        ("Detail", ("Detail", "Hardware", "Rock", "Void")),
    )
}

HIP, KNEE, ANKLE, TIP = V(-20, 0, 0), V(-2.14, 0, 7.88), V(13.1, 0, -13.2), V(14.9, 0, -21.5)
CUFF, DOWN = V(12.2, 0, -9.7), V(0.336, 0, -0.942).normalized()
SIDE = V(0, 1, 0)


class Axis:
    """A straight line in the side view of the leg: u along it, n out across it, y to the side."""

    def __init__(self, a, b):
        self.a, self.d = V(a[0], 0, a[1]), V(b[0] - a[0], 0, b[1] - a[1]).normalized()
        self.n = V(-self.d.z, 0, self.d.x)
        self.long = V(b[0] - a[0], 0, b[1] - a[1]).length

    def __call__(self, u, n=0.0, y=0.0):
        return self.a + self.d * u + self.n * n + SIDE * y

    def round(self, u, r, a):
        """A point around the line: the angle a is 0 at the front (n) and 90 degrees toward +y."""
        return self(u, math.cos(a) * r, math.sin(a) * r)

    def out(self, a):
        return self.n * math.cos(a) + SIDE * math.sin(a)

    def flank(self, u, n, y):
        """A plane on the side of the leg that looks along y: its x runs down the leg."""
        s = 1 if y > 0 else -1
        return face(self(u, n, y), self.d, self.n, SIDE * s)

    def front(self, u, n, y=0.0):
        """A plane that looks out of the front: its y runs up the leg."""
        return face(self(u, n, y), SIDE, -self.d, self.n)

    def back(self, u, n, y=0.0):
        return face(self(u, n, y), SIDE, -self.d, -self.n)


# The thigh: from the hip drum to the knee.
THIGH = Axis((-17.19, 0), (-2.14, 7.88))


# ---------------------------------------------------------------- small pieces, all low and clean


def lathe(q, ch, a, b, prof, sides=14):
    q.turned(ch, a, b, prof, sides)


def rod(q, ch, a, b, r, sides=8):
    q.turned(ch, a, b, [(0, r), (1, r)], sides)


def solid(q, ch, rings):
    q.loft(ch, FLAT, [[tuple(p) for p in ring_] for ring_ in rings])


def bolt(q, at, way, r=0.34, ch="Accent"):
    """A flush bolt: a chrome pyramid with a flat top."""
    at, way = Vector(at), Vector(way).normalized()
    u = way.orthogonal().normalized()
    v = way.cross(u)
    bm = q.mesh[ch]
    low, top = ([bm.verts.new(at + way * h + (u * x + v * y) * r * k) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))] for h, k in ((-0.08, 1.1), (0.3, 0.72)))
    for i in range(4):
        bm.faces.new((low[i], low[(i + 1) % 4], top[(i + 1) % 4], top[i]))
    bm.faces.new(top)


def plate(q, ch, f, w, h, t=0.3, cut=0.4, outline=None):
    """A plate that lies on something: cut corners, sloped edges, no face underneath. f looks outwards."""
    o = outline or box(-w / 2, -h / 2, w / 2, h / 2, min(cut, w * 0.3, h * 0.3))
    bm = q.mesh[ch]
    low = [bm.verts.new(f @ V(x, y, -0.04)) for x, y in o]
    top = [bm.verts.new(f @ V(x * (1 - 0.2 / w), y * (1 - 0.2 / h), t)) for x, y in o]
    for i in range(len(o)):
        j = (i + 1) % len(o)
        bm.faces.new((low[i], low[j], top[j], top[i]))
    bm.faces.new(top)


def strip(q, ch, f, x, y, w, h, z, t=0.16, square=False):
    """A raised flat bar on the plane f, such as a stripe or a dark slot. `square` leaves the corners uncut, which costs half."""
    ends = box(-w / 2, -h / 2, w / 2, h / 2) if square else None
    plate(q, ch, f @ Matrix.Translation((x, y, z)), w, h, t, min(w, h) * 0.2, ends)


def stripes(q, f, length, z=0.3, w=0.62, gap=0.42, ch="Secondary", along_x=False, square=False):
    """The twin racing stripe along the y of f, or along its x."""
    for s in (1, -1):
        at = s * (gap + w) / 2
        strip(q, ch, f, 0 if along_x else at, at if along_x else 0, length if along_x else w, w if along_x else length, z, 0.18, square)


def louvres(q, f, w, h, n, ch="Primary", z=0.0, square=False):
    """A vented cover with dark-mouthed louvres along the x of f, and four flush bolts."""
    f = f @ Matrix.Translation((0, 0, z))
    plate(q, ch, f, w, h, 0.3, 0.5)
    step = (h - 0.7) / n
    x = w / 2 - 0.75
    for i in range(n):
        y = -h / 2 + 0.35 + step * (i + 0.5)
        strip(q, "Hardware", f, 0, y - step * 0.17, x * 2, step * 0.46, 0.27, 0.1, square)
        m = f @ Matrix.Translation((0, y + step * 0.2, 0.34)) @ Matrix.Rotation(math.radians(24), 4, "X")
        q.slab(ch, m, box(-x - 0.1, -step * 0.18, x + 0.1, step * 0.2), 0.16, 0.0)
    for i in (-1, 1):
        bolt(q, f @ V(i * (w / 2 - 0.4), i * (h / 2 - 0.4), 0.28), f.to_3x3() @ V(0, 0, 1), 0.3)


def hole(q, f, x, y, z, r=0.42):
    """A drilled hole: a chrome dimple ring with a dark floor."""
    n = f.to_3x3() @ V(0, 0, 1)
    at = f @ V(x, y, z)
    q.turned("Accent", at - n * 0.08, at + n * 0.14, [(0, r * 1.4), (1, r * 1.12)], 6)
    q.turned("Hardware", at + n * 0.06, at + n * 0.2, [(0, r * 0.84), (1, r * 0.78)], 6)


def drilled(q, f, w, h, spots, r=0.42, ch="Primary", t=0.32, z=0.0, outline=None):
    f = f @ Matrix.Translation((0, 0, z))
    plate(q, ch, f, w, h, t, min(w, h) * 0.2, outline)
    for x, y in spots:
        hole(q, f, x, y, t, r)


def vband(q, c, axis, r, w=0.7, at=(1, 0, 0), sides=12, ch="Accent"):
    """A V-band clamp: a chrome band with a dark groove and its T-bolt."""
    c, a = Vector(c), Vector(axis).normalized()
    q.turned(ch, c - a * w / 2, c + a * w / 2, [(0, r - 0.1), (0.25, r + 0.22), (0.75, r + 0.22), (1, r - 0.1)], sides)
    q.turned("Hardware", c - a * w * 0.1, c + a * w * 0.1, [(0, r + 0.26), (1, r + 0.26)], sides)
    u = Vector(at)
    u = (u - a * u.dot(a)).normalized()
    o, t = c + u * (r + 0.3), a.cross(u)
    rod(q, "Hardware", o - t * 0.7, o + t * 0.7, 0.22, 4)
    for s in (1, -1):
        rod(q, "Accent", o + t * s * 0.5, o + t * s * 0.82, 0.34, 4)


def collar(q, c, axis, r, w=0.6, ch="Detail", sides=6):
    c, a = Vector(c), Vector(axis).normalized()
    q.turned(ch, c - a * w / 2, c + a * w / 2, [(0, r - 0.1), (0.5, r), (1, r - 0.1)], sides)


def pipe_(q, pts, r, ch="Accent", sides=8, every=3.0, clamp_ch="Detail", smooth=3):
    """A polished pipe, clamped every few studs."""
    path = pipe(q, ch, [Vector(p) for p in pts], r, 6, 2)
    gone, n = every * 0.5, 0
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if every and gone >= every and (path[-1] - b).length > 1.0:
            gone, n = 0.0, n + 1
            collar(q, b, b - a, r + 0.2, 0.55, clamp_ch if n % 2 else "Hardware", 6)
    return path


def pipetip(q, a, d, long, r, sides=8):
    """The end of a polished pipe: chrome, straw and violet heat tint, a rolled lip and a dark mouth."""
    a, d = Vector(a), Vector(d).normalized()
    at = lambda k: a + d * long * k
    for k0, k1, ch in ((0, 0.45, "Accent"), (0.45, 0.68, "Copper"), (0.68, 0.82, "Foam"), (0.82, 1, "Accent")):
        q.turned(ch, at(k0), at(k1), [(0, r), (1, r)], sides)
    e = at(1)
    q.turned("Accent", e - d * 0.1, e + d * 0.35, [(0, r), (0.4, r + 0.16), (1, r)], sides)
    rod(q, "Hardware", e + d * 0.2, e + d * 0.42, r * 0.7, 6)


def coilover(q, a, b, R=0.9, turns=None, spring_ch="Secondary", sides=10):
    """A coil-over damper: dark body, chrome rod, a white spring between a red and a chrome seat, and an eye at both ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    long = (b - a).length
    rod(q, "Hardware", a, a + d * long * 0.55, R * 0.62, sides)
    rod(q, "Accent", a + d * long * 0.5, b, R * 0.38, 8)
    coil(q, spring_ch, a + d * long * 0.16, b - d * long * 0.16, R * 0.95, turns or max(4, round(long / (R * 1.6))), R * 0.24, 3, 7)
    for e, ch in ((a + d * long * 0.12, "Red"), (b - d * long * 0.12, "Accent")):
        q.turned(ch, e - d * 0.25, e + d * 0.25, [(0, R), (0.3, R * 1.3), (0.7, R * 1.3), (1, R)], sides)
    u = d.cross(SIDE).normalized().cross(d).normalized()
    for e in (a, b):
        rod(q, "Detail", e - u * R * 0.8, e + u * R * 0.8, R * 0.62, 8)
        rod(q, "Accent", e - u * R, e + u * R, R * 0.28, 6)


def anline(q, pts, r=0.3):
    """A braided hose with a red fitting on one end and a violet one on the other."""
    path = pipe(q, "Hardware", [Vector(p) for p in pts], r, 4, 2)
    gone = 1.6
    for a, b in zip(path, path[1:]):
        gone += (b - a).length
        if gone >= 3.6 and (path[-1] - b).length > 1.4:
            gone = 0.0
            collar(q, b, b - a, r + 0.18, 0.45, "Accent", 5)
    for e, f, c in ((path[0], path[1], "Red"), (path[-1], path[-2], "Foam")):
        d = (f - e).normalized()
        q.turned(c, e - d * 0.2, e + d * 0.7, [(0, r * 1.6), (0.2, r * 1.9), (0.8, r * 1.9), (1, r * 1.5)], 6)
        rod(q, "Accent", e + d * 0.65, e + d * 1.05, r * 1.35, 5)


def drum(q, at, half, r, cap="Primary", bolts=4, band=False):
    """A joint drum across the leg: dark body with two chrome lips, a cobalt cover, a chrome hub and flush bolts on both ends."""
    at = Vector(at)
    lathe(q, "Hardware", at - SIDE * half, at + SIDE * half, [(0, r * 0.86), (0.1, r), (0.9, r), (1, r * 0.86)], 12)
    if band:  # as many sides as the drum, and proud of it all round
        lathe(q, "Accent", at - SIDE * 0.45, at + SIDE * 0.45, [(0, r + 0.22), (1, r + 0.22)], 12)
    elif band is False:
        collar(q, at, SIDE, r + 0.08, 0.9, "Accent", 10)
    for s in (1, -1):
        e, o = at + SIDE * (s * half), SIDE * s
        lathe(q, "Accent", e - o * 0.1, e + o * 0.3, [(0, r * 0.82), (1, r * 0.76)], 12)
        lathe(q, cap, e + o * 0.26, e + o * 0.68, [(0, r * 0.66), (0.6, r * 0.64), (1, r * 0.52)], 12)
        lathe(q, "Accent", e + o * 0.62, e + o * 0.95, [(0, r * 0.3), (1, r * 0.2)], 6)
        for i in range(bolts):
            a = TAU * i / bolts + 0.5
            bolt(q, e + (o * 0.64) + V(math.cos(a), 0, math.sin(a)) * r * 0.43, o, r * 0.1, "Accent")


def hip(q):
    """The round black bearing on the mech, and the drum the thigh turns on."""
    lathe(q, "Hardware", HIP + V(0.45, 0, 0), HIP + V(2.4, 0, 0), [(0, 3.7), (0.1, 4.0), (0.4, 4.0), (1, 2.8)], 12)
    lathe(q, "Accent", HIP + V(0.9, 0, 0), HIP + V(1.45, 0, 0), [(0, 4.15), (0.5, 4.4), (1, 4.15)], 12)
    lathe(q, "Accent", HIP + V(0.2, 0, 0), HIP + V(0.7, 0, 0), [(0, 2.5), (1, 2.7)], 12)
    lathe(q, "Primary", HIP, HIP + V(0.35, 0, 0), [(0, 1.5), (1, 1.7)], 12)
    for i in range(4):
        a = TAU * i / 4 + 0.7
        bolt(q, HIP + V(0.3, math.cos(a) * 2.15, math.sin(a) * 2.15), (-1, 0, 0), 0.32)
    for i in range(4):
        a = TAU * i / 4 + 0.3
        at = V(0, math.cos(a), math.sin(a))
        bolt(q, HIP + V(1.6, 0, 0) + at * 3.45, (1, 0, 0), 0.4)
    drum(q, HIP + V(3.0, 0, 0), 3.3, 2.7, band=True)


def ram(q, a, b, r=0.62):
    """A chrome-rodded ram with a V-band on the barrel and an eye at both ends."""
    a, b = Vector(a), Vector(b)
    d = (b - a).normalized()
    m = a.lerp(b, 0.56)
    rod(q, "Detail", a, m, r, 8)
    rod(q, "Accent", m - d * 0.2, b, r * 0.62, 8)
    collar(q, m, d, r + 0.36, 0.7, "Accent", 8)
    collar(q, a.lerp(b, 0.22), d, r + 0.24, 1.0, "Hardware", 8)
    collar(q, a.lerp(b, 0.82), d, r + 0.1, 0.6, "Copper", 8)
    for e in (a, b):
        rod(q, "Hardware", e - SIDE * (r * 1.5), e + SIDE * (r * 1.5), r * 1.05, 8)
        rod(q, "Accent", e - SIDE * (r * 1.8), e + SIDE * (r * 1.8), r * 0.45, 4)


def thigh_base(q, ram_ch="Primary"):
    """What all three Street thighs stand on: the hip, a square bone, two rams under it and the bracket they hang from."""
    hip(q)
    A = THIGH
    solid(q, "Hardware", [[A(u, n, y) for y, n in box(-1.2, -1.1, 1.2, 1.1, 0.35)] for u in (1.0, 17.0)])
    a, c = V(-14.9, 0, -2.5), V(-3.3, 0, 5.2)
    solid(q, "Detail", [[V(x, y, z) for x, z in ((-16.4, -0.4), (-14.2, -0.4), (-14.2, -3.0), (-15.6, -3.2))] for y in (-1.9, 1.9)])
    for s in (1, -1):
        ram(q, a + SIDE * (s * 1.35), c + SIDE * (s * 1.35), 0.6)
    for t in (0.34, 0.66):
        m = a.lerp(c, t)
        rod(q, "Hardware", m - SIDE * 1.6, m + SIDE * 1.6, 0.34, 6)
    rod(q, "Accent", a - SIDE * 2.6, a + SIDE * 2.6, 0.5, 8)


def inner_ram(q):
    """The coil-over on the inside of the bend, from under the knee to the middle of the shin."""
    a, c = V(-2.9, 0, 4.9), V(5.0, 0, -6.6)
    coilover(q, a, c, 1.15)
    for s in (1, -1):  # the yoke at the knee
        solid(q, "Detail", [[V(x, s * y, z) for x, z in ((-3.9, 7.0), (-1.4, 6.6), (-2.2, 4.2), (-3.7, 4.3))] for y in (1.0, 1.45)])


def knee_drum(q, cap="Primary", half=4.5, r=2.85):
    drum(q, KNEE, half, r, cap, band=True)


def knee_stub(q, half=3.6, r=2.4):
    """The thigh's end of the knee: a plain drum that sits inside the shin's."""
    lathe(q, "Hardware", KNEE - SIDE * half, KNEE + SIDE * half, [(0, r * 0.85), (0.1, r), (0.9, r), (1, r * 0.85)], 12)


def ankle_drum(q, half=2.7, r=2.0, cap="Primary"):
    """The ankle: a short dark neck out of the cuff and its drum."""
    drum(q, ANKLE, half, r, cap, 4, band=None)  # the neck comes through the middle: a ring there would be cut to splinters
    lathe(q, "Hardware", CUFF + DOWN * 1.0, ANKLE, [(0, 2.3), (0.6, 2.1), (1, 1.5)], 10)


def cuff(q, r=3.5, down=2.4, ch="Primary"):
    """The collar at the end of the shin: chrome lip, cobalt band with a white ring, flush bolts."""
    A = CUFF
    lathe(q, "Accent", A - DOWN * 0.5, A + DOWN * 0.3, [(0, r), (0.5, r + 0.3), (1, r)], 14)
    lathe(q, ch, A + DOWN * 0.2, A + DOWN * down, [(0, r), (0.85, r), (1, r - 0.45)], 14)
    lathe(q, "Secondary", A + DOWN * (down * 0.55), A + DOWN * (down * 0.8), [(0, r + 0.14), (1, r + 0.14)], 14)
    lathe(q, "Hardware", A + DOWN * (down - 0.1), A + DOWN * (down + 0.45), [(0, r - 0.6), (1, r - 0.9)], 10)
    f = along(A, A + DOWN)
    for i in range(5):
        a = TAU * i / 5 + 0.2
        out = f.to_3x3() @ V(math.cos(a), math.sin(a), 0)
        bolt(q, A + DOWN * (down * 0.3) + out * (r - 0.02), out, 0.36)


# ---------------------------------------------------------------- leg 1: one round barrel on the thigh, a round blade


def sector(q, ch, A, u0, u1, r0, r1, a0, a1, seg=4, lip=0.28):
    """A thick curved cover around a line, from the angle a0 to a1 (degrees, 0 = front), with sloped end edges."""
    angles = [math.radians(a0 + (a1 - a0) * i / seg) for i in range(seg + 1)]
    rings = []
    for u, r in ((u0, r1 - lip), (u0 + lip, r1), (u1 - lip, r1), (u1, r1 - lip)):
        rings.append([A.round(u, r, a) for a in angles] + [A.round(u, r0, a) for a in reversed(angles)])
    solid(q, ch, rings)


def arcstripes(q, A, u0, u1, r, mid, ch="Secondary", w=0.62, gap=0.42):
    """The twin stripe lying on a round body, centred on the angle `mid`."""
    g, wide_ = math.degrees(gap / 2 / r), math.degrees(w / r)
    for s in (1, -1):
        sector(q, ch, A, u0, u1, r - 0.12, r + 0.17, mid + s * g, mid + s * (g + wide_), 1, 0.08)


def thigh(q):
    thigh_base(q)
    A = THIGH
    mid = 1.55  # how far the barrel lies above the bone
    B = Axis((A(2.0, mid).x, A(2.0, mid).z), (A(15.0, mid).x, A(15.0, mid).z))
    lathe(q, "Hardware", B(0), B(13.0), [(0, 1.8), (0.06, 2.5), (0.94, 2.5), (1, 1.8)], 14)
    # Covers: top with the twin stripe, a vented cover on each flank, dark between them.
    sector(q, "Primary", B, 1.6, 11.2, 2.4, 3.15, -48, 48, 5)
    arcstripes(q, B, 1.62, 11.18, 3.15, 0)
    for s in (1, -1):
        sector(q, "Primary", B, 1.6, 11.2, 2.4, 3.15, s * 56, s * 124, 4)
        louvres(q, B.flank(6.4, 0.0, s * 3.02), 7.4, 3.0, 4, "Primary")
        sector(q, "Detail", B, 2.6, 10.2, 2.4, 2.85, s * 134, s * 166, 2)
        anline(q, [B(0.4, -1.4, s * 1.9), B(3.4, -2.6, s * 2.1), B(9.0, -2.4, s * 2.5), B(13.2, -0.6, s * 2.2)], 0.28)
    vband(q, B(1.0), B.d, 3.0, 1.1, B.n)
    vband(q, B(11.9), B.d, 3.0, 1.1, SIDE)
    lathe(q, "Secondary", B(12.4), B(13.6), [(0, 2.9), (0.7, 2.7), (1, 2.0)], 14)
    knee_stub(q)


BLADE = Axis((-4.58, 16.9), (12.62, -10.46))


def shin(q):
    A = BLADE
    knee_drum(q)
    # The dark heart of the blade, seen between the covers.
    lathe(q, "Hardware", A(5.0), A(30.0), [(0, 2.6), (0.05, 3.05), (0.95, 3.05), (1, 2.6)], 14)

    # ---- the cap: a filler neck, a ribbed white dome with vents, a big V-band
    lathe(q, "Hardware", A(0.3), A(2.0), [(0, 1.1), (0.2, 1.5), (1, 1.5)], 10)
    lathe(q, "Accent", A(0.9), A(1.5), [(0, 1.7), (0.5, 1.9), (1, 1.7)], 14)
    lathe(q, "Detail", A(0.0), A(0.5), [(0, 0.8), (1, 1.25)], 8)
    dome = ((1.8, 1.9), (2.3, 2.7), (4.05, 3.7), (5.8, 4.1), (6.8, 4.15))
    lathe(q, "Primary", A(1.8), A(6.8), [((u - 1.8) / 5, r) for u, r in dome], 14)
    lathe(q, "Accent", A(2.5), A(3.0), [(0, 3.0), (0.5, 3.4), (1, 3.3)], 14)
    for way in (1, -1):  # the stripes, lying on the crown, in front and behind
        for y0, y1 in ((0.22, 0.86), (-0.86, -0.22)):
            solid(q, "Secondary", [[A(u, way * (math.sqrt(r * r - y * y) + k), y) for y, k in ((y0, -0.25), (y0, 0.2), (y1, 0.2), (y1, -0.25))] for u, r in ((1.95, 2.14), *dome[1:])])
    for i, deg in enumerate((52, 90, 130, -52, -90, -130)):  # ribs bent along the crown, sunk into it
        a = math.radians(deg)
        out, turn = A.out(a), A.out(a + math.pi / 2)
        rings = []
        for u, r, w in ((2.4, 2.8, 0.18), (4.05, 3.7, 0.28), (5.8, 4.1, 0.28)):
            p = A.round(u, r, a)
            rings.append([p - out * 0.3 - turn * w, p - out * 0.3 + turn * w, p + out * 0.26 + turn * w * 0.7, p + out * 0.26 - turn * w * 0.7])
        solid(q, "Accent" if i % 3 == 1 else "Hardware", rings)
    vband(q, A(7.5), A.d, 4.15, 1.5, -SIDE)

    # ---- upper barrel: front cover drilled and striped, vented flanks
    sector(q, "Primary", A, 8.5, 15.8, 3.0, 4.0, -52, 52, 5)
    arcstripes(q, A, 8.52, 15.78, 4.0, 0)
    for s in (1, -1):
        for u in (9.7, 12.1, 14.5):
            a = s * math.radians(34)
            hole(q, face(A.round(u, 3.98, a), A.d, A.out(a).cross(A.d), A.out(a)), 0, 0, 0.0, 0.46)
        sector(q, "Primary", A, 8.5, 15.8, 3.0, 4.0, s * 60, s * 122, 4)
        louvres(q, A.flank(12.15, -0.1, s * 3.9), 6.0, 3.9, 4, "Primary")

    vband(q, A(16.6), A.d, 3.85, 1.1, SIDE)

    # ---- lower barrel: a hatch in front, drilled flanks with a stripe
    sector(q, "Primary", A, 17.4, 24.0, 3.0, 3.95, -52, 52, 5)
    arcstripes(q, A, 17.42, 23.98, 3.95, 0)
    for s in (1, -1):
        for u in (18.6, 22.8):
            a = s * math.radians(36)
            bolt(q, A.round(u, 3.93, a), A.out(a), 0.36)
        sector(q, "Primary", A, 17.4, 24.0, 3.0, 3.95, s * 60, s * 122, 4)
        f = A.flank(20.7, 0.0, s * 3.82)
        drilled(q, f, 5.6, 3.6, [(x, -0.55) for x in (-1.6, 0.0, 1.6)], 0.46, "Primary", 0.3)
        strip(q, "Secondary", f, 0, 0.55, 5.0, 0.55, 0.3, 0.14)
        strip(q, "Secondary", f, 0, 1.33, 5.0, 0.3, 0.3, 0.14)
        for x in (-2.3, 2.3):
            bolt(q, f @ V(x, -1.3, 0.3), SIDE * s, 0.26)
    vband(q, A(24.8), A.d, 3.85, 1.2, -SIDE)

    # ---- lower sleeve: white with a cobalt ring, vents all around
    lathe(q, "Secondary", A(25.4), A(30.9), [(0, 3.5), (0.08, 3.75), (0.92, 3.75), (1, 3.4)], 14)
    lathe(q, "Primary", A(26.6), A(29.4), [(0, 3.9), (0.1, 4.02), (0.9, 4.02), (1, 3.9)], 14)
    for i in range(8):
        a = TAU * i / 8 + 0.2
        bolt(q, A.round(28.0, 4.0, a), A.out(a), 0.4)
    cuff(q, 3.6, 2.3)

    # ---- the inside of the bend: a spine plate, the coil-over, two polished pipes with heat-tinted ends
    for u0, u1 in ((17.6, 23.8),):
        sector(q, "Detail", A, u0, u1, 3.0, 3.4, 150, 210, 3)
        for u in (18.8, 20.7, 22.6):
            strip(q, "Hardware", A.back(u, 3.38), 0, 0, 2.4, 0.7, 0.0, 0.14)
    for s in (1, -1):
        path = [A(9.0, -2.6, s * 3.0), A(12.0, -4.2, s * 3.5), A(16.0, -4.3, s * 3.6), A(21.0, -4.2, s * 3.6), A(23.6, -4.1, s * 3.6)]
        line = pipe_(q, path, 0.72, every=3.2)
        run = 0.0  # one more clamp in the long stretch at the top
        for a, b in zip(line, line[1:]):
            run += (b - a).length
            if run > 7.0:
                collar(q, b, b - a, 0.98, 0.6, "Detail", 6)
                break
        collar(q, path[0], path[1] - path[0], 1.15, 0.8, "Hardware", 8)
        pipetip(q, path[-1], A.d, 3.3, 0.74)
        for u in (15.4, 22.4):  # brackets that hold the pipes
            solid(q, "Detail", [[A(u + du, n, s * y) for n, y in ((-4.2, 3.2), (-4.2, 3.8), (-2.2, 2.6), (-2.2, 2.0))] for du in (-0.4, 0.4)])
    inner_ram(q)
    for s in (1, -1):  # the bracket the coil-over ends on
        solid(q, "Detail", [[V(x, s * y, z) for x, z in ((4.0, -5.4), (7.2, -5.0), (7.8, -7.6), (4.6, -7.6))] for y in (0.9, 1.35)])


POINT = Axis((13.1, -13.2), (14.9, -21.5))


def steel_point(q, A, u0, r0, u1, sides=8):
    """The bare point: polished steel with heat tint, sharp at the end of A."""
    m = u0 + (u1 - u0) * 0.35
    lathe(q, "Detail", A(u0), A(m), [(0, r0), (1, r0 * 0.72)], sides)
    lathe(q, "Copper", A(m - 0.05), A(m + 0.6), [(0, r0 * 0.76), (1, r0 * 0.68)], sides)
    lathe(q, "Accent", A(m + 0.55), A(u1), [(0, r0 * 0.68), (0.45, r0 * 0.5), (1, 0.06)], sides)


def foot(q):
    ankle_drum(q)
    A = POINT
    lathe(q, "Hardware", A(0.6), A(4.6), [(0, 1.8), (1, 1.35)], 8)
    steel_point(q, A, 4.2, 1.45, A.long - 0.1)
    lathe(q, "Accent", A(3.9), A(4.7), [(0, 1.5), (0.25, 1.82), (0.75, 1.82), (1, 1.5)], 12)  # a whole ring below the plate
    lathe(q, "Hardware", A(4.22), A(4.38), [(0, 1.86), (1, 1.86)], 12)
    for s in (1, -1):  # two cobalt blades on the sides of the point, each with a white line
        ring_ = ((0.0, 1.0), (1.0, 2.3), (4.4, 1.6), (6.0, 0.2), (2.4, -1.7), (0.4, -1.3))
        solid(q, "Primary", [[A(u, n, s * y) for u, n in ring_] for y in (1.75, 2.45)])
        solid(q, "Secondary", [[A(u, n, s * y) for u, n in ((1.4, 0.55), (1.4, 1.15), (4.2, 0.65), (4.2, 0.15))] for y in (2.4, 2.62)])
        for u, n in ((1.2, -0.7), (2.8, -0.7)):
            bolt(q, A(u, n, s * 2.45), SIDE * s, 0.34)
    solid(q, "Primary", [[A(u, n, y) for u, n in ((1.2, 1.5), (1.4, 2.3), (3.2, 2.15), (3.65, 1.7), (3.5, 1.0))] for y in (-0.9, 0.9)])
    for y in (-0.42, 0.42):
        solid(q, "Secondary", [[A(u, n, y + dy) for u, n in ((1.45, 2.22), (1.45, 2.45), (3.2, 2.32), (3.2, 2.07))] for dy in (-0.22, 0.22)])


def make(name, build_thigh, build_shin, build_foot):
    b = Remake(name, (40, 18, 43), PAINTS, MESHES)
    look3(b)
    build_thigh(b.node("keepthigh", soft=0))
    build_shin(b.node("keepshin", soft=0))
    build_foot(b.node("keepfoot", soft=0))
    return b


def build():
    return make("StreetQuadLeg", thigh, shin, foot)
