"""Gun Emplacement: an army four-legged mech leg armored like a gun position, with three roofed thigh plates and three flared olive skirts down to a forked point.

References: scorpion, photo by Paisley Scotland (CC BY), and the walkers of Generation Zero
(https://store.steampowered.com/app/704270), both on the reference sheet, with the leg shapes Justin approved.
y is forward, z is up, x is sideways. Joints: hip (-20,0,0), knee (-2.1,0,7.9), ankle (13.1,0,-13.2), tip (14.9,0,-21.5).

The other two Military four-legged legs use the small pieces of this one."""

from kit.kit import inset
from kit.tier_military import *  # noqa: F403

GRADE = "Military"
PLAIN = 9000
CH = ("Primary", "Secondary", "Accent", "Hardware", "Detail")
MESHES = {f"{c}.{p}": [("keep" + p.lower(), (c,))] for p in ("Thigh", "Shin", "Foot") for c in CH}

I4 = Matrix.Identity(4)
YY = Vector((0, 1, 0))
HIP, KNEE, ANKLE, TIP = V(-17.19, 0, 0), V(-2.14, 0, 7.88), V(13.1, 0, -13.2), V(14.9, 0, -21.4)


class Axis:
    """A straight run in the leg's side view: t along it, h out of it (to the outer face), y across."""

    def __init__(self, a, b):
        self.a = Vector(a)
        d = Vector(b) - self.a
        self.len = d.length
        self.u = d.normalized()
        self.n = Vector((-self.u.z, 0, self.u.x))

    def __call__(self, t, h=0.0, y=0.0):
        return self.a + self.u * t + self.n * h + YY * y

    def frame(self, t, h=0.0, y=0.0):
        """A face that looks out, its v toward the start of the run."""
        return FR(self(t, h, y), self.n, -self.u)

    def flank(self, t, h, y):
        """A face that looks sideways, out of the flank at y."""
        return FR(self(t, h, y), (0, 1 if y > 0 else -1, 0), -self.u)


THIGH = Axis(HIP, KNEE)
B = Axis((-5.4, 0, 16.6), (12.6, 0, -10.5))  # the blade: from high over the knee to the cuff


def _turned(pts):
    e = [Vector(p) for p in pts]
    if sum(e[i - 1].x * e[i].y - e[i].x * e[i - 1].y for i in range(len(e))) < 0:
        e.reverse()
    return e


def flat(q, ch, A, pts, h0, h1, c=0.18):
    """A plate that faces out: a (t, y) outline, from h0 to h1, chamfered on the h1 face."""
    e = _turned(pts)
    top = inset([tuple(p) for p in e], c)
    d = 1 if h1 > h0 else -1
    q.loft(ch, I4, [[A(p.x, h0, p.y) for p in e], [A(p.x, h1 - d * c, p.y) for p in e], [A(p.x, h1, p.y) for p in top]])


def side(q, ch, A, pts, y0, y1, c=0.18):
    """A plate on a flank: a (t, h) outline, from y0 to y1, chamfered on the y1 face."""
    e = _turned(pts)
    top = inset([tuple(p) for p in e], c)
    d = 1 if y1 > y0 else -1
    q.loft(ch, I4, [[A(p.x, p.y, y0) for p in e], [A(p.x, p.y, y1 - d * c) for p in e], [A(p.x, p.y, y1) for p in top]])


def oct_(t0, t1, w0, w1=None, c=0.6):
    """A (t, y) outline with cut corners, w0 wide at t0 and w1 at t1."""
    w1 = w0 if w1 is None else w1
    return [(t0, -w0 + c), (t0 + c, -w0), (t1 - c, -w1), (t1, -w1 + c), (t1, w1 - c), (t1 - c, w1), (t0 + c, w0), (t0, w0 - c)]


def beam(q, ch, a, b, w, d, w1=None, d1=None):
    """A square bar with cut edges from a to b: w across the leg, d in the side view."""
    a, b = Vector(a), Vector(b)
    u = (b - a).normalized()
    f = Vector((1, 0, 0)).cross(u) if abs(u.x) < 0.3 else YY.cross(u)
    f.normalize()
    g = u.cross(f).normalized()
    rings = []
    for p, ww, dd in ((a, w, d), (b, w1 or w, d1 or d)):
        c = min(ww, dd) * 0.25
        o = [(-ww + c, -dd), (ww - c, -dd), (ww, -dd + c), (ww, dd - c), (ww - c, dd), (-ww + c, dd), (-ww, dd - c), (-ww, -dd + c)]
        rings.append([p + g * x + f * y for x, y in o])
    q.loft(ch, I4, rings)


def cyl(q, ch, a, b, r, sides=8, e=0.12):
    if r <= 0.85:
        spun(q, ch, Vector(a), Vector(b), [(0, r), (1, r * 0.9)], min(sides, 6))
    else:
        spun(q, ch, Vector(a), Vector(b), [(0, r * 0.82), (e, r), (1 - e, r), (1, r * 0.82)], sides)


def bolt(q, at, n, r=0.3, ch="Detail"):
    """A flush bolt."""
    at, n = Vector(at), Vector(n).normalized()
    spun(q, ch, at - n * 0.08, at + n * r * 0.8, [(0, r * 1.15), (1, r * 0.85)], 4)


def bolts(q, A, pts, h, r=0.3):
    for t, y in pts:
        bolt(q, A(t, h, y), A.n if h >= 0 else -A.n, r)


def line(a, b, n):
    return [(a[0] + (b[0] - a[0]) * i / (n - 1), a[1] + (b[1] - a[1]) * i / (n - 1)) for i in range(n)]


BARS = dict(a=(0.1, 1.22, 0.74, 1.45), g=(0.1, 0.61, 0.74, 0.84), d=(0.1, 0.0, 0.74, 0.23), f=(0.0, 0.76, 0.23, 1.36),
            b=(0.61, 0.76, 0.84, 1.36), e=(0.0, 0.09, 0.23, 0.69), c=(0.61, 0.09, 0.84, 0.69))
SEGS = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc"}


def number(q, f, text, h=1.8, z=0.0):
    """A bone white stencil of plain boxes, centred on f."""
    k = h / 1.45
    x = -(len(text) * 1.12 - 0.28) * k / 2
    with q.readable(f):
        for c in text:
            for s in SEGS[c]:
                x0, y0, x1, y1 = BARS[s]
                pts = box(x + x0 * k, (y0 - 0.72) * k, x + x1 * k, (y1 - 0.72) * k)
                q.loft("Accent", f, [[(u, v, w) for u, v in pts] for w in (z - 0.08, z + 0.16)])
            x += 1.12 * k


def chevron(q, f, h=1.2, z=0.0):
    """Two bone arrow marks that point up the face."""
    for y in (-h * 0.55, h * 0.35):
        pts = [(-h, y - h * 0.3), (0, y + h * 0.25), (h, y - h * 0.3), (h, y + h * 0.05), (0, y + h * 0.6), (-h, y + h * 0.05)]
        q.loft("Accent", f, [[(u, v, w) for u, v in pts] for w in (z - 0.08, z + 0.16)])


def latch(q, f, s=1.0):
    """A quick latch: base, lever and keeper pin, v from base to keeper."""
    q.loft("Hardware", f, [[(x, y, z) for x, y in box(-0.6 * s, -1.05 * s, 0.6 * s, 1.05 * s)] for z in (0, 0.3 * s)])
    q.slab("Detail", f @ Matrix.Translation((0, -0.3 * s, 0.22 * s)), box(-0.32 * s, -0.6 * s, 0.32 * s, 0.7 * s, 0.14 * s), 0.38 * s, 0.1)
    spun(q, "Accent", f @ V(-0.66 * s, 0.62 * s, 0.45 * s), f @ V(0.66 * s, 0.62 * s, 0.45 * s), [(0, 0.22 * s), (1, 0.22 * s)], 5)


def eye(q, at, up, s=1.0, turn=(0, 1, 0)):
    """A lifting eye: collar and forged ring."""
    at, up = Vector(at), Vector(up).normalized()
    u = Vector(turn)
    u = (u - up * u.dot(up)).normalized()
    spun(q, "Hardware", at - up * 0.15, at + up * 0.45 * s, [(0, 0.62 * s), (1, 0.48 * s)], 8)
    c = at + up * 0.95 * s
    q.loop("Detail", [c + u * math.cos(TAU * i / 8) * 0.6 * s + up * math.sin(TAU * i / 8) * 0.6 * s for i in range(8)], 0.2 * s, 4)


def cover(q, f, w, h, ch="Secondary", ribs=3):
    """A ribbed box cover with a bolt in every corner."""
    q.slab(ch, f, box(-w / 2, -h / 2, w / 2, h / 2, min(w, h) * 0.14), 0.42, 0.14)
    for i in range(ribs):
        y = (h - 1.3) * (i / max(1, ribs - 1) - 0.5) if ribs > 1 else 0
        q.slab("Hardware", f @ Matrix.Translation((0, y, 0.34)), box(-w / 2 + 0.8, -0.24, w / 2 - 0.8, 0.24, 0.1), 0.3, 0.08)
    n = f.to_3x3() @ V(0, 0, 1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bolt(q, f @ V(sx * (w / 2 - 0.42), sy * (h / 2 - 0.42), 0.4), n, 0.24)


def slit(q, f, w, h=1.3):
    """A vision slit of a gun position: a thick dark frame, the black gap and a bone brow."""
    q.slab("Hardware", f, box(-w / 2, -h / 2, w / 2, h / 2, 0.35), 0.45, 0.14)
    for x in (-w / 4, w / 4):
        q.slab("Detail", f @ Matrix.Translation((x, 0, 0.36)), box(-w * 0.19, -h * 0.17, w * 0.19, h * 0.17, 0.08), 0.26, 0.08)
    q.slab("Accent", f @ Matrix.Translation((0, h / 2 + 0.22, 0)), box(-w / 2 - 0.1, -0.3, w / 2 + 0.1, 0.3, 0.1), 0.7, 0.14)


def drum(q, at, half, r):
    """A joint: a dark drum with bands, and on each side an olive cap, a bone ring, a hub and a ring of bolts."""
    at = Vector(at)
    spun(q, "Hardware", at - YY * half, at + YY * half,
         [(0, r * 0.82), (0.06, r), (0.24, r), (0.28, r * 0.84), (0.72, r * 0.84), (0.76, r), (0.94, r), (1, r * 0.82)], 14)
    for y in (-0.22, 0.22):
        spun(q, "Detail", at + YY * (y * half - 0.25), at + YY * (y * half + 0.25), [(0, r * 0.93), (1, r * 0.93)], 14)
    for s in (-1, 1):
        e = at + YY * s * half
        spun(q, "Primary", e - YY * s * 0.1, e + YY * s * 0.45, [(0, r * 0.88), (1, r * 0.74)], 12)
        spun(q, "Accent", e + YY * s * 0.4, e + YY * s * 0.62, [(0, r * 0.5), (1, r * 0.46)], 12)
        spun(q, "Secondary", e + YY * s * 0.55, e + YY * s * 0.9, [(0, r * 0.36), (1, r * 0.24)], 8)
        for i in range(4):
            t = TAU * i / 4 + 0.6
            bolt(q, e + V(math.cos(t) * r * 0.62, s * 0.45, math.sin(t) * r * 0.62), (0, s, 0), 0.28)


def ram(q, a, b, r):
    """A hydraulic ram: eyes on both ends, an olive cylinder with a gland, a bright rod."""
    a, b = Vector(a), Vector(b)
    d = b - a
    u = d.normalized()
    m = a + d * 0.6
    spun(q, "Secondary", a, m, [(0, r * 0.8), (0.07, r * 1.15), (0.9, r * 1.15), (1, r)], 8)
    for t in (0.22, 0.46):
        cyl(q, "Accent" if t > 0.3 else "Hardware", a + d * t - u * 0.35, a + d * t + u * 0.35, r * 1.4)
    cyl(q, "Hardware", m - u * 0.5, m + u * 0.4, r * 1.5)
    spun(q, "Detail", m, b, [(0, r * 0.7), (1, r * 0.7)], 6)
    for e in (a, b):
        cyl(q, "Hardware", e - YY * r * 1.4, e + YY * r * 1.4, r * 1.05, 8)
    cyl(q, "Hardware", a + d * 0.82 - u * 0.45, a + d * 0.82 + u * 0.45, r * 1.1, 8)


def hose(q, pts, r=0.34, clamps=(0.5,)):
    P = pipe(q, "Hardware", [Vector(p) for p in pts], r, 5, 2)
    for e, n in ((P[0], P[1]), (P[-1], P[-2])):
        d = (n - e).normalized()
        cyl(q, "Detail", e - d * 0.1, e + d * r * 2.4, r * 1.7, 8)
    for t in clamps:
        i = min(int(t * (len(P) - 1)), len(P) - 2)
        d = (P[i + 1] - P[i]).normalized()
        p = P[i].lerp(P[i + 1], 0.5)
        cyl(q, "Detail", p - d * 0.35, p + d * 0.35, r * 1.6, 8)


def bearing(q):
    """The round black bearing at the mech side, and the hip drum behind it."""
    x = -19.6
    spun(q, "Hardware", (x - 0.4, 0, 0), (x + 2.0, 0, 0), [(0, 2.9), (0.2, 3.5), (0.75, 3.5), (1, 3.0)], 16)
    spun(q, "Detail", (x - 0.55, 0, 0), (x - 0.35, 0, 0), [(0, 1.6), (1, 1.75)], 14)
    spun(q, "Accent", (x - 0.75, 0, 0), (x - 0.5, 0, 0), [(0, 0.8), (1, 0.95)], 14)
    spun(q, "Secondary", (x + 0.9, 0, 0), (x + 1.7, 0, 0), [(0, 3.75), (1, 3.75)], 16)
    drum(q, HIP, 3.4, 2.75)
    for i in range(5):
        t = TAU * i / 5 + 0.2
        d = Vector((0, math.cos(t), math.sin(t)))
        bolt(q, V(x + 1.3, 0, 0) + d * 3.75, d, 0.34)
        bolt(q, V(x - 0.4, 0, 0) + d * 2.3, (-1, 0, 0), 0.34)


def bone(q, w=1.3, d=1.2):
    """Hip bearing and the black core of the thigh, with collars."""
    bearing(q)
    A = THIGH
    beam(q, "Hardware", A(1.5), A(A.len - 1.5), w, d)
    for t in (3.6, 7.4, 11.2):
        beam(q, "Detail", A(t - 0.35), A(t + 0.35), w + 0.35, d + 0.3)


def under_rams(q):
    """Two rams under the thigh, from a bracket at the hip to the knee, with their hoses."""
    A = THIGH
    side(q, "Secondary", A, [(2.4, 0), (5.4, 0), (4.8, -3.5), (3.0, -3.5)], -2.1, 2.1, 0.3)
    for s in (-1, 1):
        ram(q, A(3.9, -2.9, s * 1.35), A(15.2, -2.7, s * 1.35), 0.64)
        hose(q, [A(3.0, -0.6, s * 2.3), A(6.5, -3.8, s * 3.1), A(11.5, -3.5, s * 3.1), A(14.9, -1.2, s * 2.3)], 0.32)
        bolt(q, A(3.9, -1.3, s * 2.1), (0, s, 0), 0.4)
    cyl(q, "Detail", A(3.9, -2.9, -2.5), A(3.9, -2.9, 2.5), 0.55, 8)
    side(q, "Hardware", A, [(13.8, 0), (16.2, 0), (15.8, -3.0), (14.5, -3.0)], -0.6, 0.6, 0.2)


def keel(q, A, t0, t1, h0, h1, w=1.6, fins=4):
    """The works on the inside of the bend: a gearbox with cooler fins and bolted covers."""
    side(q, "Hardware", A, [(t0, h1), (t0 + 1.4, h0), (t1 - 2.2, h0), (t1, h1)], -w, w, 0.35)
    for s in (-1, 1):
        for i in range(fins):
            t = t0 + 1.8 + i * 1.3
            side(q, "Detail", A, [(t, h0 + 0.4), (t + 0.55, h0 + 0.4), (t + 1.05, h1 - 0.3), (t + 0.5, h1 - 0.3)], s * (w - 0.1), s * (w + 0.55), 0.12)
        t = t0 + 1.8 + fins * 1.3 + 0.8
        side(q, "Secondary", A, [(t, h0 + 0.3), (t + 4.4, h0 + 0.3), (t + 5.2, h1 - 0.3), (t + 0.8, h1 - 0.3)], s * (w - 0.1), s * (w + 0.5), 0.22)
        side(q, "Primary", A, [(t + 1.3, h0 + 0.9), (t + 3.6, h0 + 0.9), (t + 3.9, h1 - 0.9), (t + 1.6, h1 - 0.9)], s * (w + 0.45), s * (w + 0.8), 0.1)
        for tt, hh in ((t + 0.8, h0 + 0.9), (t + 4.3, h1 - 0.9)):
            bolt(q, A(tt, hh, s * (w + 0.5)), (0, s, 0), 0.32)


def collar(q, at=None, r=3.0):
    """The octagon cuff over the ankle with a bone band."""
    at = V(11.6, 0, -8.8) if at is None else Vector(at)
    u = (ANKLE - at).normalized()
    spun(q, "Secondary", at, at + u * 2.6, [(0, r * 0.86), (0.15, r), (0.85, r), (1, r * 0.86)], 8)
    spun(q, "Accent", at + u * 0.9, at + u * 1.5, [(0, r * 1.07), (1, r * 1.07)], 8)
    f = V(1, 0, 0).cross(u).cross(u).normalized()
    g = u.cross(f).normalized()
    beam(q, "Hardware", at + u * 2.2, at.lerp(ANKLE, 0.92), r * 0.55, r * 0.5)
    for i in range(6):
        t = TAU * (i + 0.5) / 6
        d = f * math.cos(t) + g * math.sin(t)
        bolt(q, at + u * 0.45 + d * r * 0.93, d, 0.3)


def ankle(q, half=2.4, r=1.75):
    drum(q, ANKLE, half, r)


def make(name, thigh, shin, foot):
    b = Remake(name, (40, 18, 43), COL, MESHES)
    look(b, **LOOK)
    for piece, build_ in (("thigh", thigh), ("shin", shin), ("foot", foot)):
        build_(b.node("keep" + piece, soft=0))
    return b


# ---------------------------------------------------------------- Gun Emplacement


def shell_(q, A, rows, ch="Primary"):
    """A thick armor hood through rows of (t, half width, back, front): flat front with cut shoulders."""
    rings = []
    for t, w, hb, hf in rows:
        c = min(1.3, w * 0.35)
        d = min(1.1, (hf - hb) * 0.35)
        o = [(-w + 0.5, hb), (w - 0.5, hb), (w, hb + 0.5), (w, hf - d), (w - c, hf), (-w + c, hf), (-w, hf - d), (-w, hb + 0.5)]
        rings.append([A(t, h, y) for y, h in o])
    q.loft(ch, I4, rings)


def thigh(q):
    A = THIGH
    bone(q)
    under_rams(q)
    # three roof plates that lie over each other toward the knee, on clamps around the bone
    for i, (t0, t1, w, hf, ch) in enumerate(((2.3, 6.7, 3.3, 3.3, "Primary"), (6.2, 10.6, 3.9, 4.0, "Secondary"), (10.1, 14.6, 4.3, 4.6, "Primary"))):
        shell_(q, A, ((t0, w - 0.5, 1.1, hf - 1.0), (t0 + 0.5, w - 0.15, 0.7, hf - 0.55), (t1 - 0.45, w, 0.5, hf), (t1, w - 0.35, 0.8, hf - 0.4)), ch)
        F = Axis(A(t0 + 0.5, hf - 0.55), A(t1 - 0.45, hf))
        n = F.len
        other = "Secondary" if ch == "Primary" else "Primary"
        flat(q, other, F, oct_(0.35, n - 0.3, w - 1.45, w - 1.45, 0.5), -0.15, 0.42)
        if i == 0:
            cover(q, F.frame(n / 2, 0.4), 2.9, 2.7, "Hardware", 3)
        elif i == 1:
            number(q, FR(F(n / 2, 0.42), F.n, F.u), "05", 2.3, 0.02)  # reads right from behind
        else:
            slit(q, F.frame(n / 2 + 0.2, 0.4), 3.8, 1.3)
        for s in (-1, 1):
            for t in (0.7, n / 2, n - 0.7):  # on the cut shoulder of the roof
                bolt(q, F(t, -0.36, s * (w - 0.9)), F.n * 1.3 + YY * s * 1.1, 0.3)
            # flank armor: a skirt plate with a bone strip and a latch
            side(q, other, A, [(t0 + 0.4, hf - 1.6), (t1 - 0.3, hf - 1.4), (t1 - 1.0, -0.7), (t0 + 1.2, -0.7)], s * (w - 0.3), s * (w + 0.45), 0.2)
            latch(q, A.flank((t0 + t1) / 2, 0.55, s * (w + 0.45)), 0.75)
            cyl(q, "Detail", A((t0 + t1) / 2, 0.2, s * 1.1), A((t0 + t1) / 2, 0.2, s * (w - 0.1)), 0.5, 8)
    for s in (-1, 1):
        eye(q, A(12.4, 4.4, s * 3.2), A.n, 0.8, A.u)


# (t0, t1, half width top and bottom, back, front top and bottom)
SKIRTS = ((11.1, 21.3, 3.5, 4.9, 0.3, 3.4, 5.6), (22.1, 31.2, 3.7, 5.1, -0.7, 2.3, 4.6))


H = Axis((-7.2, 0, 15.6), (4.4, 0, 10.45))  # the top shell: a wide hood that lies across the knee


def hood(q):
    n = H.len
    shell_(q, H, ((0, 2.7, -0.9, 0.9), (0.9, 3.5, -1.6, 1.6), (n - 0.8, 4.7, -1.6, 1.6), (n, 4.35, -1.3, 1.25)))
    F = Axis(H(0.9, 1.6), H(n - 0.8, 1.6))
    m = F.len
    flat(q, "Secondary", F, oct_(0.3, m - 1.7, 2.1, 2.9, 0.6), -0.15, 0.45)
    slit(q, F.frame(2.6, 0.45), 3.8, 1.4)
    chevron(q, F.frame(m - 4.1, 0.45), 1.1)
    for s in (-1, 1):
        bolts(q, F, [(t, s * (1.95 + 0.07 * t)) for t in (m - 2.4,)], 0.45, 0.3)
    # the thick lip, and its edge that hangs over the next shell
    flat(q, "Secondary", F, oct_(m - 1.4, m + 0.9, 3.7, 3.9, 0.4), -0.25, 0.55)
    bolts(q, F, [(m - 0.5, y) for y in (-2.7, -0.9, 0.9, 2.7)], 0.55, 0.3)
    side(q, "Secondary", H, [(n - 0.5, 1.7), (n + 0.55, 1.35), (n + 0.75, -1.6), (n - 0.25, -1.6)], -3.9, 3.9, 0.25)
    for y in (-2.6, 2.6):
        bolt(q, H(n + 0.7, -0.6, y), H.u, 0.34)

    def wide(t):
        return 3.5 + 1.2 * min(max((t - 0.9) / (n - 1.7), 0), 1)

    for s in (-1, 1):
        pts = [(1.2, -1.3), (n - 2.6, -1.3), (n - 2.1, 0.75), (1.7, 0.75)]
        q.loft("Secondary", I4, [[H(t, h, s * (wide(t) + o)) for t, h in pts] for o in (-0.2, 0.45)])
        q.loft("Detail", I4, [[H(t, h, s * (wide(t) + o)) for t, h in ((n - 1.75, -1.25), (n - 1.05, -1.25), (n - 1.05, 0.55), (n - 1.75, 0.55))] for o in (-0.15, 0.35)])
        latch(q, H.flank(3.3, -0.3, s * (wide(3.3) + 0.45)), 0.8)
        for j in range(3):
            t = 5.8 + j * 1.25
            q.loft("Hardware", I4, [[H(a, h, s * (wide(a) + o)) for a, h in ((t, -1.05), (t + 0.6, -1.05), (t + 0.9, 0.5), (t + 0.3, 0.5))] for o in (0.3, 0.75)])
    # the back of the hood: a ribbed hatch behind the knee and one in front of it, and a row of bolts on each edge
    for t, w, h in ((2.6, 4.6, 3.0), (9.6, 5.8, 3.0)):
        cover(q, FR(H(t, -1.55), -H.n, H.u), w, h, "Secondary", 2)
    for s in (-1, 1):
        bolts(q, H, [(t, s * (2.6 + 0.13 * t)) for t in (6.4, 11.0)], -1.6, 0.34)
    # both ends of the hood: a framed vent toward the mech, a small one in the overhang
    for t, out, w, h in ((0.0, -1, 4.6, 2.4), (n + 0.75, 1, 3.6, 2.2)):
        f = FR(H(t + 0.1 * out, 0), H.u * out, H.n)
        q.slab("Hardware", f @ Matrix.Translation((0, 0, -0.55)), box(-w / 2 - 0.3, -h / 2 - 0.2, w / 2 + 0.3, h / 2 + 0.2, 0.45), 0.6, 0.12)
        cover(q, f, w, h, "Secondary", 2)
    # the black yoke that carries the hood on the knee and on the blade
    side(q, "Hardware", H, [(3.9, -1.4), (7.9, -1.4), (7.0, -3.0), (4.8, -3.0)], -2.2, 2.2, 0.3)
    for s in (-1, 1):
        beam(q, "Hardware", B(9.0, 0.6, s * 1.2), H(10.2, -1.4, s * 1.2), 0.5, 0.7)


def shin(q):
    drum(q, KNEE, 4.1, 2.9)
    beam(q, "Hardware", B(7.5, 0.2), B(31.0, -0.9), 1.6, 1.2)
    # dark machinery in the gaps between the skirts
    for t, h, w in ((10.7, 1.6, 3.0), (21.7, 1.0, 3.6)):
        beam(q, "Hardware", B(t - 0.8, h), B(t + 0.8, h), w, 1.2)
        for s in (-1, 1):
            cyl(q, "Detail", B(t, h + 0.6, s * (w - 0.4)), B(t, h + 0.6, s * (w + 0.55)), 0.75, 6)
            bolt(q, B(t, h + 0.6, s * (w + 0.55)), (0, s, 0), 0.34)
        for y in (-1.4, 1.4):
            cyl(q, "Detail", B(t - 0.9, h + 1.5, y), B(t + 0.9, h + 1.5, y), 0.5, 6)
    hood(q)
    for i, (t0, t1, w0, w1, hb, f0, f1) in enumerate(SKIRTS, 1):
        shell_(q, B, ((t0, w0 - 0.55, hb + 0.4, f0 - 0.9), (t0 + 0.7, w0, hb, f0), (t1 - 0.5, w1, hb, f1), (t1, w1 - 0.35, hb + 0.25, f1 - 0.35)))
        # the thick lip on the lower edge
        k = (t1 - t0 - 0.5) / (t1 - t0 - 1.2)
        F = Axis(B(t0 + 0.7, f0), B(t1 - 0.5, f1))
        n = F.len
        flat(q, "Secondary", F, oct_(n - 1.6, n + 0.15, w1 - 0.85 * k, w1 - 0.85 * k, 0.4), -0.25, 0.55)
        bolts(q, F, [(n - 0.75, y) for y in (-w1 + 1.6, -0.8, 0.8, w1 - 1.6)], 0.55, 0.3)
        for s in (-1, 1):
            bolts(q, F, [(t, s * (w0 + (w1 - w0) * t / n - 1.55)) for t in (0.8, n * 0.55)], 0.02, 0.3)

        def wide(t):
            return w0 + (w1 - w0) * min(max((t - t0 - 0.7) / (t1 - t0 - 1.2), 0), 1)

        # flank armor with a gap to the lip, a ribbed cover and latches
        for s in (-1, 1):
            pts = [(t0 + 1.0, hb + 0.35), (t1 - 2.0, hb + 0.35), (t1 - 1.6, f1 - 1.45), (t0 + 1.3, f0 - 1.2)]
            q.loft("Accent" if i == 2 else "Secondary", I4, [[B(t, h, s * (wide(t) + o)) for t, h in pts] for o in (-0.15, 0.45)])
            q.loft("Detail", I4, [[B(t, h, s * (wide(t) + o)) for t, h in ((t1 - 1.45, hb + 0.3), (t1 - 0.75, hb + 0.3), (t1 - 0.75, f1 - 1.4), (t1 - 1.45, f1 - 1.45))] for o in (-0.1, 0.35)])
            tm = (t0 + t1) / 2
            mid = (hb + (f0 + f1) / 2 - 1.0) / 2 + 0.1
            latch(q, B.flank(t0 + 2.5, mid, s * (wide(t0 + 2.5) + 0.45)), 0.85)
            for j in range(3):
                t = tm - 0.4 + j * 1.25
                q.loft("Hardware", I4, [[B(a, h, s * (wide(a) + o)) for a, h in ((t, mid - 1.0), (t + 0.6, mid - 1.0), (t + 0.9, mid + 1.0), (t + 0.3, mid + 1.0))] for o in (0.3, 0.75)])
            for t in (t1 - 2.5,):
                bolt(q, B(t, hb + 0.9, s * (wide(t) + 0.45)), (0, s, 0), 0.3)
        # what each skirt carries on its face
        if i == 1:
            flat(q, "Secondary", F, oct_(0.9, n - 2.3, 2.9, 3.5, 0.8), -0.15, 0.45)
            number(q, F.frame(2.8, 0.45), "05", 2.6, 0.02)
            cover(q, F.frame(n - 3.1, 0.45), 4.6, 2.0, "Hardware", 2)
        else:
            flat(q, "Secondary", F, oct_(0.9, n - 2.3, 2.8, 3.4, 0.8), -0.15, 0.45)
            for y in (-1.5, 1.5):
                latch(q, F.frame(2.6, 0.45, y), 1.0)
            flat(q, "Accent", F, oct_(n - 3.8, n - 2.9, 2.4, 2.4, 0.2), 0.35, 0.65, 0.08)
        # the back of the hood: a ribbed cover on each side of the frame
        for s in (-1, 1):
            a = t0 + 1.2
            flat(q, "Secondary", B, [(a, s * 0.4), (t1 - 1.2, s * 0.4), (t1 - 1.2, s * (w0 - 0.2)), (a, s * (w0 - 0.6))], hb + 0.45, hb - 0.55)
            for t in (t0 + 2.2, t1 - 2.2):
                bolt(q, B(t, hb - 0.6, s * (w0 - 1.3)), -B.n, 0.34)
    # the end under each lip: a ribbed hatch above the machinery, slats around the cuff
    cover(q, FR(B(SKIRTS[0][1] - 0.04, 3.6), B.u, B.n), 6.4, 2.3, "Secondary", 2)
    t = SKIRTS[1][1] - 0.04
    for y, h, w, v in ((0, 3.65, 5.4, 0.75), (-3.85, 1.6, 1.1, 2.4), (3.85, 1.6, 1.1, 2.4)):
        f = FR(B(t, h, y), B.u, B.n)
        q.slab("Hardware", f, box(-w / 2, -v / 2, w / 2, v / 2, 0.25), 0.4, 0.1)
        for e in (-1, 1):
            bolt(q, f @ V(e * (w / 2 - 0.4) if w > v else 0, 0 if w > v else e * (v / 2 - 0.45), 0.38), B.u, 0.26)
    for s in (-1, 1):
        eye(q, B(13.2, 3.5, s * 3.2), B.n, 0.85, B.u)
    keel(q, B, 12.0, 30.2, -4.0, -1.0, 1.4, 3)
    for s in (-1, 1):
        ram(q, B(10.0, -4.4, s * 2.6), B(27.6, -3.3, s * 2.6), 0.68)
        cyl(q, "Hardware", B(27.6, -3.3, s * 1.2), B(27.6, -3.3, s * 3.3), 0.75, 6)
        hose(q, [B(5.0, 0.2, s * 2.2), B(12.0, -2.4, s * 3.9), B(19.0, -2.2, s * 3.9), B(24.0, -0.8, s * 2.6)], 0.36)
    cyl(q, "Detail", B(10.0, -4.4, -3.3), B(10.0, -4.4, 3.3), 0.6, 6)
    side(q, "Hardware", B, [(9.0, -1.0), (12.6, -1.0), (10.8, -4.6), (9.4, -4.6)], -0.8, 0.8, 0.2)
    collar(q)


def foot(q):
    """Two heavy prongs side by side, each with an olive blade on it, down to the point."""
    A = Axis(ANKLE, TIP)
    n = A.len
    ankle(q, 2.3, 1.8)
    side(q, "Hardware", A, [(0.2, -1.5), (3.0, -1.6), (3.0, 0.95), (0.2, 0.95)], -1.7, 1.7, 0.3)
    cyl(q, "Detail", A(2.3, -0.2, -3.1), A(2.3, -0.2, 3.1), 0.75, 10)
    for s in (-1, 1):
        y = s * 1.75
        rows = ((1.2, -1.5, 1.05, 0.62), (3.2, -1.5, 1.05, 0.68), (6.0, -1.1, 0.55, 0.42), (n - 0.35, -0.2, 0.1, 0.08))
        q.loft("Hardware", I4, [[A(t, h, y + dy) for h, dy in ((a, -w), (b, -w), (b, w), (a, w))] for t, a, b, w in rows])
        blade = ((0.3, 1.0, 2.0, 0.8), (3.2, 1.0, 2.9, 1.05), (6.0, 0.5, 1.6, 0.6), (n, 0.0, 0.3, 0.12))
        q.loft("Primary", I4, [[A(t, h, y + dy) for h, dy in ((a, -w), (b, -w * 0.5), (b, w * 0.5), (a, w))] for t, a, b, w in blade])
        F = Axis(A(0.3, 2.0, y), A(3.2, 2.9, y))
        flat(q, "Secondary", F, oct_(0.4, F.len - 0.2, 0.55, 0.65, 0.2), -0.15, 0.35, 0.1)
        for t in (1.0, F.len - 0.8):
            bolt(q, F(t, 0.35), F.n, 0.3)
        side(q, "Secondary", A, [(1.0, -0.9), (3.6, -0.9), (5.0, 0.6), (1.0, 0.8)], y + s * 0.55, y + s * 1.15, 0.18)
        bolt(q, A(2.0, -0.1, y + s * 1.15), (0, s, 0), 0.4, "Accent")
        side(q, "Accent", A, [(5.2, -1.4), (6.1, -1.2), (6.1, 0.4), (5.2, 0.55)], y - 0.64, y + 0.64, 0.12)


def build():
    return make("MilitaryQuadLeg", thigh, shin, foot)
