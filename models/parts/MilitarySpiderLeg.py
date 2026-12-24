"""Recon Crawler: a hooked crab leg in faceted olive plates with exact gaps, over black machinery and rams.

References: crab spider, photo by ToddonFlickr (CC BY); crab, photo by Jeff Wilcox (CC BY); both on the reference sheet, with
the spider legs Justin approved on 2026-12-22. y is sideways across the leg's side view, x is out, z is up."""

from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PAINTS = dict(COL)  # noqa: F405
PLAIN = 9000
MESHES = {f"{m}.{p}": [("keep" + p.lower(), (m,))] for p in ("Thigh", "Shin", "Foot") for m in PAINTS}
I4 = Matrix.Identity(4)
YY = Vector((0, 1, 0))


def P(x, z, y=0.0):
    return Vector((x, y, z))


HIP, KNEE, ANKLE, TIP = P(-12.8, 0), P(-1.0, 6.6), P(12.0, -13.2), P(13.9, -19.9)
WAY = (KNEE - HIP).normalized()
RISE = Vector((-WAY.z, 0, WAY.x))


def on(t, h=0.0, y=0.0):
    """A point along the thigh: how far from the hip, how far above the bone, how far to the side."""
    return HIP + WAY * t + RISE * h + YY * y


def cyl(q, ch, a, b, r, sides=8, ends=0.12):
    prof = [(0, r), (1, r * 0.88)] if r < 1.3 else [(0, r * 0.8), (ends, r), (1 - ends, r), (1, r * 0.8)]
    spun(q, ch, a, b, prof, sides)


def bolt(q, at, n, r=0.3, ch="Detail"):
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.12, at + n * 0.2, [(0, r), (1, r * 0.75)], 5)


def bar(q, ch, a, b, w, d=None):
    """A strut with cut edges from a to b: w across (y), d in the side view."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    n = u.cross(YY).normalized()
    d = d or w
    c = min(w, d) * 0.3
    o = [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]
    q.loft(ch, I4, [[p + YY * y + n * h for y, h in o] for p in (a, b)])


def cheek(q, ch, pts, y, s, depth=0.6, c=0.2):
    """A plate seen from the side: an (x, z) outline, `depth` thick, its chamfered face at s * y."""
    e = [Vector(p) for p in pts]
    t = inset(pts, c)
    q.loft(ch, I4, [[(p.x, s * (y - depth), p.y) for p in e], [(p.x, s * (y - c), p.y) for p in e], [(p.x, s * y, p.y) for p in t]])


class Shell:
    """One crab segment along a line of the side view. `line` is its outer ridge, `half` its half widths."""

    def __init__(self, line, half, thick, out, lip=0.3, facet=False):
        self.facet = facet  # flat top and two flat sides with hard edges, in place of the soft crown
        self.line = [Vector((x, 0, z)) for x, z in line]
        self.half, self.thick, self.lip = half, thick, lip
        self.out = Vector(out).normalized()

    def at(self, s):
        f = s * (len(self.line) - 1)
        i = min(int(f), len(self.line) - 2)
        k = f - i
        a, b = self.line[i], self.line[i + 1]
        tan = (b - a).normalized()
        n = Vector((-tan.z, 0, tan.x))
        if n.dot(self.out) < 0:
            n = -n
        w = self.half[i] + (self.half[i + 1] - self.half[i]) * k
        return a.lerp(b, k) + n * self.lip * s, tan, n, w

    def top(self, s, y=0.0, h=0.0):
        p, _, n, w = self.at(s)
        if self.facet:
            c, dx = self.chamfer(w)
            return p + n * (h - c * max(0.0, abs(y) - (w - dx)) / dx) + YY * y
        flat = w * 0.62
        keel = 0.25 * (1 - abs(y) / flat) if abs(y) < flat else -0.7 * (abs(y) - flat) / (w - flat)
        return p + n * (keel + h) + YY * y

    def chamfer(self, w):
        """How far down and how far in the two flat sides of a faceted segment go. Steeper than the crease angle, so they stay hard."""
        c = min(1.05, self.thick - 0.15)
        return c, c * 1.2

    def stations(self, s0, s1):
        """s0, s1 and every corner of the line between them, so that what lies on the segment follows its bends."""
        k = len(self.line) - 1
        return [s0] + [i / k for i in range(1, k) if s0 + 0.02 < i / k < s1 - 0.02] + [s1]

    def ridge(self, s, h):
        """A point over the middle of the segment, and on a corner of the line the way that both sides share."""
        p, _, n, _ = self.at(s)
        k = len(self.line) - 1
        if 0 < s < 1 and abs(s * k - round(s * k)) < 1e-6:
            n = (self.at(s - 0.02)[2] + self.at(s + 0.02)[2]).normalized()
        keel = 0.0 if self.facet else 0.25
        return p + n * (keel + h), n

    def build(self, q, ch="Primary", ribs=True):
        rings, stops = [], []
        for i in range(len(self.line)):
            stops.append(i / (len(self.line) - 1))
        for s in stops:
            p, tan, n, w = self.at(s)
            # a corner of the line shares the ways of both sides
            if 0 < s < 1:
                n = (self.at(s - 0.02)[2] + self.at(s + 0.02)[2]).normalized()
            t = self.thick
            sec = [(-w, -t), (-w, -0.7), (-w * 0.62, 0), (0, 0.25), (w * 0.62, 0), (w, -0.7), (w, -t), (w - 0.6, -t - 0.25), (-w + 0.6, -t - 0.25)]
            if self.facet:
                c, dx = self.chamfer(w)
                sec[1:6] = [(-w, -c), (-w + dx, 0), (w - dx, 0), (w, -c)]
            rings.append([p + YY * y + n * h for y, h in sec])
        q.loft(ch, I4, rings)
        if ribs:  # the inside is ribbed too
            for s in (0.25, 0.7):
                p, tan, n, w = self.at(s)
                c = p - n * (self.thick + 0.35)
                across_bar(q, "Hardware", c, tan, n, w - 0.45, 0.45, 0.3)
            a, b = self.at(0.08), self.at(0.92)
            bar(q, "Secondary", a[0] - a[2] * (self.thick + 0.55), b[0] - b[2] * (self.thick + 0.55), 0.9, 0.25)

    def rim(self, q, s0, s1, ch="Accent", h=0.12):
        """A band over the whole width of the segment."""
        rings = []
        for s in (s0, s1):
            p, tan, n, w = self.at(s)
            sec = [(-w - 0.12, -1.0), (-w - 0.12, -0.65), (-w * 0.62, h), (0, 0.25 + h), (w * 0.62, h), (w + 0.12, -0.65), (w + 0.12, -1.0), (w * 0.62, -0.4), (-w * 0.62, -0.4)]
            if self.facet:
                c, dx = self.chamfer(w)
                sec = [(-w - 0.12, -c - 0.3), (-w - 0.12, -c + 0.08), (-w + dx, h), (w - dx, h), (w + 0.12, -c + 0.08), (w + 0.12, -c - 0.3), (w - dx, -0.4), (-w + dx, -0.4)]
            rings.append([p + YY * y + n * hh for y, hh in sec])
        q.loft(ch, I4, rings)

    def cover(self, q, s0, s1, w, ch="Secondary", ribs=3, lift=0.0):
        """A box cover on the ridge, with a bolt in every corner. Its vent bars sit in a dark inset."""

        def strip(ch, stops, sec):
            rings = []
            for s in stops:
                c, n = self.ridge(s, lift)
                rings.append([c + YY * y + n * h for y, h in sec])
            q.loft(ch, I4, rings)

        strip(ch, self.stations(s0, s1), ((-w, -0.5), (-w, 0.18), (-w + 0.25, 0.35), (w - 0.25, 0.35), (w, 0.18), (w, -0.5)))
        if ribs:
            at = [s0 + (s1 - s0) * (i + 1) / (ribs + 1) for i in range(ribs)]
            length = sum((b - a).length for a, b in zip(self.line, self.line[1:]))
            a = w - 0.22
            strip("Hardware", self.stations(at[0] - 0.5 / length, at[-1] + 0.5 / length), ((-a, 0.1), (-a, 0.5), (a, 0.5), (a, 0.1)))
            for s in at:
                _, tan, n, _ = self.at(s)
                c, n = self.ridge(s, 0.53 + lift)
                across_bar(q, "Accent" if self.facet else "Secondary", c, tan, n, w - 0.5, 0.2, 0.17) if ribs == 1 else across_bar(q, "Hardware", c, tan, n, w - 0.45, 0.24, 0.17)
        for s in (s0 + (s1 - s0) * 0.09, s1 - (s1 - s0) * 0.09):
            for y in () if self.facet else (-w - 0.45, w + 0.45):  # a faceted segment has its bolts on its side plates
                bolt(q, self.top(s, y, -0.02), self.at(s)[2], 0.3)

    def panels(self, q, s0, s1, ch="Secondary", bolts=True):
        """A raised plate with its own bolts on each flat side of a faceted segment."""
        for k in (-1, 1):

            def point(s, f, h):
                p, _, n, w = self.at(s)
                c, dx = self.chamfer(w)
                out = (n * dx + YY * k * c).normalized()
                return p + YY * k * (w - dx * f) - n * c * (1 - f) + out * h

            q.loft(ch, I4, [[point(s, f, h) for f, h in ((0.1, -0.12), (0.1, 0.12), (0.2, 0.22), (0.8, 0.22), (0.9, 0.12), (0.9, -0.12))] for s in self.stations(s0, s1)])
            for s in (s0 + (s1 - s0) * 0.16, s1 - (s1 - s0) * 0.16) if bolts else ():
                _, _, n, w = self.at(s)
                c, dx = self.chamfer(w)
                bolt(q, point(s, 0.5, 0.2), n * dx + YY * k * c, 0.3)

    def latch(self, q, s, y):
        """A quick latch on the ridge, along the leg."""
        _, tan, n, _ = self.at(s)
        c = self.top(s, y, 0.15)
        across_bar(q, "Hardware", c, tan, n, 0.45, 0.85, 0.2)
        across_bar(q, "Accent", c + n * 0.3 - tan * 0.25, tan, n, 0.26, 0.55, 0.16)
        cyl(q, "Detail", c + n * 0.3 + tan * 0.5 - YY * 0.55, c + n * 0.3 + tan * 0.5 + YY * 0.55, 0.2, 6)


def across_bar(q, ch, c, tan, n, half_y, half_t, half_n):
    """A box with cut edges that lies across the leg: half_y to the sides, half_t along tan, half_n along n."""
    c, tan, n = Vector(c), Vector(tan).normalized(), Vector(n).normalized()
    d, e = half_t, half_n
    k = min(d, e) * 0.5
    o = [(-d + k, -e), (d - k, -e), (d, -e + k), (d, e - k), (d - k, e), (-d + k, e), (-d, e - k), (-d, -e + k)]
    q.loft(ch, I4, [[c + YY * y + tan * a + n * b for a, b in o] for y in (-half_y, half_y)])


def drum(q, at, half, r, cap="Primary", n=6, face=True):
    """A joint across the leg: a ribbed black drum, a painted ring and a bare steel cap on both sides."""
    prof = [(0, 0.85), (0.04, 1), (0.22, 1), (0.25, 0.8), (0.75, 0.8), (0.78, 1), (0.96, 1), (1, 0.85)]
    spun(q, "Hardware", at - YY * half, at + YY * half, [(a, b * r) for a, b in prof], 14)
    for s in (-1, 1):
        cyl(q, cap, at + YY * s * (half - 0.15), at + YY * s * (half + 0.3), r * 0.9, 14)
        if not face:  # a cheek plate hides the rest
            continue
        cyl(q, "Accent", at + YY * s * (half + 0.2), at + YY * s * (half + 0.45), r * 0.52, 14)
        cyl(q, "Detail", at + YY * s * (half + 0.35), at + YY * s * (half + 0.75), r * 0.34, 8)
        bolt(q, at + YY * s * (half + 0.75), (0, s, 0), r * 0.17, "Hardware")
        for i in range(n):
            t = TAU * i / n + 0.3
            bolt(q, at + Vector((math.cos(t) * r * 0.71, s * (half + 0.3), math.sin(t) * r * 0.71)), (0, s, 0), 0.3)


def ram(q, a, b, r, body="Secondary"):
    """A hydraulic ram: eyes on pins, a painted barrel with two collars, a bright rod with a wiper."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    m = a.lerp(b, 0.58)
    cyl(q, body, a, m, r, 8, 0.05)
    cyl(q, "Hardware", m - u * 0.5, m + u * 0.35, r * 1.35, 8)
    cyl(q, "Accent", a.lerp(b, 0.24), a.lerp(b, 0.3), r * 1.18, 8)
    cyl(q, "Detail", m, b, r * 0.55, 6, 0.02)
    cyl(q, "Hardware", a.lerp(b, 0.79), a.lerp(b, 0.85), r * 0.9, 6)
    for e in (a, b):
        cyl(q, "Hardware", e - YY * r * 1.3, e + YY * r * 1.3, r * 1.05, 6)
        for s in (-1, 1):
            bolt(q, e + YY * s * r * 1.3, (0, s, 0), r * 0.6)


def cable(q, pts, r=0.34, ch="Hardware"):
    pts = [Vector(p) for p in pts]
    path = pipe(q, ch, pts, r, 6, 1)
    for e, n in ((path[0], path[1]), (path[-1], path[-2])):
        d = (n - e).normalized()
        cyl(q, "Detail", e - d * 0.2, e + d * 0.9, r * 1.6, 6)
    steps = [(b - a).length for a, b in zip(path, path[1:])]
    total = sum(steps)
    count = max(1, math.ceil(total / 3.3) - 1)
    for i in range(count):
        left = total * (i + 1) / (count + 1)
        for a, b, d in zip(path, path[1:], steps):
            if left <= d:
                break
            left -= d
        at, u = a.lerp(b, left / d), (b - a).normalized()
        cyl(q, "Accent" if i % 2 == 0 else "Detail", at - u * 0.3, at + u * 0.3, r * 1.6, 6)


def eye_(q, at, up, s=1.0):
    """A lifting eye: a collar and a forged ring."""
    at, up = Vector(at), Vector(up).normalized()
    cyl(q, "Hardware", at - up * 0.3, at + up * 0.35 * s, 0.62 * s, 8)
    u = Vector((1, 0, 0)) - up * up.x
    u.normalize()
    c = at + up * 0.85 * s
    q.loop("Detail", [c + u * math.cos(TAU * i / 10) * 0.55 * s + up * math.sin(TAU * i / 10) * 0.55 * s for i in range(10)], 0.18 * s, 6)


def number(q, at, right, up, text, h, ch="Accent"):
    """A stencil number: bars with the breaks a stencil leaves."""
    at, r, u = Vector(at), Vector(right).normalized(), Vector(up).normalized()
    out = r.cross(u).normalized()
    w, t = h * 0.55, h * 0.17
    g = t * 0.3
    x = -(len(text) * (w + t * 1.5) - t * 1.5) / 2
    for c in text:
        seg = dict(a=(g, h / 2 - t, w - g, h / 2), g=(g, -t / 2, w - g, t / 2), d=(g, -h / 2, w - g, -h / 2 + t), f=(0, g, t, h / 2 - g),
                   b=(w - t, g, w, h / 2 - g), e=(0, -h / 2 + g, t, -g), c=(w - t, -h / 2 + g, w, -g))  # fmt: skip
        for key in SEG[c]:
            x0, y0, x1, y1 = seg[key]
            quad = [(x + x0, y0), (x + x1, y0), (x + x1, y1), (x + x0, y1)]
            q.loft(ch, I4, [[at + r * a + u * b + out * z for a, b in quad] for z in (-0.05, 0.14)])
        x += w + t * 1.5


def flank_number(q, at, s, text, h, along_):
    """A number on a flank that reads the right way round from its side."""
    right = Vector(along_).normalized()
    out = Vector((0, s, 0))
    if right.cross(out).z > 0:  # up = out x right must point up
        right = -right
    number(q, at, right, out.cross(right), text, h)


def mount(q):
    """The round black bearing that joins the body."""
    spun(q, "Hardware", P(-14.6, 0), P(-13.1, 0), [(0, 2.6), (0.12, 3.2), (0.4, 3.2), (0.45, 2.7), (0.62, 2.7), (0.67, 3.2), (0.88, 3.2), (1, 2.6)], 18)
    cyl(q, "Detail", P(-13.25, 0), P(-12.75, 0), 2.85, 16)
    for i in range(8):
        t = TAU * i / 8 + 0.4
        bolt(q, Vector((-12.7, math.cos(t) * 2.45, math.sin(t) * 2.45)), (1, 0, 0), 0.32, "Hardware")
    drum(q, HIP, 3.5, 2.05)
    cyl(q, "Detail", P(-14.75, 0), P(-14.5, 0), 2.1, 14)
    cyl(q, "Primary", P(-14.88, 0), P(-14.68, 0), 1.25, 14)
    across_bar(q, "Hardware", P(-14.9, 0), (0, 0, 1), (1, 0, 0), 1.0, 0.22, 0.1)


def under_thigh(q, t1=11.4):
    """The bone, its clamps, twin rams and two hoses under the thigh."""
    bar(q, "Hardware", on(0.4, 0.1), on(13.0, 0.1), 1.5, 1.15)
    for t in (3.0, 5.6, 8.2, 10.8):
        bar(q, "Detail" if t in (5.6, 10.8) else "Secondary", on(t - 0.3, 0.1), on(t + 0.3, 0.1), 1.85, 1.45)
    for s in (-1, 1):
        ram(q, on(1.7, -2.2, s * 1.25), on(t1, -2.4, s * 1.25), 0.68)
        cable(q, [on(1.2, -0.6, s * 2.4), on(4.0, -1.6, s * 2.9), on(8.0, -1.2, s * 2.8), on(11.4, -0.2, s * 2.2)])
    for t in (1.7, t1):
        bar(q, "Secondary", on(t, -0.6), on(t, -2.4), 2.0, 0.55)


def bone(q, a, b, clamps=(0.25, 0.5, 0.75), w=1.15, d=0.9):
    bar(q, "Hardware", a, b, w, d)
    u = (b - a).normalized()
    for i, t in enumerate(clamps):
        c = a.lerp(b, t)
        bar(q, "Secondary" if i % 2 else "Detail", c - u * 0.45, c + u * 0.45, w + 0.35, d + 0.3)
        for s in (-1, 1):
            bolt(q, c + YY * s * (w + 0.35), (0, s, 0), 0.34, "Hardware")


def shin_works(q, face=True):
    """The knee drum, the bone and the rams and hoses across the inside of the bend."""
    drum(q, KNEE, 3.3, 2.35, "Primary", face=face)
    bone(q, KNEE, P(11.9, -13.0), (0.2, 0.42, 0.64, 0.86))
    a, b = P(-0.5, 3.7), P(7.0, -9.0)
    for s in (-1, 1):
        ram(q, a + YY * s * 1.5, b + YY * s * 1.5, 0.68)
        cable(q, [KNEE + Vector((-0.6, s * 2.4, -1.6)), P(1.4, -0.8, s * 3.0), P(6.4, -8.0, s * 2.9), P(10.4, -11.8, s * 2.0)])
    cyl(q, "Detail", a - YY * 2.2, a + YY * 2.2, 0.5)
    cyl(q, "Detail", b - YY * 2.2, b + YY * 2.2, 0.5)
    bar(q, "Secondary", a, KNEE.lerp(ANKLE, 0.12), 1.1, 0.7)
    bar(q, "Secondary", b, KNEE.lerp(ANKLE, 0.70), 1.1, 0.7)


def ankle_(q):
    drum(q, ANKLE, 2.5, 2.0, "Primary", 5)


def claw_foot(q):
    """One sharp black claw that hooks inward, with a faceted olive shoe and two cheeks."""
    ankle_(q)
    rings = []
    for x, z, w, d in ((12.1, -13.6, 2.0, 1.5), (13.4, -15.8, 2.0, 1.0), (14.05, -17.8, 1.35, 0.85), (13.9, -20.0, 0.12, 0.1)):
        sec = [(-w, -d * 0.4), (-w * 0.6, -d), (w * 0.6, -d), (w, -d * 0.4), (w, d * 0.4), (w * 0.6, d), (-w * 0.6, d), (-w, d * 0.4)]
        rings.append([P(x + a, z, y) for y, a in sec])
    q.loft("Hardware", I4, rings)
    # one collar round the claw, where the shoe ends
    rings = []
    for x, z, w, d in ((13.6, -16.0, 2.1, 1.2), (13.7, -16.35, 2.28, 1.35), (13.9, -17.0, 2.0, 1.15), (13.97, -17.25, 1.72, 0.95)):
        sec = [(-w, -d * 0.4), (-w * 0.6, -d), (w * 0.6, -d), (w, -d * 0.4), (w, d * 0.4), (w * 0.6, d), (-w * 0.6, d), (-w, d * 0.4)]
        rings.append([P(x + a, z, y) for y, a in sec])
    q.loft("Secondary", I4, rings)
    shoe = Shell([(13.4, -12.2), (14.55, -14.9), (14.65, -16.3)], [2.3, 2.5, 2.2], 0.8, (1, 0, 0.3), 0.05, True)
    shoe.build(q, "Primary", False)
    for s in (-1, 1):
        for t in (0.15, 0.5):
            bolt(q, shoe.top(t, s * 0.9, 0.05), shoe.at(t)[2], 0.32)
        cheek(q, "Secondary", [(11.3, -14.0), (13.5, -13.4), (14.1, -15.6), (13.3, -16.4), (12.0, -15.6)], 2.35, s)
        for x, z in ((12.4, -15.5), (13.5, -15.4)):
            bolt(q, (x, s * 2.35, z), (0, s, 0), 0.34)
    cyl(q, "Detail", P(12.5, -16.0, -2.2), P(12.5, -16.0, 2.2), 0.5)
    ram(q, P(10.4, -12.4), P(12.7, -16.2), 0.5)


# This design: three short thigh shells, a hooked guard over the knee, and three plates down the blade.


def thigh(q):
    mount(q)
    under_thigh(q)
    for i, k in enumerate((0.92, 0.98, 1.0)):
        t = 1.4 + i * 3.6
        line = [on(t, 2.0), on(t + 2.2, 2.7 + i * 0.1), on(t + 4.0, 2.55 + i * 0.15)]
        sh = Shell([(p.x, p.z) for p in line], [2.7 * k, 3.4 * k, 3.6 * k], 1.0, RISE, facet=True)
        sh.build(q, "Primary")
        sh.rim(q, 0.86, 0.98, "Accent" if i == 2 else "Secondary")
        if i == 1:
            sh.cover(q, 0.14, 0.74, 1.25, ribs=3)
        else:
            sh.cover(q, 0.3 if i else 0.12, 0.74, 1.1, ribs=2)
        sh.panels(q, 0.14, 0.8, bolts=False)
        for s in (-1, 1):
            w = sh.at(0.55)[3]
            pts = [on(t + 0.8, -0.5), on(t + 3.0, -0.4), on(t + 3.2, 1.7), on(t + 0.7, 1.3)]
            cheek(q, "Secondary", [(p.x, p.z) for p in pts], w - 0.05, s, 1.2)
            p = on(t + 1.9, 0.5)
            bolt(q, (p.x, s * (w - 0.05), p.z), (0, s, 0), 0.34)
    eye_(q, on(3.0, 3.35), RISE, 1.0)


def shin(q):
    shin_works(q, face=False)
    # the hooked guard over the knee, in two plates
    g1 = Shell([(-4.9, 13.4), (-1.9, 14.25), (0.7, 13.0)], [2.3, 3.5, 4.0], 1.3, (0, 0, 1), 0.0, True)
    g2 = Shell([(0.2, 12.9), (3.9, 10.1), (5.7, 3.9)], [4.1, 4.3, 3.3], 1.3, (1, 0, 0.5), facet=True)
    g1.build(q, "Primary")
    g2.build(q, "Primary")
    g1.rim(q, 0.03, 0.2, "Accent")
    g2.rim(q, 0.86, 0.97, "Accent")
    g1.cover(q, 0.56, 0.94, 1.6, ribs=2)
    g2.cover(q, 0.08, 0.42, 1.7, ribs=3)
    g2.cover(q, 0.58, 0.82, 1.7, ribs=2)
    g1.panels(q, 0.24, 0.47, bolts=False)
    g1.panels(q, 0.54, 0.95)
    g2.panels(q, 0.07, 0.45)
    g2.panels(q, 0.55, 0.83)
    for y in (-2.3, 2.3):
        g2.latch(q, 0.06, y)
    eye_(q, g2.ridge(0.5, 0.1)[0], g2.ridge(0.5, 0.1)[1], 0.85)
    for s in (-1, 1):
        # the guard hangs on two cheek plates that stand clear of its shells and cover the knee joint
        cheek(q, "Secondary", [(-3.6, 8.0), (-3.0, 12.6), (1.0, 12.4), (2.0, 9.4), (1.7, 5.2), (0.3, 3.8), (-2.3, 3.8), (-3.6, 5.2)], 4.95, s, 0.55)
        for x, z in ((-2.55, 11.95), (0.65, 11.85), (-3.0, 6.0), (1.15, 5.6)):
            bolt(q, (x, s * 4.95, z), (0, s, 0), 0.32)
        # one round pin over the joint
        for y0, y1, r, ch in ((4.85, 5.2, 1.25, "Hardware"), (5.05, 5.45, 0.65, "Accent")):
            cyl(q, ch, P(KNEE.x, KNEE.z, s * y0), P(KNEE.x, KNEE.z, s * y1), r, 14)
        for x, z in ((-2.0, 11.0), (0.6, 7.6)):  # flanges that hold the guard shells, and their spacers to the cheek
            bar(q, "Hardware", P(x - 0.8, z, s * 3.3), P(x + 0.8, z - 0.4, s * 3.3), 0.3, 0.5)
            cyl(q, "Hardware", P(x, z - 0.2, s * 3.2), P(x, z - 0.2, s * 4.5), 0.5, 8)
        # ribs and a port on the inner face of the cheek
        bar(q, "Primary", P(-2.6, 8.6, s * 4.35), P(-2.4, 12.0, s * 4.35), 0.2, 0.4)
        bar(q, "Primary", P(-0.8, 5.9, s * 4.35), P(1.0, 9.0, s * 4.35), 0.2, 0.45)
        cyl(q, "Detail", P(0.2, 11.0, s * 4.45), P(0.2, 11.0, s * 4.1), 0.8, 8)
        flank_number(q, (-1.0, s * 4.95, 9.7), s, "05", 2.0, (1, 0, -0.1))
    bar(q, "Secondary", KNEE, P(-1.2, 12.3), 1.5, 0.9)
    bar(q, "Secondary", KNEE, P(2.4, 10.0), 1.4, 0.7)
    for x, z in ((-1.1, 10.2), (-1.15, 11.8), (1.0, 8.6)):
        across_bar(q, "Hardware", (x, 0, z), (0, 0, 1), (1, 0, 0), 4.0, 0.35, 0.35)
        for y in (-2.4, 2.4):
            cyl(q, "Detail", (x, y - 0.35, z), (x, y + 0.35, z), 0.62, 8)
    # the blade: three plates, each over the next
    plates = [
        Shell([(5.6, 4.6), (7.9, 1.0), (9.4, -2.0)], [3.2, 3.9, 4.2], 1.5, (1, 0, 0.5), facet=True),
        Shell([(9.0, -1.6), (10.8, -5.0), (12.0, -7.4)], [3.8, 4.2, 4.1], 1.5, (1, 0, 0.5), facet=True),
        Shell([(11.7, -7.0), (13.0, -10.2), (13.4, -12.6)], [3.6, 3.5, 2.4], 1.4, (1, 0, 0.4), 0.1, True),
    ]
    for i, sh in enumerate(plates):
        sh.build(q, "Primary")
        sh.rim(q, 0.85, 0.97, "Accent" if i == 1 else "Secondary")
        if i == 1:
            sh.cover(q, 0.14, 0.76, 2.0, ribs=0)
            sh.cover(q, 0.24, 0.68, 1.2, "Primary", ribs=2, lift=0.25)
        else:
            sh.cover(q, 0.16, 0.74, 1.6 - i * 0.15, ribs=2)
        sh.panels(q, 0.1, 0.46, bolts=i < 2)
        sh.panels(q, 0.54, 0.8 if i < 2 else 0.72, bolts=i < 2)
    # flank plates that tie the blade to the bone: each hangs under its front plate, behind an even gap
    for s in (-1, 1):
        for sh, deep in zip(plates, (2.2, 1.9, 1.5)):
            y = min(sh.at(0.15)[3], sh.at(0.8)[3]) - 0.4
            ends = [(sh.at(t)[0], sh.at(t)[2]) for t in (0.14, 0.82)]
            top = [p - n * (sh.thick + 0.12) for p, n in ends]
            low = [p - n * (sh.thick + deep) for p, n in ends]
            pts = [(p.x, p.z) for p in (top[0], top[1], low[1], low[0])]
            cheek(q, "Secondary", pts, y, s, 1.4)
            c = Vector((sum(x for x, _ in pts) / 4, sum(z for _, z in pts) / 4))
            d = (top[1] - top[0]).normalized()
            m = P(c.x, c.y, s * (y + 0.05))
            bar(q, "Hardware", m - d * 1.0, m + d * 1.0, 0.12, 0.3)


def foot(q):
    claw_foot(q)


def make(name, pieces):
    b = Remake(name, (30, 12, 40), PAINTS, {f"{m}.{p}": [("keep" + p.lower(), (m,))] for p in ("Thigh", "Shin", "Foot") for m in PAINTS})
    look(b, **LOOK)
    for piece, fn in zip(("thigh", "shin", "foot"), pieces):
        fn(b.node("keep" + piece, soft=0))
    return b


def build():
    return make("MilitarySpiderLeg", (thigh, shin, foot))
