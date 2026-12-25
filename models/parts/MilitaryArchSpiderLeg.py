"""Field Tripod: a thin, high arched spider leg with four army plates on its thigh, a long faceted blade on its shin and one point.

References: crab spider, photo by ToddonFlickr (CC BY); scorpion, photo by alex.ch (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from kit.remake import *  # noqa: F403
from parts.SalvageSpiderLeg import P, bar, digits

GRADE = "Military"
PAINTS = {"Primary": "#6f7a4e", "Secondary": "#454d35", "Accent": "#d8d2bd", "Hardware": "#1b1d1c", "Detail": "#8b8f8c"}
MESHES = {f"{c}.{p}": [(p.lower(), (c,)), ("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in PAINTS}
PLAIN = 9400

I4 = Matrix.Identity(4)
YY = Vector((0, 1, 0))
HIP, KNEE, ANKLE, TIP = P(-12.8, 0), P(1.5, 13.6), P(11.2, -6.5), P(14.2, -19.95)
CLIMB = (KNEE - HIP).normalized()
CROWN = Vector((-CLIMB.z, 0, CLIMB.x))


def arch(t, h=0.0, y=0.0):
    """A point along the thigh: how far from the hip, how far above the bone. The knee is 19.7 from the hip."""
    return HIP + CLIMB * t + CROWN * h + YY * y


def cyl(q, ch, a, b, r, sides=10, e=0.14):
    prof = [(0, r), (1, r)] if r < 0.95 else [(0, r * 0.82), (e, r), (1 - e, r), (1, r * 0.82)]
    spun(q, ch, a, b, prof, sides)


def bolt(q, at, n, r=0.32):
    """A flush bolt head: five sides and a face, open at the back, which sits in the plate."""
    at, n = Vector(at), Vector(n).normalized()
    u = n.orthogonal().normalized()
    v_ = n.cross(u)
    rings = [[at + n * h + (u * math.cos(TAU * i / 5) + v_ * math.sin(TAU * i / 5)) * rr for i in range(5)] for h, rr in ((-0.08, r), (0.2, r * 0.78))]
    bm = q.mesh["Detail"]
    low, top = [[bm.verts.new(p) for p in ring] for ring in rings]
    for i in range(5):
        bm.faces.new((low[i], low[(i + 1) % 5], top[(i + 1) % 5], top[i]))
    bm.faces.new(top)


class Seg:
    """One faceted armor plate with cut edges along a line in the side view. The line is the middle of its outer face."""

    def __init__(self, pts, ws, out, th=1.3):
        self.p, self.ws, self.th = [Vector(p) for p in pts], ws, th
        self.hint = Vector(out)

    def _lerp(self, line, t):
        f = min(max(t, 0), 1) * (len(line) - 1)
        i = min(int(f), len(line) - 2)
        return line[i] + (line[i + 1] - line[i]) * (f - i)

    def w(self, t):
        return self._lerp(self.ws, t)

    def along(self, t):
        return (self._lerp(self.p, min(t + 0.05, 1)) - self._lerp(self.p, max(t - 0.05, 0))).normalized()

    def n(self, t):
        a = self.along(t)
        n = Vector((-a.z, 0, a.x))
        return n if n.dot(self.hint) > 0 else -n

    def at(self, t, y=0.0, h=0.0):
        w = self.w(t)
        drop = max(0.0, abs(y) - w * 0.62) / (w * 0.38) * 0.55
        return self._lerp(self.p, t) + self.n(t) * (h - min(drop, 0.55)) + YY * y

    def build(self, q, ch, a=0.0, b=1.0, k=1.0, lift=0.0, th=None, n=3):
        th = th or self.th
        rings = []
        for j in range(n + 1):
            t = a + (b - a) * j / n
            w, e = self.w(t) * k, 0.88 if j in (0, n) else 1.0
            sec = [(-w, -th), (-w, -0.55), (-w * 0.62, 0), (w * 0.62, 0), (w, -0.55), (w, -th), (w * 0.6, -th - 0.25), (-w * 0.6, -th - 0.25)]
            base, up = self._lerp(self.p, t), self.n(t)
            rings.append([base + up * (h + lift) + YY * y * e for y, h in sec])
        q.loft(ch, I4, rings)

    def bar(self, q, ch, a, b, y, half, high=0.22, h=0.08):
        """A raised strip that follows the face."""
        rings = []
        for t in (a, (a + b) / 2, b):
            base, up = self.at(t, y, h), self.n(t)
            rings.append([base + YY * dy + up * dh for dy, dh in ((-half, -0.2), (half, -0.2), (half - 0.08, high), (-half + 0.08, high))])
        q.loft(ch, I4, rings)


def raised(q, k, s, pad, number, vents):
    """A flat panel on a curved plate, so that what lies on it stays at one height: a stencil, three vent bars or two stripes."""
    t = 0.5
    up, out = s.along(t), s.n(t)
    up = up if up.z > 0 else -up
    right = up.cross(out).normalized()
    c = s._lerp(s.p, t) + out * 0.3

    def block(ch, u, v, half_u, half_v, low, high, cut):
        def ring(d, h):
            a, b, e = half_u - d, half_v - d, max(cut - d * 0.4, 0.04)
            o = ((-a + e, -b), (a - e, -b), (a, -b + e), (a, b - e), (a - e, b), (-a + e, b), (-a, b - e), (-a, -b + e))
            return [c + right * (u + x) + up * (v + y) + out * h for x, y in o]

        k.loft(ch, I4, [ring(0, low), ring(0, high - 0.1), ring(0.1, high)])

    block(pad, 0, 0, 1.55, 1.35, -0.75, 0.25, 0.4)
    if number:
        digits(k, c + out * 0.27, right, up, "05", 1.6, "Accent")
    elif vents:
        for v in (-0.75, 0.0, 0.75):
            block("Hardware", 0, v, 1.05, 0.22, 0.1, 0.48, 0.1)
    else:
        for u in (-0.65, 0.65):
            block("Accent", u, 0, 0.26, 0.9, 0.1, 0.45, 0.1)


def plate_dress(q, k, s, pad="Secondary", number=False, eye=False, vents=True, flat=False):
    """What the grade puts on a plate: a raised inner cover, ribs, flush bolt rows, latches on the flanks and a stencil."""
    if flat:
        raised(q, k, s, pad, number, vents)
    else:
        s.build(k, pad, 0.2, 0.8, 0.5, 0.34, 0.5, 2)
    if flat:
        pass
    elif number:
        t = 0.5
        up = s.along(t)
        up = up if up.z > 0 else -up
        digits(k, s.at(t, 0, 0.37), up.cross(s.n(t)), up, "05", min(2.4, s.w(t) * 0.95), "Accent")
    elif vents:
        for t in (0.34, 0.5, 0.66):
            s.bar(k, "Hardware", t - 0.035, t + 0.035, 0, s.w(t) * 0.36, 0.14, 0.36)
    else:
        for y in (-0.8, 0.8):
            s.bar(k, "Accent", 0.3, 0.7, y, 0.24, 0.2, 0.34)
    for t in (0.1, 0.9):
        for y in (-0.48, 0.48):
            bolt(q, s.at(t, y * s.w(t)), s.n(t))
    for side in (-1, 1):
        w = s.w(0.5)
        # a quick latch: a black base and a steel lever
        base, up = s.at(0.5, side * (w + 0.02), -0.6), s.n(0.5)
        bar(k, "Hardware", base - up * 0.7, base + up * 0.3, 0.16, 0.7)
        bar(k, "Detail", base - up * 0.5 + YY * side * 0.18, base + up * 0.15 + YY * side * 0.18, 0.1, 0.34)
    if eye:
        t = 0.86 if flat else 0.5
        at, up = s.at(t, 0 if flat else s.w(t) * 0.34, 0.2), s.n(t)
        cyl(k, "Hardware", at - up * 0.2, at + up * 0.35, 0.45, 8)
        c, a = at + up * 0.62, s.along(t)
        k.loop("Detail", [c + a * math.cos(TAU * i / 8) * 0.42 + up * math.sin(TAU * i / 8) * 0.42 for i in range(8)], 0.15, 5)


def drum(q, k, at, half, r, cap="Primary"):
    """A joint: a black drum with two olive clamp bands, a steel rim and an eight sided cover with flush bolts on both ends."""
    spun(k, "Hardware", at - YY * half, at + YY * half, [(0, r * 0.82), (0.07, r), (0.93, r), (1, r * 0.82)], 14)
    for y in (-half * 0.48, half * 0.48):
        cyl(k, cap, at + YY * (y - 0.38), at + YY * (y + 0.38), r + 0.2, 12, 0.2)
    cyl(k, "Detail", at - YY * 0.22, at + YY * 0.22, r + 0.12, 14)
    for s in (-1, 1):
        cyl(k, "Detail", at + YY * s * (half - 0.15), at + YY * s * (half + 0.28), r * 0.88, 14)
        cyl(k, cap, at + YY * s * (half + 0.18), at + YY * s * (half + 0.66), r * 0.66, 8)
        cyl(k, "Accent", at + YY * s * (half + 0.5), at + YY * s * (half + 0.8), r * 0.3, 10)
        cyl(k, "Hardware", at + YY * s * (half + 0.72), at + YY * s * (half + 0.95), r * 0.15, 6)
        for i in range(4):
            t = TAU * i / 4 + 0.6
            bolt(q, at + Vector((math.cos(t) * r * 0.48, s * (half + 0.66), math.sin(t) * r * 0.48)), (0, s, 0))


def mount(q, k):
    """The round black bearing that joins the body, at the edge of the block, and the hip joint."""
    spun(k, "Hardware", P(-14.8, 0), P(-13.2, 0), [(0, 2.8), (0.18, 3.2), (0.8, 3.2), (1, 2.7)], 14)
    cyl(k, "Detail", P(-13.5, 0), P(-12.9, 0), 2.9, 14)
    cyl(k, "Secondary", P(-15.0, 0), P(-14.6, 0), 2.45, 8)
    spun(k, "Accent", P(-14.9, 0), P(-15.05, 0), [(0, 1.45), (1, 1.3)], 14)
    cyl(k, "Hardware", P(-14.95, 0), P(-15.1, 0), 0.8, 8)
    for i in range(6):
        t = TAU * i / 6
        bolt(q, (-15.0, math.cos(t) * 1.95, math.sin(t) * 1.95), (-1, 0, 0))
        bolt(q, (-12.9, math.cos(t + 0.5) * 2.45, math.sin(t + 0.5) * 2.45), (1, 0, 0))
    drum(q, k, HIP, 3.3, 2.1)


def ram(q, k, a, b, r, eyes=True):
    """A hydraulic ram: a painted barrel with a clamp and a gland, a bright rod, and an eye at both ends."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.58)
    cyl(k, "Secondary", a, m, r, 8, 0.08)
    cyl(k, "Hardware", m - u * 0.45, m + u * 0.35, r * 1.35, 8)
    cyl(k, "Detail", a.lerp(b, 0.22) - u * 0.25, a.lerp(b, 0.22) + u * 0.25, r * 1.22, 8)
    cyl(k, "Detail", m, b, r * 0.55, 6, 0.02)
    cyl(k, "Hardware", a.lerp(b, 0.8) - u * 0.25, a.lerp(b, 0.8) + u * 0.25, r * 0.9, 8)
    for e in (a, b):
        cyl(k, "Detail", e - YY * r * 1.4, e + YY * r * 1.4, r * 0.95, 6)
        for s in (-1, 1):
            bolt(q, e + YY * s * r * 1.35, (0, s, 0), r * 0.55)


def cable(k, pts, r=0.32):
    path = pipe(k, "Hardware", [Vector(p) for p in pts], r, 5, 2)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        cyl(k, "Detail", e, e + (n - e).normalized() * 0.9, r * 1.6, 6)
    steps = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(steps)
    n = max(1, math.ceil(total / 3.0) - 1)
    for i in range(n):
        left = total * (i + 1) / (n + 1)
        for a, b, d in zip(path, path[1:], steps):
            if left <= d:
                break
            left -= d
        at, u = a.lerp(b, left / d), (b - a).normalized()
        cyl(k, "Detail", at - u * 0.3, at + u * 0.3, r * 1.65, 6)


def beam(q, k, a, b, half=1.0, deep=0.85, cover=("Primary", "Secondary"), at=(0.3, 0.68), length=0.2, bolts=True):
    """A bone: a black box beam with steel ribs, and bolted army covers round it."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    n = u.cross(YY).normalized()
    bar(k, "Hardware", a, b, half, deep)
    for i in (1, 3, 5):
        c = a.lerp(b, i / 6 + 0.02)
        bar(k, "Detail", c - u * 0.22, c + u * 0.22, half + 0.18, deep + 0.18)
    for t, ch in zip(at, cover):
        c, d = a.lerp(b, t - length / 2), a.lerp(b, t + length / 2)
        bar(k, ch, c, d, half + 0.45, deep + 0.4)
        for s in (-1, 1):
            for e in (c.lerp(d, 0.2), c.lerp(d, 0.8)) if bolts else ():
                bolt(q, e + YY * s * (half + 0.45), (0, s, 0))
            bar(k, "Accent", c.lerp(d, 0.42) + YY * s * (half + 0.5), c.lerp(d, 0.58) + YY * s * (half + 0.5), 0.14, deep + 0.1)


def post(q, k, a, b, w=0.7, d=0.6):
    """A bracket with a foot clamp on the bone and a head under the plate."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    bar(k, "Hardware", a, b, w, d)
    bar(k, "Detail", a + u * 0.75, a + u * 1.25, w + 0.25, d + 0.25)
    bar(k, "Secondary", b - u * 0.55, b + u * 0.15, w + 0.45, d + 0.45)


def point(q, k, fork=False):
    """The foot: a joint, a faceted blade down to one sharp steel point, and army plates on it."""
    drum(q, k, ANKLE, 2.0, 1.85, "Secondary")
    a, b = ANKLE.lerp(TIP, 0.07), TIP
    u = (b - a).normalized()
    front = Vector((-u.z, 0, u.x))
    front = front if front.x > 0 else -front

    def S(t, x=0.0, y=0.0):
        return a.lerp(b, t) + front * x + YY * y

    def slab(ch, stations, y=0.0):
        k.loft(ch, I4, [[S(t, x, y + dy) for x, dy in ((-d, -w * 0.55), (-d * 0.55, -w), (d * 0.55, -w), (d, -w * 0.55), (d, w * 0.55), (d * 0.55, w), (-d * 0.55, w), (-d, w * 0.55))] for t, d, w in stations])

    if fork:
        slab("Hardware", [(0.0, 1.3, 1.9), (0.2, 1.35, 1.85)])
        for s in (-1, 1):
            k.loft("Hardware", I4, [[S(t, x, s * y + dy) for x, dy in ((-d, -w), (d, -w), (d, w), (-d, w))] for t, d, w, y in ((0.18, 1.2, 0.55, 1.25), (0.62, 0.9, 0.45, 0.85), (0.94, 0.3, 0.25, 0.25), (1.0, 0.06, 0.08, 0.08))])
            k.loft("Primary", I4, [[S(t, x, s * (y + dy)) for x, dy in ((-d, 0.0), (d, 0.0), (d * 0.6, w), (-d * 0.6, w))] for t, d, w, y in ((0.22, 0.95, 0.5, 1.7), (0.45, 0.85, 0.45, 1.42), (0.68, 0.45, 0.25, 1.05))])
            for t, y in ((0.28, 2.05), (0.45, 1.8), (0.6, 1.5)):
                bolt(q, S(t, 0, s * y), (0, s, 0))
    else:
        slab("Hardware", [(0.0, 1.35, 1.25), (0.3, 1.5, 1.2), (0.7, 0.95, 0.75), (1.0, 0.05, 0.06)])
        for s in (-1, 1):
            k.loft("Primary", I4, [[S(t, x, s * (y + dy)) for x, dy in ((-d, -0.2), (d - 0.15, -0.2), (d - 0.15, 0.35), (-d * 0.6, 0.35))] for t, d, y in ((0.08, 1.45, 1.22), (0.33, 1.55, 1.15), (0.62, 1.15, 0.8))])
            for t, y in ((0.22, 1.55), (0.38, 1.5), (0.55, 1.33)):
                bolt(q, S(t, 0, s * y), (0, s, 0))
    # the front edge: a bone wear strip on an olive guard, two clamps
    narrow = ((0.08, 1.45, 0.9, 0.55), (0.33, 1.55, 0.9, 0.55), (0.62, 1.15, 0.9, 0.55))
    guard = narrow if fork else ((0.08, 1.45, 1.69, 1.05), (0.33, 1.55, 1.62, 1.0), (0.62, 1.15, 1.27, 0.79))
    k.loft("Primary", I4, [[S(t, d + x, y) for x, y in ((-0.3, -w), (0.35, -e), (0.35, e), (-0.3, w))] for t, d, w, e in guard])
    bar(k, "Accent", S(0.15, 1.95), S(0.33, 1.97), 0.3, 0.12)
    for t in (0.14, 0.5):
        bar(k, "Secondary", S(t - 0.035), S(t + 0.035), 2.1 if fork else 1.65, 1.75 if t < 0.3 else 1.45)
    for t in (0.2, 0.4, 0.56):
        for y in (-0.3, 0.3):
            bolt(q, S(t, 1.83 - max(0, t - 0.33) * 1.3, y), front)


# The long blade on the shin, from above the knee down to the ankle.
BLADE = [(4.0, 17.6), (7.0, 11.6), (9.5, 5.6), (11.6, -0.6), (13.0, -7.0)]


def thigh(q, k):
    mount(q, k)
    beam(q, k, HIP + CLIMB * 1.0, KNEE - CLIMB * 1.0, 1.05, 0.9, ("Primary", "Secondary"), (0.27, 0.66), 0.24)
    # four faceted shells along the arch, each on two brackets, each over the next
    for i in range(4):
        t = 1.2 + i * 4.55
        big = (0.82, 0.96, 1.0, 0.9)[i]
        s = Seg([arch(t, 3.3), arch(t + 1.6, 4.35), arch(t + 3.4, 4.5), arch(t + 4.9, 3.6)], [2.5 * big, 3.3 * big, 3.45 * big, 3.0 * big], CROWN, 1.25)
        s.build(k, "Primary" if i % 2 == 0 else "Secondary")
        plate_dress(q, k, s, "Secondary" if i % 2 == 0 else "Primary", number=i == 1, eye=i == 2, vents=i != 3, flat=True)
        for f in (0.28, 0.72):
            p = arch(t + 4.9 * f)
            post(q, k, p, s.at(f, 0, -1.35))
    for y in (-1.7, 1.7):
        ram(q, k, arch(2.6, -2.3, y), arch(14.6, -2.3, y), 0.62)
    for t in (2.6, 14.6):
        bar(k, "Hardware", arch(t, -0.5), arch(t, -2.4), 1.9, 0.6)
    for y in (-1, 1):
        cable(k, [arch(1.4, -1.3, y * 2.4), arch(6.0, -1.5, y * 2.6), arch(11.0, -1.3, y * 2.5), arch(17.0, -1.5, y * 1.6)])


def shin(q, k):
    drum(q, k, KNEE, 2.9, 2.6, "Primary")
    a, b = KNEE.lerp(ANKLE, 0.05), KNEE.lerp(ANKLE, 0.93)
    beam(q, k, a, b, 0.95, 0.7, ("Secondary", "Primary"), (0.34, 0.8), 0.2)
    line = [P(x, z) for x, z in BLADE]
    whole = Seg(line, [1.8, 3.0, 3.1, 2.8, 2.0], (1, 0, 0.4), 1.0)
    cuts = ((0.0, 0.27), (0.29, 0.51), (0.53, 0.76), (0.78, 1.0))
    for i, (t0, t1) in enumerate(cuts):
        ts = [t0 + (t1 - t0) * j / 3 for j in range(4)]
        s = Seg([whole._lerp(whole.p, t) for t in ts], [whole.w(t) for t in ts], (1, 0, 0.4), 1.0)
        s.build(k, "Primary" if i != 2 else "Secondary")
        plate_dress(q, k, s, "Secondary" if i != 2 else "Primary", number=i == 1, eye=False, vents=i != 3, flat=True)
    # the dark rail under the plates, with its clamps, and three brackets down to the bone
    for t0, t1 in ((0.06, 0.34), (0.34, 0.64), (0.64, 0.96)):
        bar(k, "Hardware", whole.at(t0, 0, -1.4), whole.at(t1, 0, -1.4), 1.32, 0.3)
    for t in (0.14, 0.28, 0.52, 0.77, 0.9):
        a_, up = whole.along(t), whole.n(t)
        c = whole.at(t, 0, -1.45)
        bar(k, "Detail", c - a_ * 0.3, c + a_ * 0.3, 1.6, 0.65)
    for p, t in ((KNEE.lerp(ANKLE, 0.02), 0.14), (KNEE.lerp(ANKLE, 0.45), 0.52), (KNEE.lerp(ANKLE, 0.84), 0.86)):
        post(q, k, p, whole.at(t, 0, -1.6), 0.6, 0.55)
    for s in (-1, 1):
        ram(q, k, P(1.6, 10.6, s * 1.6), P(7.5, -0.9, s * 1.6), 0.48)
    for x, z in ((1.6, 10.6), (7.6, -0.9)):
        t = (KNEE.z - z) / (KNEE.z - ANKLE.z)
        c = KNEE.lerp(ANKLE, t)
        bar(k, "Hardware", c, P(x, z), 1.95, 0.5)


def build():
    b = Remake("MilitaryArchSpiderLeg", (30, 12, 40), PAINTS, MESHES)
    for name, make in (("thigh", thigh), ("shin", shin), ("foot", point)):
        q = b.node(name, soft=0)
        k = b.node("keep" + name, soft=0)
        make(q, k)
    return b
